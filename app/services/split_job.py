import concurrent.futures
import io
import logging
import os
import shutil
import subprocess
import zipfile

from app.core.database import SessionLocal
from app.core.storage import r2_upload_bytes
from app.models import Stem
from app.services.audio_tools import STEM_GATE, STEM_GATE_STEMS, STEM_POLISH_SKIP, _build_gate_filter, _probe_duration
from app.services.modal_client import _run_modal_separation

logger = logging.getLogger(__name__)


# Demucs (https://github.com/facebookresearch/demucs) — Copyright (c) Meta
# Platforms, Inc. Used under the MIT License. See LICENSE/NOTICE for full text.
#
# MDX23C (https://github.com/ZFTurbo/MVSEP-MDX23-music-separation-model) —
# by Roman Solovyev, Alexander Stempkovskiy, and Tatiana Habruseva. Built on
# code from kuielab (Sound Demixing Challenge 2023) and the Demucs4/MDX
# architectures, with MDX vocal weights from the Ultimate Vocal Remover
# project (credit: Kimberley Jensen). Cite: Solovyev et al., "Benchmarks and
# leaderboards for sound demixing tasks," arXiv:2305.07489, 2023.
#
# Which separation engine to run. "demucs" (default, current production
# engine), "bsroformer" (BS-RoFormer SW — better SDR, especially bass,
# but only accepts .wav input, and untested for real-world timing on
# Railway's CPU-only dyno), or "modal" (GPU service, current production).
# Set via Railway env var SEPARATION_ENGINE — don't flip the default blind
# until the actual speed/quality here has been measured.
SEPARATION_ENGINE = os.getenv("SEPARATION_ENGINE", "demucs")

