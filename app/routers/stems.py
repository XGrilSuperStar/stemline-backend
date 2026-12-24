import io
import logging
import os
import secrets
import shutil
import threading
import uuid
import zipfile
from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse, Response
from pydantic import BaseModel
from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import effective_is_premium, get_current_user
from app.core.storage import is_r2_key, r2_delete, r2_download_bytes, r2_upload_bytes
from app.models import Stem, User
from app.services.bass import _bass_engine2_enabled, _bass_engine2_job
from app.services.merge import merge_stems
from app.services.split_job import run_split_job
from app.services.tempo import _BPM_CACHE, _detect_bpm, _stretch_to_bpm

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/api/v1/split")
def split_stem(file: UploadFile = File(...), token: str = None, stems: str = Form("6"), client_size: int = Form(None), client_duration: float = Form(None), db: Session = Depends(get_db)):
    logger.info(f"Split request received: {file.filename} (stems={stems})")
    user_id = get_current_user(token)

    # Free tier gate: free users get a limited number of splits per
    # rolling 30-day period, matching Moises' model. Premium users are
    # unlimited. The separation engine itself is the same for everyone.
    FREE_SPLITS_PER_PERIOD = 5
    requesting_user = db.query(User).filter(User.id == user_id).first()
    if requesting_user and not effective_is_premium(db, requesting_user):
        now = datetime.utcnow()
        period_start = requesting_user.splits_period_start
        if not period_start or (now - period_start).days >= 30:
            requesting_user.splits_period_start = now
            requesting_user.splits_this_period = 0
            period_start = now
        if requesting_user.splits_this_period >= FREE_SPLITS_PER_PERIOD:
            raise HTTPException(status_code=402, detail=f"Free plan allows {FREE_SPLITS_PER_PERIOD} splits per month. Upgrade for unlimited.")
        requesting_user.splits_this_period += 1
        db.commit()

    # Each split gets its own uuid-keyed work directory so concurrent or
    # repeated splits never share a folder or filename. Before this,
    # every split used the same shared "/tmp/stemline_uploads" folder
    # and named its zip after the uploaded filename — so a second split
    # (even of a different song) could overwrite the zip file that an
    # earlier saved stem's database row still pointed at, or the "find
    # stem folder" walk could pick up leftover files from a prior run.
    request_id = uuid.uuid4().hex
    upload_dir = os.path.join("/tmp/stemline_uploads", request_id)
    os.makedirs(upload_dir, exist_ok=True)
    file_path = os.path.join(upload_dir, file.filename)

    logger.info(f"Saving uploaded file to: {file_path}")
    with open(file_path, "wb") as f:
        shutil.copyfileobj(file.file, f)

    # Songs have been coming out as exactly 60s of stems. Compare what the
    # browser says it sent with what actually landed on disk, so a cut-short
    # upload is caught here (and refunded) instead of silently split.
    saved_size = os.path.getsize(file_path)
    logger.info(f"Upload saved: {saved_size} bytes (browser reported {client_size}, UploadFile.size={getattr(file, 'size', None)}, browser-measured duration={client_duration}s)")
    if client_size and saved_size != client_size:
        logger.error(f"Upload truncated: saved {saved_size} of {client_size} bytes for {file.filename}")
        shutil.rmtree(upload_dir, ignore_errors=True)
        try:
            if requesting_user and not effective_is_premium(db, requesting_user) and requesting_user.splits_this_period:
                requesting_user.splits_this_period -= 1
                db.commit()
        except Exception:
            pass
        raise HTTPException(status_code=400, detail="Your upload was cut short before it finished. Please try again.")

    # Create the DB row up front in "processing" state, then hand the actual
    # Demucs run off to a background thread and return right away. Demucs
    # takes 3+ minutes on a real song — holding the HTTP request open that
    # whole time meant a proxy or browser network timeout could kill the
    # connection before the response ever came back, even though the split
    # itself always finished successfully server-side. Now the frontend
    # polls /api/v1/split/status/{stem_id} instead of waiting on one long
    # request.
    stem_record = Stem(
        user_id=user_id,
        track_name=file.filename.rsplit('.', 1)[0],
        zip_path=None,
        status="processing",
    )
    db.add(stem_record)
    db.commit()
    db.refresh(stem_record)

    thread = threading.Thread(
        target=run_split_job,
        args=(stem_record.id, request_id, upload_dir, file_path, file.filename, stems),
        daemon=True,
    )
    thread.start()

    logger.info(f"Split job {request_id} started in background as stem ID {stem_record.id}")
    return {"stem_id": stem_record.id, "track_name": stem_record.track_name, "status": "processing"}

