"""Transcribe a short excerpt locally and measure low-energy intervals against its media clock."""
import argparse
import json
import math
import os
from pathlib import Path
import subprocess

import numpy as np
import sherpa_onnx

from pace_narration import find_ffmpeg


SAMPLE_RATE = 16000
MODEL_NAME = "sherpa-onnx-sense-voice-zh-en-ja-ko-yue-int8-2024-07-17"


def quiet_intervals(samples, origin, threshold_dbfs=-45.0, minimum_seconds=0.15):
    """Contiguous 10 ms RMS frames below threshold; absolute media times."""
    window = SAMPLE_RATE // 100
    first = None
    intervals = []
    for start in range(0, len(samples) + window, window):
        frame = samples[start:start + window]
        quiet = len(frame) > 0 and np.mean(frame**2) < 10**(threshold_dbfs / 10)
        if quiet and first is None:
            first = start
        if not quiet and first is not None:
            end = min(start, len(samples))
            seconds = (end - first) / SAMPLE_RATE
            if seconds >= minimum_seconds:
                intervals.append({"start": round(origin + first / SAMPLE_RATE, 3),
                                  "end": round(origin + end / SAMPLE_RATE, 3),
                                  "seconds": round(seconds, 3)})
            first = None
    return intervals


def analyze(media, start, duration, model_dir, ffmpeg=None):
    if not all(math.isfinite(v) for v in (start, duration)) or start < 0 or duration <= 0:
        raise ValueError("Start must be nonnegative and duration must be positive and finite")
    command = [find_ffmpeg(ffmpeg), "-v", "error", "-ss", str(start), "-i", str(media),
               "-t", str(duration), "-map", "0:a:0", "-ac", "1", "-ar", str(SAMPLE_RATE),
               "-f", "s16le", "-c:a", "pcm_s16le", "pipe:1"]
    pcm = subprocess.run(command, stdout=subprocess.PIPE, check=True).stdout
    if not pcm:
        raise ValueError("The requested interval contains no audio frames")
    samples = np.frombuffer(pcm, dtype="<i2").astype(np.float32) / 32768
    recognizer = sherpa_onnx.OfflineRecognizer.from_sense_voice(
        model=str(model_dir / "model.int8.onnx"), tokens=str(model_dir / "tokens.txt"),
        language="zh", use_itn=False, num_threads=3, provider="cpu")
    text, estimated_starts = "", []
    if np.any(samples):
        stream = recognizer.create_stream()
        stream.accept_waveform(SAMPLE_RATE, samples)
        recognizer.decode_stream(stream)
        result = stream.result
        text = result.text
        if len(result.tokens) == len(result.timestamps):
            estimated_starts = [{"token": token, "at": round(start + t, 3)}
                                for token, t in zip(result.tokens, result.timestamps)]
    return {"media": str(media.resolve()), "start": start,
            "end": round(start + len(samples) / SAMPLE_RATE, 3),
            "recognizer": str(model_dir.resolve()), "transcript": text,
            "estimated_token_starts": estimated_starts, "quiet_measurement": {
                "threshold_dbfs": -45, "window_ms": 10, "minimum_ms": 150,
                "intervals": quiet_intervals(samples, start)}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("media", type=Path)
    parser.add_argument("--start", type=float, default=0, help="Seconds from start of media")
    parser.add_argument("--duration", type=float, default=15, help="Length of the excerpt in seconds")
    parser.add_argument("--model-dir", type=Path, help="Local model.int8.onnx and tokens.txt directory")
    parser.add_argument("--ffmpeg", help="Optional FFmpeg executable path")
    args = parser.parse_args()
    model_dir = args.model_dir
    if model_dir is None and os.environ.get("LOCALAPPDATA"):
        model_dir = Path(os.environ["LOCALAPPDATA"]) / "TRIZa/LectureAudioReview" / MODEL_NAME
    if model_dir is None or not all((model_dir / n).is_file() for n in ("model.int8.onnx", "tokens.txt")):
        parser.error("Supply --model-dir with the downloaded SenseVoice model and tokens")
    print(json.dumps(analyze(args.media, args.start, args.duration, model_dir, args.ffmpeg),
                     ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
