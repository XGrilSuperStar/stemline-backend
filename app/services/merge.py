"""Mix two stems into one file with ffmpeg."""
import os
import subprocess
import tempfile


def merge_stems(a: bytes, a_ext: str, b: bytes, b_ext: str) -> bytes:
    """Return both sounds together at their original loudness, as an MP3."""
    with tempfile.TemporaryDirectory() as tmp:
        pa, pb, out = os.path.join(tmp, f"a.{a_ext}"), os.path.join(tmp, f"b.{b_ext}"), os.path.join(tmp, "out.mp3")
        with open(pa, "wb") as f:
            f.write(a)
        with open(pb, "wb") as f:
            f.write(b)
        # older ffmpeg has no normalize option: mix, then undo its halving
        for mix in ("amix=inputs=2:duration=longest:normalize=0", "amix=inputs=2:duration=longest,volume=2"):
            r = subprocess.run(
                ["ffmpeg", "-y", "-v", "error", "-i", pa, "-i", pb, "-filter_complex", mix,
                 "-codec:a", "libmp3lame", "-q:a", "2", out],
                capture_output=True, text=True, timeout=300,
            )
            if r.returncode == 0:
                with open(out, "rb") as f:
                    return f.read()
        raise RuntimeError(f"Could not combine stems: {r.stderr[-200:]}")