@router.get("/api/v1/split/status/{stem_id}")
def get_split_status(stem_id: int, token: str = None, db: Session = Depends(get_db)):
    user_id = get_current_user(token)
    stem_record = db.query(Stem).filter(Stem.id == stem_id, Stem.user_id == user_id).first()
    if not stem_record:
        raise HTTPException(status_code=404, detail="Stem not found")
    return {
        "stem_id": stem_record.id,
        "track_name": stem_record.track_name,
        "status": stem_record.status or "done",
        "error": stem_record.error_message,
    }

@router.get("/api/v1/my-stems")
def get_my_stems(token: str = None, include_unsaved: bool = False, db: Session = Depends(get_db)):
    user_id = get_current_user(token)
    try:
        # Only list stems that finished successfully — rows still
        # "processing" (or that ended in "error") don't have a usable
        # zip_path yet and would 404/500 if the frontend tried to load them.
        query = db.query(Stem).filter(Stem.user_id == user_id, Stem.status == "done")
        # A fresh split creates one row with instrument=None (the full
        # 5-stem zip). That row auto-appearing here was the actual bug
        # Kelly flagged — every split silently "saved itself" whether she
        # wanted to keep it or not. Now My Stems only shows a song once she
        # explicitly hits SAVE on a channel (instrument set on that row).
        # The mixer's per-channel BROWSE popups still need the raw,
        # not-yet-saved splits so a just-split song can be loaded/browsed —
        # they pass include_unsaved=true to see everything.
        # That flag comes from pages that work on whole stems, so samples stay out.
        if include_unsaved:
            query = query.filter(or_(Stem.instrument.is_(None), Stem.instrument.notin_(SAMPLE_INSTRUMENTS)))
        else:
            query = query.filter(Stem.instrument.isnot(None))
        stems = query.all()
        return [{"id": s.id, "track_name": s.track_name, "created_at": s.created_at, "instrument": s.instrument, "parent_stem_id": s.parent_stem_id, "has_original": bool(s.orig_path)} for s in stems]
    except Exception as e:
        logger.error(f"Get stems error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/api/v1/my-stems/{stem_id}/download")
def download_stem(stem_id: int, token: str = None, db: Session = Depends(get_db)):
    user_id = get_current_user(token)
    try:
        stem_row = db.query(Stem).filter(Stem.id == stem_id, Stem.user_id == user_id).first()
        if not stem_row:
            raise HTTPException(status_code=404, detail="Saved stem not found.")
        if stem_row.instrument in SAMPLE_INSTRUMENTS and not effective_is_premium(db, db.query(User).filter(User.id == user_id).first()):
            raise HTTPException(status_code=402, detail="Downloading samples is a Premium feature.")
        from_r2 = is_r2_key(stem_row.zip_path)
        if stem_row.instrument:
            # Single-channel save — zip_path points at a lone audio file,
            # not a zip. Older saves are .wav, newer ones .mp3 — serve
            # whichever this row actually is. Older rows live on local
            # disk (path starts with "/"), newer ones in R2.
            ext = stem_row.zip_path.rsplit('.', 1)[-1].lower()
            media_type = "audio/mpeg" if ext == "mp3" else "audio/wav"
            filename = f"{stem_row.track_name}.{ext}"
            if from_r2:
                return Response(content=r2_download_bytes(stem_row.zip_path), media_type=media_type,
                                 headers={"Content-Disposition": f'attachment; filename="{filename}"'})
            return FileResponse(stem_row.zip_path, media_type=media_type, filename=filename)
        zip_filename = f"{stem_row.track_name}_stems.zip"
        if from_r2:
            return Response(content=r2_download_bytes(stem_row.zip_path), media_type="application/zip",
                             headers={"Content-Disposition": f'attachment; filename="{zip_filename}"'})
        return FileResponse(stem_row.zip_path, media_type="application/zip", filename=zip_filename)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Download error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/api/v1/my-stems/{stem_id}/download-original")
