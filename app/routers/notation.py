import base64
import io
import json
import logging
import os
import threading
import zipfile
from datetime import datetime

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from fastapi.responses import FileResponse, HTMLResponse, Response
from sqlalchemy.orm import Session
from starlette.concurrency import run_in_threadpool

from app.content.header import page_file
from app.core.config import NOTATION_ENABLED
from app.core.database import get_db
from app.core.security import effective_is_premium, get_current_user
from app.core.storage import is_r2_key, r2_download_bytes
from app.models import Stem, User
from app.routers.stems import STEM_INSTRUMENTS

logger = logging.getLogger(__name__)

router = APIRouter()


# ---------------------------------------------------------------------------
# Sheet music (HIDDEN): turns one separated stem into MIDI / MusicXML.
# Everything here is off unless NOTATION_ENABLED=1 is set, and nothing on the
# public site links to it.
# ---------------------------------------------------------------------------

FREE_NOTATION_PER_MONTH = 2

FREE_NOTATION_MEASURES = 8

_notation_cache = {}

_notation_cache_lock = threading.Lock()

def _instrument_audio(stem_row, instrument):
    """Return (audio_bytes, ext) for one instrument of a saved stem row."""
    if stem_row.instrument:
        if stem_row.instrument != instrument:
            raise HTTPException(status_code=404, detail=f"This saved stem is {stem_row.instrument}, not {instrument}.")
        ext = stem_row.zip_path.rsplit('.', 1)[-1].lower()
        if is_r2_key(stem_row.zip_path):
            return r2_download_bytes(stem_row.zip_path), ext
        with open(stem_row.zip_path, "rb") as f:
            return f.read(), ext
    if is_r2_key(stem_row.zip_path):
        zip_bytes = r2_download_bytes(stem_row.zip_path)
    else:
        with open(stem_row.zip_path, "rb") as f:
            zip_bytes = f.read()
    with zipfile.ZipFile(io.BytesIO(zip_bytes)) as zf:
        names = zf.namelist()
        for ext in ("mp3", "wav"):
            match = next((n for n in names if n.lower().endswith(instrument + "." + ext)), None)
            if match:
                return zf.read(match), ext
    raise HTTPException(status_code=404, detail=f"No {instrument} track in this split.")

@router.get("/api/v1/my-stems/{stem_id}/notation/{instrument}")
def stem_notation(stem_id: int, instrument: str, fmt: str = "musicxml", token: str = None, db: Session = Depends(get_db)):
    if not NOTATION_ENABLED:
        raise HTTPException(status_code=404, detail="Not Found")
    user_id = get_current_user(token)
    notation_user = db.query(User).filter(User.id == user_id).first()
    notation_premium = effective_is_premium(db, notation_user)
    # Downloads (MIDI) are Premium only. Free users get an on-screen snippet.
    if fmt == "midi" and not notation_premium:
        raise HTTPException(status_code=402, detail="Downloads are a Premium feature. Upgrade to unlock them.")
    if instrument not in STEM_INSTRUMENTS:
        raise HTTPException(status_code=400, detail=f"Unknown instrument: {instrument}")
    if fmt not in ("musicxml", "midi"):
        raise HTTPException(status_code=400, detail="fmt must be 'musicxml' or 'midi'.")
    stem_row = db.query(Stem).filter(Stem.id == stem_id, Stem.user_id == user_id).first()
    if not stem_row:
        raise HTTPException(status_code=404, detail="Saved stem not found.")

    # Free tier: 2 different stems/instruments per calendar month. Re-opening
    # one already counted this month is free.
    use_key = f"{stem_id}:{instrument}"
    month_now = datetime.utcnow().strftime("%Y-%m")
    used_list = []
    count_this_use = False
    if not notation_premium:
        try:
            used_list = json.loads(notation_user.notation_used or "[]") if notation_user.notation_month == month_now else []
        except Exception:
            used_list = []
        if use_key not in used_list:
            if len(used_list) >= FREE_NOTATION_PER_MONTH:
                raise HTTPException(status_code=402, detail=f"You've used your {FREE_NOTATION_PER_MONTH} free sheet music previews this month. Upgrade to Premium for unlimited full sheet music and downloads.")
            count_this_use = True

    cache_key = (user_id, stem_id, instrument)
    with _notation_cache_lock:
        result = _notation_cache.get(cache_key)
    if result is None:
        audio, ext = _instrument_audio(stem_row, instrument)
        try:
            import notation
            result = notation.transcribe(audio, ext, instrument)
        except ImportError:
            raise HTTPException(status_code=503, detail="The sheet music engine isn't installed on this server.")
        except notation.NotationError as e:
            raise HTTPException(status_code=422, detail=str(e))
        except Exception as e:
            logger.error(f"Notation error: {str(e)}")
            raise HTTPException(status_code=500, detail="Could not transcribe this stem.")
        with _notation_cache_lock:
            if len(_notation_cache) >= 8:
                _notation_cache.pop(next(iter(_notation_cache)))
            _notation_cache[cache_key] = result

    if count_this_use:
        used_list.append(use_key)
        notation_user.notation_month = month_now
        notation_user.notation_used = json.dumps(used_list)
        db.commit()

    base = f"{stem_row.track_name}_{instrument}"
    if not notation_premium:
        import notation
        left = max(0, FREE_NOTATION_PER_MONTH - len(used_list))
        return Response(content=notation.preview(result["musicxml"], FREE_NOTATION_MEASURES),
                        media_type="application/vnd.recordare.musicxml+xml",
                        headers={"Content-Disposition": f'inline; filename="{base}.musicxml"',
                                 "X-Notation-Preview": "1", "X-Notation-Uses-Left": str(left)})
    if fmt == "midi":
        return Response(content=result["midi"], media_type="audio/midi",
                        headers={"Content-Disposition": f'attachment; filename="{base}.mid"'})
    return Response(content=result["musicxml"], media_type="application/vnd.recordare.musicxml+xml",
                    headers={"Content-Disposition": f'inline; filename="{base}.musicxml"'})

