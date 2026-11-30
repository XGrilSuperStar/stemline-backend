import logging
import os
import subprocess

logger = logging.getLogger(__name__)


# ---- Tempo matching (every stem loaded into the mixer plays at one BPM) ----
_BPM_CACHE = {}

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