def download_stem_original(stem_id: int, token: str = None, db: Session = Depends(get_db)):
    # Serves the whole, un-split song back — not the separated stems.
    user_id = get_current_user(token)
    stem_row = db.query(Stem).filter(Stem.id == stem_id, Stem.user_id == user_id).first()
    if not stem_row:
        raise HTTPException(status_code=404, detail="Saved stem not found.")
    if not stem_row.orig_path or not os.path.exists(stem_row.orig_path):
        raise HTTPException(status_code=404, detail="Original song isn't available for this split.")
    ext = stem_row.orig_path.rsplit('.', 1)[-1]
    return FileResponse(
        stem_row.orig_path,
        media_type="audio/" + ext,
        filename=f"{stem_row.track_name}.{ext}"
    )

# Instrument names Demucs' htdemucs_6s model actually outputs, and the only
# values the mixer's channel keys ever send here.
# "piano" is kept only so stems from older splits (made when Stemline had a
# synth channel) can still be downloaded. New splits have five stems.
STEM_INSTRUMENTS = {"vocals", "drums", "bass", "guitar", "piano", "other"}

@router.get("/api/v1/my-stems/{stem_id}/download/{instrument}")
def download_stem_instrument(stem_id: int, instrument: str, token: str = None, bpm: float = None, db: Session = Depends(get_db)):
    # A split saves all five instruments zipped together as one row. The mixer
    # channels each need just ONE instrument's audio, so this pulls a single
    # wav back out of that zip on demand instead of the whole bundle.
    user_id = get_current_user(token)
    try:
        if instrument not in STEM_INSTRUMENTS | SAMPLE_INSTRUMENTS:
            raise HTTPException(status_code=400, detail=f"Unknown instrument: {instrument}")
        stem_row = db.query(Stem).filter(Stem.id == stem_id, Stem.user_id == user_id).first()
        if not stem_row:
            raise HTTPException(status_code=404, detail="Saved stem not found.")
        # Release the DB connection now: the slow R2 download and tempo
        # stretch below don't need it, and holding it exhausts the pool.
        db.close()
        if stem_row.instrument:
            # Single-channel save -- zip_path already points at a lone
            # audio file, not a zip. Only serve it if it actually matches
            # the instrument being asked for. Could be a legacy local path
            # or a newer R2 key.
            if stem_row.instrument != instrument:
                raise HTTPException(status_code=404, detail=f"This saved stem is {stem_row.instrument}, not {instrument}.")
            ext = stem_row.zip_path.rsplit('.', 1)[-1].lower()
            if is_r2_key(stem_row.zip_path):
                audio_bytes = r2_download_bytes(stem_row.zip_path)
            else:
                with open(stem_row.zip_path, "rb") as f:
                    audio_bytes = f.read()
            detect_blobs = [audio_bytes]
        else:
            # Newer splits store .mp3 inside the zip, older ones .wav —
            # check both so old saved splits still work. The zip itself
            # may live locally (legacy) or in R2 (newer splits).
            if is_r2_key(stem_row.zip_path):
                zip_bytes = r2_download_bytes(stem_row.zip_path)
            else:
                with open(stem_row.zip_path, "rb") as f:
                    zip_bytes = f.read()
            with zipfile.ZipFile(io.BytesIO(zip_bytes)) as zf:
                names = zf.namelist()
                match = next((n for n in names if n.lower().endswith(instrument + ".mp3")), None)
                ext = "mp3"
                if not match:
                    match = next((n for n in names if n.lower().endswith(instrument + ".wav")), None)
                    ext = "wav"
                if not match:
                    raise HTTPException(status_code=404, detail=f"No {instrument} track in this split.")
                audio_bytes = zf.read(match)
                # Detect the song's tempo from ALL its stems together so every
                # stem of one song gets the identical stretch and stays in sync.
                detect_blobs = [zf.read(n) for n in names if n.lower().endswith((".mp3", ".wav"))]
        if bpm and instrument not in SAMPLE_INSTRUMENTS:   # samples are cut at deck tempo already
            try:
                if stem_id not in _BPM_CACHE:
                    _BPM_CACHE[stem_id] = _detect_bpm(detect_blobs)
                src_bpm = _BPM_CACHE[stem_id]
                if src_bpm:
                    audio_bytes, ext = _stretch_to_bpm(audio_bytes, ext, src_bpm, float(bpm))
            except Exception as te:
                logger.error(f"Tempo match skipped for stem {stem_id}: {te}")
        media_type = "audio/mpeg" if ext == "mp3" else "audio/wav"
        return Response(
            content=audio_bytes,
            media_type=media_type,
            headers={"Content-Disposition": f'attachment; filename="{stem_row.track_name}_{instrument}.{ext}"'}
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Instrument download error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/api/v1/my-stems/{stem_id}/save-instrument/{instrument}")
def save_stem_instrument(stem_id: int, instrument: str, token: str = None, with_guitar: bool = False, db: Session = Depends(get_db)):
    # Pulls one instrument's wav out of an existing split's zip and saves it
    # as its own standalone stem row, so a mixer channel can be kept without
    # having to keep the whole 6-stem bundle.
    # The decks play guitar and other together as one Instruments stem, so they
    # pass with_guitar to keep both parts in the save.
    user_id = get_current_user(token)
    try:
        if instrument not in STEM_INSTRUMENTS:
            raise HTTPException(status_code=400, detail=f"Unknown instrument: {instrument}")
        stem_row = db.query(Stem).filter(Stem.id == stem_id, Stem.user_id == user_id).first()
        if not stem_row:
            raise HTTPException(status_code=404, detail="Saved stem not found.")
        if stem_row.instrument:
            raise HTTPException(status_code=400, detail="That save is already a single instrument.")

        if is_r2_key(stem_row.zip_path):
            zip_bytes = r2_download_bytes(stem_row.zip_path)
        else:
            with open(stem_row.zip_path, "rb") as f:
                zip_bytes = f.read()
        with zipfile.ZipFile(io.BytesIO(zip_bytes)) as zf:
            names = zf.namelist()
            match = next((n for n in names if n.lower().endswith(instrument + ".mp3")), None)
            ext = "mp3"
            if not match:
                match = next((n for n in names if n.lower().endswith(instrument + ".wav")), None)
                ext = "wav"
            if not match:
                raise HTTPException(status_code=404, detail=f"No {instrument} track in this split.")
            audio_bytes = zf.read(match)
            label = instrument.capitalize()
            if instrument == "other" and with_guitar:
                label = "Instruments"
                guitar = next((n for e in (".mp3", ".wav") for n in names if n.lower().endswith("guitar" + e)), None)
                if guitar:
                    audio_bytes = merge_stems(audio_bytes, ext, zf.read(guitar), guitar.rsplit(".", 1)[-1].lower())
                    ext = "mp3"

        r2_key = f"instruments/{stem_id}_{instrument}_{secrets.token_hex(4)}.{ext}"
        r2_upload_bytes(r2_key, audio_bytes)

        new_row = Stem(
            user_id=user_id,
            track_name=f"{stem_row.track_name} ({label})",
            zip_path=r2_key,
            instrument=instrument,
            parent_stem_id=stem_row.id
        )
        db.add(new_row)
        db.commit()
        db.refresh(new_row)

        logger.info(f"Saved single instrument, new stem ID {new_row.id}")

        # Test: second engine on the saved bass only, in the background.
        if instrument == "bass" and _bass_engine2_enabled():
            threading.Thread(
                target=_bass_engine2_job,
                args=(new_row.id, r2_key, ext),
                daemon=True,
            ).start()

        return {"id": new_row.id, "track_name": new_row.track_name, "instrument": new_row.instrument}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Save instrument error: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))