@router.post("/api/v1/hum-to-notes")
async def hum_to_notes(file: UploadFile = File(...), token: str = None, db: Session = Depends(get_db)):
    """Turn a short voice recording (hum / sing / whistle) into notes.
    The browser sends a WAV. Free users get an on-screen preview; the MIDI
    and full chart are Premium, same as stem sheet music."""
    if not NOTATION_ENABLED:
        raise HTTPException(status_code=404, detail="Not Found")
    user_id = get_current_user(token)
    user = db.query(User).filter(User.id == user_id).first()
    premium = effective_is_premium(db, user)
    audio = await file.read()
    if not audio:
        raise HTTPException(status_code=400, detail="That recording is empty.")
    if len(audio) > 15 * 1024 * 1024:
        raise HTTPException(status_code=413, detail="That recording is too long. Keep it under about a minute.")
    try:
        import notation
        result = await run_in_threadpool(notation.transcribe, audio, "wav", "hum")
    except ImportError:
        raise HTTPException(status_code=503, detail="The notes engine isn't installed on this server.")
    except notation.NotationError:
        raise HTTPException(status_code=422, detail="No clear notes were found. Try singing one steady note at a time, closer to the mic.")
    except Exception as e:
        logger.error(f"Hum-to-notes error: {str(e)}")
        raise HTTPException(status_code=500, detail="Could not turn that recording into notes.")
    xml = result["musicxml"]
    # notes for the piano roll: [pitch, start_sec, end_sec]
    import io as _io
    import re as _re

    import pretty_midi as _pm
    roll = sorted(([n.pitch, round(n.start, 3), round(n.end, 3)]
                   for i in _pm.PrettyMIDI(_io.BytesIO(result["midi"])).instruments for n in i.notes),
                  key=lambda n: n[1])
    if not premium:
        xml = notation.preview(xml, FREE_NOTATION_MEASURES)
        # free preview shows the same stretch as the sheet music (first measures)
        _b = _re.search(r"<beats>(\d+)</beats>", result["musicxml"]); _t = _re.search(r"<beat-type>(\d+)</beat-type>", result["musicxml"])
        if _b and _t and result["bpm"]:
            cutoff = FREE_NOTATION_MEASURES * int(_b.group(1)) * (4 / int(_t.group(1))) * 60 / result["bpm"]
            roll = [n for n in roll if n[1] < cutoff]
    return {
        "musicxml": xml,
        "notes": roll,
        "midi_b64": base64.b64encode(result["midi"]).decode() if premium else None,
        "bpm": result["bpm"],
        "note_count": result["note_count"],
        "preview": not premium,
    }

@router.get("/audio-to-midi", response_class=HTMLResponse)
async def audio_to_midi_page():
    if not NOTATION_ENABLED:
        raise HTTPException(status_code=404, detail="Not Found")
    return page_file("hum_to_notes.html", "/audio-to-midi")

@router.get("/hum-to-notes")
async def hum_to_notes_old_address():
    # old address from before the rename: send people to the new one
    from fastapi.responses import RedirectResponse
    return RedirectResponse("/audio-to-midi", status_code=301)

@router.get("/sampler", response_class=HTMLResponse)
async def sampler_page():
    return page_file("sampler.html", "/sampler")

@router.get("/decks", response_class=HTMLResponse)
async def decks_page():
    return FileResponse("decks.html", media_type="text/html")

@router.get("/notation-viewer", response_class=HTMLResponse)
async def notation_viewer():
    if not NOTATION_ENABLED:
        raise HTTPException(status_code=404, detail="Not Found")
    return page_file("notation_viewer.html", "/notation-viewer")