def run_split_job(stem_id: int, request_id: str, upload_dir: str, file_path: str, filename: str, stem_count: str = "6"):
    """
    Runs the separation engine (Demucs or BS-RoFormer, see SEPARATION_ENGINE)
    and finishes the split for an already-created Stem row.
    Runs in a background thread so the HTTP request that kicked it off can
    return immediately instead of holding the connection open for the
    full 3+ minutes separation takes — that long open connection was getting
    killed by a proxy/browser network timeout before the response came
    back, even though the split itself succeeded on the backend every time.
    Opens its own DB session since the request-scoped one is gone by now.
    """
    db = SessionLocal()
    try:
        output_dir = os.path.join(upload_dir, "output")
        os.makedirs(output_dir, exist_ok=True)

        engine_for_this_job = SEPARATION_ENGINE
        if engine_for_this_job == "modal":
            # GPU path. If anything goes wrong, fall back to local Demucs so
            # the user still gets their stems.
            try:
                _run_modal_separation(file_path, output_dir, request_id)
            except Exception as modal_err:
                logger.error(f"[job {request_id}] Modal separation failed, falling back to local Demucs: {modal_err}")
                engine_for_this_job = "demucs"
        if engine_for_this_job == "modal":
            pass  # stems already unpacked into output_dir by _run_modal_separation
        elif engine_for_this_job == "bsroformer":
            # BS-RoFormer SW: transformer-based 6-stem model (vocals, drums,
            # bass, guitar, piano, other), better SDR than Demucs — biggest
            # gain is on bass. Auto-downloads its checkpoint (~700MB) into
            # the container's cache on first run, which will make the very
            # first split after a deploy noticeably slower than the rest.
            # bs-roformer-infer only reads .wav files, and reads EVERY wav in
            # --input_folder. So decode the upload to a full-length stereo
            # 44.1k WAV inside its own clean folder and point the tool there.
            rof_in_dir = os.path.join(upload_dir, "rof_input")
            os.makedirs(rof_in_dir, exist_ok=True)
            rof_wav = os.path.join(
                rof_in_dir, os.path.splitext(os.path.basename(file_path))[0] + ".wav"
            )
            dec = subprocess.run(
                ["ffmpeg", "-y", "-i", file_path, "-vn", "-ar", "44100",
                 "-ac", "2", "-c:a", "pcm_s16le", rof_wav],
                capture_output=True, text=True, timeout=300,
            )
            if dec.returncode != 0:
                raise Exception(f"Could not decode upload to WAV: {dec.stderr[-500:]}")
            cmd = [
                "bs-roformer-infer",
                "--input_folder", rof_in_dir,
                "--store_dir", output_dir,
            ]
            logger.info(f"[job {request_id}] Running: {' '.join(cmd)}")
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=900
            )
            logger.info(f"[job {request_id}] bs-roformer-infer stdout: {result.stdout}")
            logger.info(f"[job {request_id}] bs-roformer-infer stderr: {result.stderr}")
            logger.info(f"[job {request_id}] bs-roformer-infer return code: {result.returncode}")
            if result.returncode != 0:
                raise Exception(f"BS-RoFormer processing failed: {result.stderr}")
            # The tool also writes a *_instrumental.wav mix — not one of the
            # stems, so drop it before the zip is built.
            for _root, _dirs, _files in os.walk(output_dir):
                for _f in _files:
                    if "_instrumental" in _f:
                        os.remove(os.path.join(_root, _f))
        else:
            # -j splits the track into chunks and processes them across CPU
            # cores in parallel instead of one long single-threaded pass.
            # More jobs multiplies memory use, and os.cpu_count() in a
            # container often reports the host's full core count rather
            # than what Railway actually allocates to this service — so
            # default conservatively to 2 and let DEMUCS_JOBS override once
            # you've confirmed how much headroom the Hobby plan gives this
            # service.
            jobs = int(os.getenv("DEMUCS_JOBS", "2"))

            # --shifts runs the model N times on randomly time-shifted
            # copies of the input and averages the results. This is the
            # main quality/bleed lever Demucs exposes: more shifts = less
            # bleed between stems and cleaner isolation, at the cost of N
            # times the processing time. Default 1 = no shifting (what was
            # running before). 2 roughly doubles split time but is the
            # standard quality tradeoff people use to cut down bleed
            # without it getting too slow to be usable.
            shifts = int(os.getenv("DEMUCS_SHIFTS", "1"))

            # --overlap controls how much adjacent processing chunks
            # overlap. Higher overlap smooths the seams between chunks
            # (less "stitching" artifacts contributing to bleed) at a
            # smaller speed cost than shifts. Demucs' own default is 0.25;
            # bumping to 0.5 trades a bit more compute for real reduction
            # in edge artifacts.
            overlap = os.getenv("DEMUCS_OVERLAP", "0.5")

            # Mobile uploads request the 4-stem model (vocals/drums/bass/
            # other) — faster and lighter than the 6-stem model, which also
            # splits out guitar/piano. Any value other than "4" falls back
            # to 6-stem.
            model_name = "htdemucs_6s"  # 6-stem: vocals/drums/bass/guitar/piano/other

            # Every split so far has come out as exactly 60 seconds of stems
            # (identical 5,767,428-byte zips for different songs), so the song
            # was being cut short before/inside Demucs. Decode the upload to a
            # full-length WAV ourselves first, and log the lengths at each
            # step so any remaining cut shows up in the logs.
            demucs_input = file_path
            in_dur = _probe_duration(file_path)
            logger.info(f"[job {request_id}] Uploaded file duration: {in_dur}s")
            try:
                wav_dir = os.path.join(upload_dir, "decoded_input")
                os.makedirs(wav_dir, exist_ok=True)
                wav_path = os.path.join(
                    wav_dir, os.path.splitext(os.path.basename(file_path))[0] + ".wav"
                )
                dec = subprocess.run(
                    ["ffmpeg", "-y", "-i", file_path, "-vn", "-ar", "44100",
                     "-ac", "2", "-c:a", "pcm_s16le", wav_path],
                    capture_output=True, text=True, timeout=300,
                )
                wav_dur = _probe_duration(wav_path) if dec.returncode == 0 else None
                logger.info(f"[job {request_id}] Decoded WAV duration: {wav_dur}s (ffmpeg rc={dec.returncode})")
                if dec.returncode == 0 and wav_dur and (in_dur is None or wav_dur >= in_dur - 2):
                    demucs_input = wav_path
                else:
                    logger.warning(f"[job {request_id}] WAV decode short/failed, using original upload. stderr: {dec.stderr[-500:]}")
            except Exception as dec_err:
                logger.warning(f"[job {request_id}] WAV pre-decode failed, using original upload: {dec_err}")

            cmd = [
                "demucs", "-n", model_name,
                "-j", str(jobs),
                "--shifts", str(shifts),
                "--overlap", overlap,
                "--mp3", "--mp3-bitrate", "192",
                "-o", output_dir, demucs_input,
            ]
            logger.info(f"[job {request_id}] Running: {' '.join(cmd)}")
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=1800
            )

            logger.info(f"[job {request_id}] Demucs stdout: {result.stdout}")
            logger.info(f"[job {request_id}] Demucs stderr: {result.stderr}")
            logger.info(f"[job {request_id}] Demucs return code: {result.returncode}")

            if result.returncode != 0:
                raise Exception(f"Demucs processing failed: {result.stderr}")

        # Find output stems. Demucs with --mp3 outputs .mp3; the bsroformer
        # path (currently unused by default) still writes .wav, so check
        # for either.
        stem_dir = None
        for root, dirs, files in os.walk(output_dir):
            if any(f.endswith(".mp3") or f.endswith(".wav") for f in files):
                stem_dir = root
                break

        if not stem_dir:
            raise Exception("No stem files generated")

        for _f in sorted(os.listdir(stem_dir)):
            logger.info(f"[job {request_id}] Stem {_f} duration: {_probe_duration(os.path.join(stem_dir, _f))}s")

        # Stemline is a five-stem product (vocals, drums, bass, guitar, other).
        # The 6-stem models also split out a synth ("piano") stem, so fold it
        # into "other" here rather than losing that audio.
        try:
            _piano_f = next((f for f in os.listdir(stem_dir) if os.path.splitext(f)[0].lower() == "piano"), None)
            _other_f = next((f for f in os.listdir(stem_dir) if os.path.splitext(f)[0].lower() == "other"), None)
            if _piano_f and _other_f:
                _piano_p = os.path.join(stem_dir, _piano_f)
                _other_p = os.path.join(stem_dir, _other_f)
                _merge_tmp = _other_p + ".merge_tmp" + os.path.splitext(_other_f)[1]
                _mix_cmd = ["ffmpeg", "-y", "-i", _other_p, "-i", _piano_p,
                            "-filter_complex", "amix=inputs=2:duration=longest:normalize=0",
                            _merge_tmp]
                _mix = subprocess.run(_mix_cmd, capture_output=True, text=True, timeout=400)
                if _mix.returncode != 0:
                    # older ffmpeg has no normalize option: sum, then undo the 1/2 scaling
                    _mix_cmd[_mix_cmd.index("-filter_complex") + 1] = "amix=inputs=2:duration=longest,volume=2"
                    _mix = subprocess.run(_mix_cmd, capture_output=True, text=True, timeout=400)
                if _mix.returncode == 0 and os.path.exists(_merge_tmp):
                    os.replace(_merge_tmp, _other_p)
                    os.remove(_piano_p)
                    logger.info(f"[job {request_id}] Merged synth stem into other")
                else:
                    logger.warning(f"[job {request_id}] Synth->other merge failed, leaving stems as-is: {_mix.stderr[-300:]}")
                    if os.path.exists(_merge_tmp):
                        os.remove(_merge_tmp)
            elif _piano_f and not _other_f:
                os.replace(os.path.join(stem_dir, _piano_f), os.path.join(stem_dir, "other" + os.path.splitext(_piano_f)[1]))
        except Exception as merge_err:
            logger.warning(f"[job {request_id}] Synth->other merge error: {merge_err}")

        # Post-separation EQ + compression pass. Separation models leave
        # bleed and imbalance on certain stems — this nudges each stem
        # back toward clarity (EQ) and consistency (compression) before
        # the user ever hears them. ffmpeg's equalizer/acompressor filters
        # run in place on each matched stem, decode+reencode via a temp
        # file. Vocals: high-pass the low-end mud that leaks in from
        # bass/drums, then a small presence lift so words don't get
        # buried. Bass: cut the boxy low-mids where other stems bleed in
        # most, small lift on the fundamental so it doesn't feel thinned
        # out.
        EQ_PROFILES = {
            "vocals": "highpass=f=150,lowpass=f=14000,equalizer=f=300:t=q:w=1.5:g=-4,equalizer=f=4000:t=q:w=1:g=3",
            "bass": "equalizer=f=350:t=q:w=1.5:g=-4,equalizer=f=70:t=q:w=1:g=2",
            # Drums: strip sub-rumble bleed from bass, add snap/presence.
            "drums": "highpass=f=30,equalizer=f=3000:t=q:w=1:g=2",
            # Guitar: cut boxy low-mid bleed from bass/drums, lift presence.
            "guitar": "equalizer=f=300:t=q:w=1.5:g=-3,equalizer=f=2500:t=q:w=1:g=2",
            # Other/misc: general rumble cleanup, mild clarity lift.
            "other": "highpass=f=50,equalizer=f=1500:t=q:w=1:g=1",
        }
        # Gentle per-stem compressor (ffmpeg acompressor; threshold is
        # linear amplitude, not dB). Tames dynamic swings left over from
        # separation (quiet verse -> loud chorus, uneven pick/strum
        # levels) so each stem sits more evenly in the mix. Fast attack /
        # short release for percussive stems, slower for sustained ones.
        COMPRESSOR_PROFILES = {
            "vocals": "acompressor=threshold=0.126:ratio=3:attack=5:release=100:makeup=2",
            "bass": "acompressor=threshold=0.1:ratio=4:attack=10:release=150:makeup=2",
            "drums": "acompressor=threshold=0.178:ratio=4:attack=5:release=80:makeup=2",
            "guitar": "acompressor=threshold=0.126:ratio=3:attack=10:release=120:makeup=1.5",
            "other": "acompressor=threshold=0.126:ratio=3:attack=10:release=120:makeup=1.5",
        }
        # Harmonic exciter for bass and other. Adds audible upper
        # harmonics above the fundamental (ffmpeg's aexciter) so low,
        # fundamental-heavy content still reads as present and clear on
        # small speakers/earbuds that can't reproduce the fundamental
        # itself. freq sets the crossover above which harmonics are
        # generated — lower for bass to catch more of its harmonic
        # series, higher/lighter for the mixed "other" stem.
        EXCITER_PROFILES = {
            "bass": "aexciter=amount=1:drive=4:blend=0.25:freq=2000",
            "other": "aexciter=amount=1.5:drive=6:blend=0.3:freq=3000",
        }
        STEM_FILTER_CHAINS = {
            key: f"{EQ_PROFILES[key]},{COMPRESSOR_PROFILES[key]}"
            + (f",{EXCITER_PROFILES[key]}" if key in EXCITER_PROFILES else "")
            for key in EQ_PROFILES
        }
        # Extra polish (STEM_FX=off disables): dynamic EQ (cuts a problem
        # band only when it gets loud), multi-band compression, light
        # tanh saturation, per-stem volume balance, panning, and a final
        # limiter. If ffmpeg rejects any of it, the base chain above is
        # used instead, so a stem never fails.
        STEM_FX = os.getenv("STEM_FX", "off").strip().lower() not in ("0", "off", "false", "no")
        _mc = "-80/-80,-26/-26,0/-13"
        _mb = f"mcompand=args='0.005,0.1 6 {_mc} 120 | 0.003,0.05 6 {_mc} 500 | 0.0005,0.02 6 {_mc} 4000 | 0,0.025 6 {_mc} 20000',volume=4dB"
        _sat = "volume=1.4,asoftclip=type=tanh,volume=0.714"
        # ffmpeg 7+ renamed mode "cut" to "cutabove" (cut when loud); older
        # builds only know "cut". Ask ffmpeg which one it supports.
        try:
            _deq_help = subprocess.run(["ffmpeg", "-hide_banner", "-h", "filter=adynamicequalizer"], capture_output=True, text=True, timeout=20).stdout
            _deq_mode = "cutabove" if "cutabove" in _deq_help else "cut"
        except Exception:
            _deq_mode = "cut"
        def _deq(freq, thr="0.06"):
            return f"adynamicequalizer=threshold={thr}:dfrequency={freq}:dqfactor=2:tfrequency={freq}:tqfactor=2:attack=10:release=100:ratio=2:mode={_deq_mode}"
        FX_PROFILES = {
            "vocals": f"{_deq(5500)},volume=0dB",
            "drums": f"{_deq(400)},{_mb},{_sat},volume=-1dB",
            "bass": f"{_deq(250)},{_sat},volume=4dB",
            "guitar": f"{_deq(3000)},{_mb},{_sat},stereotools=sbal=-0.25,volume=-2dB",
            "other": f"{_deq(300)},{_mb},{_sat},stereotools=slev=1.25,volume=-3dB",
        }
        if STEM_FX:
            STEM_FILTER_CHAINS = {
                key: f"{chain},{FX_PROFILES[key]},alimiter=limit=0.95"
                for key, chain in STEM_FILTER_CHAINS.items()
            }
        # "other" is a catch-all full of leftover bleed. The polish chain
        # above (exciter, multiband, saturation, widening) made it sound
        # worse by boosting that bleed, so it gets its own cleanup instead,
        # chosen by ear against the raw stem: trim muddy lows and watery
        # highs, light denoise, turn the centre down (leftover vocal/bass/
        # drum bleed sits there; synths and pads are usually wide), and a
        # gentle gate.
        STEM_FILTER_CHAINS["other"] = (
            "highpass=f=90,lowpass=f=15000,equalizer=f=1500:t=q:w=1:g=1,"
            "afftdn=nr=14:nf=-40,stereotools=mlev=0.6,"
            "agate=threshold=0.01:ratio=1.5:range=0.5:attack=10:release=250,"
            "alimiter=limit=0.95"
        )
        OTHER_FALLBACK_CHAIN = "highpass=f=90,equalizer=f=1500:t=q:w=1:g=1,alimiter=limit=0.95"
        def _polish_stem(f):
            lower_f = f.lower()
            for key, filter_chain in STEM_FILTER_CHAINS.items():
                if key in lower_f:
                    if key in STEM_POLISH_SKIP:
                        logger.info(f"[job {request_id}] Polish skipped for {f} (STEM_POLISH_SKIP)")
                        break
                    src_path = os.path.join(stem_dir, f)
                    tmp_path = src_path + ".eq_tmp" + os.path.splitext(f)[1]
                    gate_filter = None
                    if STEM_GATE and key in STEM_GATE_STEMS:
                        gate_filter = _build_gate_filter(src_path)
                        logger.info(f"[job {request_id}] Noise gate for {f}: {gate_filter or 'skipped (silent/unmeasurable)'}")
                    eq_cmd = [
                        "ffmpeg", "-y", "-i", src_path,
                        "-af", f"{gate_filter},{filter_chain}" if gate_filter else filter_chain,
                        tmp_path,
                    ]
                    eq_result = subprocess.run(eq_cmd, capture_output=True, text=True, timeout=400)
                    if eq_result.returncode != 0 and (STEM_FX or key == "other"):
                        logger.warning(f"[job {request_id}] FX chain failed on {f}, retrying base chain: {eq_result.stderr[-300:]}")
                        if key == "other":
                            base_chain = OTHER_FALLBACK_CHAIN
                        else:
                            base_chain = f"{EQ_PROFILES[key]},{COMPRESSOR_PROFILES[key]}" + (f",{EXCITER_PROFILES[key]}" if key in EXCITER_PROFILES else "")
                        eq_cmd[eq_cmd.index("-af") + 1] = f"{gate_filter},{base_chain}" if gate_filter else base_chain
                        eq_result = subprocess.run(eq_cmd, capture_output=True, text=True, timeout=400)
                    if eq_result.returncode == 0 and os.path.exists(tmp_path):
                        os.replace(tmp_path, src_path)
                        logger.info(f"[job {request_id}] Applied EQ+compressor ({key}) to {f}")
                    else:
                        logger.warning(f"[job {request_id}] EQ/compressor pass failed on {f}, keeping unprocessed: {eq_result.stderr}")
                        if os.path.exists(tmp_path):
                            os.remove(tmp_path)
                    break

        # Polish all stems at once (the server has a few CPU cores; doing
        # them one after another was the slowest part of a split).
        _polish_files = list(os.listdir(stem_dir))
        _polish_workers = max(1, min(len(_polish_files), int(os.getenv("POLISH_WORKERS", "3"))))
        with concurrent.futures.ThreadPoolExecutor(max_workers=_polish_workers) as _pool:
            list(_pool.map(_polish_stem, _polish_files))

        # Bass cleaner (BASS_CLEANER=on) runs right here in the split, on the
        # bass stem as soon as it's separated, before the zip is built.
        # (The BS-RoFormer second engine still runs hidden in the background
        # after a stem is saved to the library.)
        try:
            import bass_cleaner
            if bass_cleaner.enabled():
                for _bf in os.listdir(stem_dir):
                    if "bass" in _bf.lower():
                        _summary = bass_cleaner.run_loop(os.path.join(stem_dir, _bf))
                        logger.info(f"[job {request_id}] Bass cleaner (in split): {_summary}")
                        break
        except Exception as bc_err:
            logger.warning(f"[job {request_id}] Bass cleaner skipped: {bc_err}")

        # Build the zip in memory and upload straight to R2, keyed by this
        # request's uuid so it can never collide with any other split's zip
        # — past or future, same filename or not.
        zip_buffer = io.BytesIO()
        with zipfile.ZipFile(zip_buffer, "w") as zf:
            for root, _dirs, files in os.walk(stem_dir):
                for f in files:
                    file_full_path = os.path.join(root, f)
                    arcname = os.path.relpath(file_full_path, stem_dir)
                    zf.write(file_full_path, arcname)
        zip_bytes = zip_buffer.getvalue()

        zip_path = f"splits/{request_id}_{filename.rsplit('.', 1)[0]}_stems.zip"
        logger.info(f"[job {request_id}] Uploading zip to R2: {zip_path} ({len(zip_bytes)} bytes)")
        r2_upload_bytes(zip_path, zip_bytes)

        # The original upload used to be kept permanently alongside the zip
        # so users could re-download the whole song — but keeping a full
        # copy of every original on top of its 5-stem zip was the main
        # thing filling up the disk. Customers need the stems, not the
        # source file, so just delete it once the split is done.
        try:
            os.remove(file_path)
        except Exception as orig_err:
            logger.warning(f"[job {request_id}] Could not remove original upload: {orig_err}")
        orig_path = None

        # The Demucs output dir is no longer needed now that the zip (and
        # original) are safely saved elsewhere — clean up this request's
        # work dir so /tmp doesn't fill up over time.
        try:
            shutil.rmtree(upload_dir, ignore_errors=True)
        except Exception as cleanup_err:
            logger.warning(f"[job {request_id}] Cleanup of {upload_dir} failed: {cleanup_err}")

        stem_record = db.query(Stem).filter(Stem.id == stem_id).first()
        if stem_record:
            stem_record.zip_path = zip_path
            stem_record.orig_path = orig_path
            stem_record.status = "done"
            db.commit()
        logger.info(f"[job {request_id}] Stem split successful, saved as ID {stem_id}")

    except Exception as e:
        logger.error(f"[job {request_id}] Split error: {str(e)}", exc_info=True)
        try:
            shutil.rmtree(upload_dir, ignore_errors=True)
        except Exception:
            pass
        stem_record = db.query(Stem).filter(Stem.id == stem_id).first()
        if stem_record:
            stem_record.status = "error"
            stem_record.error_message = str(e)
            db.commit()
    finally:
        db.close()