# Samples: short pieces cut from a stem on the decks. They live in the Library
# as their own rows, with instrument "sample_vocals", "sample_drums" and so on.
SAMPLE_INSTRUMENTS = {"sample_vocals", "sample_drums", "sample_bass", "sample_other"}
FREE_SAMPLES_PER_PERIOD = 2
MAX_SAMPLE_BYTES = 12 * 1024 * 1024


@router.post("/api/v1/my-samples")
def save_sample(file: UploadFile = File(...), name: str = Form(...), instrument: str = Form(...), token: str = None, db: Session = Depends(get_db)):
    user_id = get_current_user(token)
    if f"sample_{instrument}" not in SAMPLE_INSTRUMENTS:
        raise HTTPException(status_code=400, detail="Unknown stem.")
    name = name.strip()
    if not name:
        raise HTTPException(status_code=400, detail="Give your sample a name.")
    if len(name) > 200:
        raise HTTPException(status_code=400, detail="Name is too long.")
    data = file.file.read(MAX_SAMPLE_BYTES + 1)
    if len(data) > MAX_SAMPLE_BYTES:
        raise HTTPException(status_code=413, detail="That sample is too long.")
    if data[:4] != b"RIFF" or data[8:12] != b"WAVE":
        raise HTTPException(status_code=400, detail="That is not a sound we can save.")
    user = db.query(User).filter(User.id == user_id).first()
    if not effective_is_premium(db, user):
        since = datetime.utcnow() - timedelta(days=30)
        used = db.query(Stem).filter(Stem.user_id == user_id, Stem.instrument.in_(SAMPLE_INSTRUMENTS), Stem.created_at >= since).count()
        if used >= FREE_SAMPLES_PER_PERIOD:
            raise HTTPException(status_code=402, detail=f"Free accounts save {FREE_SAMPLES_PER_PERIOD} samples a month. Upgrade for unlimited.")
    key = f"samples/{user_id}_{instrument}_{secrets.token_hex(8)}.wav"
    try:
        r2_upload_bytes(key, data)
    except Exception as e:
        logger.error(f"Save sample error: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail="Could not save that sample. Try again.")
    row = Stem(user_id=user_id, track_name=name, zip_path=key, instrument=f"sample_{instrument}")
    db.add(row)
    db.commit()
    db.refresh(row)
    return {"id": row.id, "track_name": row.track_name, "instrument": row.instrument}


class RenameStemRequest(BaseModel):
    track_name: str

@router.patch("/api/v1/my-stems/{stem_id}")
def rename_stem(stem_id: int, body: RenameStemRequest, token: str = None, db: Session = Depends(get_db)):
    user_id = get_current_user(token)
    try:
        new_name = body.track_name.strip()
        if not new_name:
            raise HTTPException(status_code=400, detail="Name can't be empty.")
        if len(new_name) > 200:
            raise HTTPException(status_code=400, detail="Name is too long.")
        stem_row = db.query(Stem).filter(Stem.id == stem_id, Stem.user_id == user_id).first()
        if not stem_row:
            raise HTTPException(status_code=404, detail="Saved stem not found.")
        stem_row.track_name = new_name
        db.commit()
        return {"id": stem_row.id, "track_name": stem_row.track_name}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Rename error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/api/v1/my-stems/{stem_id}")
def delete_stem(stem_id: int, token: str = None, db: Session = Depends(get_db)):
    user_id = get_current_user(token)
    try:
        stem_row = db.query(Stem).filter(Stem.id == stem_id, Stem.user_id == user_id).first()
        if not stem_row:
            raise HTTPException(status_code=404, detail="Saved stem not found.")
        # Remove the file first — if this fails we still don't want a
        # dangling DB row pointing at nothing, but we also don't want to
        # silently leak files, so log any cleanup failure rather than hide
        # it. Could be an R2 object (new rows) or a local file (legacy).
        try:
            if stem_row.zip_path:
                if is_r2_key(stem_row.zip_path):
                    r2_delete(stem_row.zip_path)
                elif os.path.exists(stem_row.zip_path):
                    os.remove(stem_row.zip_path)
        except Exception as file_err:
            logger.warning(f"Could not remove file for stem {stem_id}: {file_err}")
        db.delete(stem_row)
        db.commit()
        return {"deleted": True, "id": stem_id}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Delete stem error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
