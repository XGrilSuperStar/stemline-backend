import io
import logging
import os
import subprocess
import threading
import zipfile

from app.core.database import SessionLocal
from app.core.storage import is_r2_key, r2_download_bytes
from app.models import Stem

logger = logging.getLogger(__name__)


# ---- Tempo matching (every stem loaded into the mixer plays at one BPM) ----
_BPM_LOCKS = {}
_BPM_LOCKS_GUARD = threading.Lock()

def _decode_mono(audio_bytes, sr=22050):
    """Decode any audio bytes to a mono float32 numpy array via ffmpeg."""
    import numpy as np
    p = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", "pipe:0", "-f", "f32le", "-ac", "1", "-ar", str(sr), "pipe:1"],
        input=audio_bytes, capture_output=True, timeout=120)
    if p.returncode != 0 or not p.stdout:
        raise RuntimeError("decode failed: " + p.stderr.decode(errors="ignore")[-200:])
    return np.frombuffer(p.stdout, dtype=np.float32)

def _detect_bpm(audio_list, sr=22050):
    """Estimate BPM from one or more audio byte blobs (summed together)."""
    import librosa
    import numpy as np
    mix = None
    for b in audio_list:
        try:
            y = _decode_mono(b, sr)
        except Exception:
            continue
        if mix is None:
            mix = y
        else:
            n = min(len(mix), len(y))
            mix = mix[:n] + y[:n]
    if mix is None or len(mix) < sr * 5:
        return None
    tempo, _ = librosa.beat.beat_track(y=mix, sr=sr)
    tempo = float(np.atleast_1d(tempo)[0])
    return tempo if tempo > 0 else None

def _stretch_to_bpm(audio_bytes, ext, src_bpm, target_bpm):
    """Pitch-preserving time-stretch so src_bpm plays at target_bpm."""
    # Pick the half/double-time reading that needs the least stretching.
    cands = [src_bpm, src_bpm * 2, src_bpm / 2]
    src = min(cands, key=lambda c: abs(target_bpm / c - 1))
    ratio = max(0.5, min(2.0, target_bpm / src))
    if abs(ratio - 1) < 0.005:
        return audio_bytes, ext
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        inp = os.path.join(td, "in." + ext)
        out = os.path.join(td, "out.mp3")
        with open(inp, "wb") as f:
            f.write(audio_bytes)
        r = subprocess.run(
            ["ffmpeg", "-y", "-v", "error", "-i", inp, "-filter:a", f"atempo={ratio:.5f}",
             "-vn", "-codec:a", "libmp3lame", "-q:a", "2", out],
            capture_output=True, timeout=180)
        if r.returncode != 0:
            raise RuntimeError("stretch failed: " + r.stderr.decode(errors="ignore")[-200:])
        with open(out, "rb") as f:
            return f.read(), "mp3"

def _read_file(path):
    if is_r2_key(path):
        return r2_download_bytes(path)
    with open(path, "rb") as f:
        return f.read()

def _song_row(db, stem_id):
    """The row that speaks for the whole song: the split a saved stem came from, if it is still there."""
    row = db.query(Stem).filter(Stem.id == stem_id).first()
    if row and row.instrument and row.parent_stem_id:
        parent = db.query(Stem).filter(Stem.id == row.parent_stem_id, Stem.user_id == row.user_id).first()
        if parent and not parent.instrument and parent.zip_path:
            return parent
    return row

def song_bpm(stem_id):
    """Tempo of the song a stem belongs to, or None.

    Every stem of one song must get the same number or they drift apart, so it is
    worked out from all of the song's stems together, once, and kept in the database.
    The lock makes stems that load at the same moment share one calculation.
    """
    with SessionLocal() as db:
        row = db.query(Stem).filter(Stem.id == stem_id).first()
        song = _song_row(db, stem_id)
        if not row or not song:
            return None
        if song.bpm is None and row.bpm is not None:   # copied over when it was saved
            return row.bpm or None
        song_id, bpm, path, single = song.id, song.bpm, song.zip_path, bool(song.instrument)
    if bpm is not None:
        return bpm or None
    with _BPM_LOCKS_GUARD:
        lock = _BPM_LOCKS.setdefault(song_id, threading.Lock())
    with lock:
        with SessionLocal() as db:                     # someone else may have just finished it
            bpm = db.query(Stem.bpm).filter(Stem.id == song_id).scalar()
        if bpm is not None:
            return bpm or None
        data = _read_file(path)                        # no database connection held during the slow part
        if single:
            blobs = [data]
        else:
            with zipfile.ZipFile(io.BytesIO(data)) as zf:
                blobs = [zf.read(n) for n in zf.namelist() if n.lower().endswith((".mp3", ".wav"))]
        bpm = _detect_bpm(blobs)
        with SessionLocal() as db:
            db.query(Stem).filter(Stem.id == song_id).update({"bpm": bpm or 0})
            db.commit()
        return bpm

def warm_up():
    """Load the tempo tools when the site starts, so the first person after a restart does not wait for it."""
    def run():
        try:
            import librosa
            import numpy as np
            librosa.beat.beat_track(y=np.random.default_rng(0).standard_normal(22050 * 6).astype(np.float32), sr=22050)
        except Exception as e:
            logger.warning(f"Tempo warm-up skipped: {e}")
    threading.Thread(target=run, daemon=True).start()
