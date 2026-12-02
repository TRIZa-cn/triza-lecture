"""Retiming for Mandarin lecture WAVs using measured, sample-accurate cue maps."""
import argparse
import hashlib
import json
import subprocess
import wave
from pathlib import Path

from pace_narration import find_ffmpeg


def read_pcm(path):
    with wave.open(str(path), "rb") as wav:
        if wav.getsampwidth() != 2 or wav.getcomptype() != "NONE":
            raise ValueError("Expected uncompressed PCM16 WAV")
        return wav.getframerate(), wav.getnchannels(), wav.readframes(wav.getnframes())


def write_pcm(path, rate, channels, audio):
    with wave.open(str(path), "wb") as wav:
        wav.setparams((channels, 2, rate, 0, "NONE", "not compressed"))
        wav.writeframes(audio)


def remap_frame(frame, mapping):
    for left, right, start, end in mapping:
        if left <= frame <= right:
            return round(start + (end - start) * (frame - left) / max(1, right - left))
    raise ValueError(f"Cue outside track: {frame}")


def _adjust(block, factor, rate, channels, ffmpeg):
    fmt = ["-f", "s16le", "-ar", str(rate), "-ac", str(channels)]
    cmd = [ffmpeg, "-nostdin", "-v", "error", *fmt, "-i", "pipe:0",
           "-af", f"atempo={factor:.6f}", *fmt, "pipe:1"]
    result = subprocess.run(cmd, input=block, capture_output=True, check=True).stdout
    if not result or len(result) % (2 * channels):
        raise ValueError("Incomplete PCM output after tempo adjustment")
    return result


def retime(source, cues, destination, ffmpeg=None):
    if source.resolve() == destination.resolve():
        raise ValueError("Choose a separate WAV destination")
    raw_digest = hashlib.sha256(source.read_bytes()).hexdigest()
    if cues.get("hash") != raw_digest:
        raise ValueError("Cue metadata and WAV digest do not match")
    rate, channels, pcm = read_pcm(source)
    width = 2 * channels
    if cues.get("rate") != rate:
        raise ValueError("Cue sample rate does not match WAV")
    total = len(pcm) // width
    rows = cues["timings"]
    previous = 0
    for row in rows:
        start, end = (round(row[key] * rate) for key in ("start", "end"))
        if not previous <= start < end <= total:
            raise ValueError("Speech cue order or bounds invalid")
        previous = end
    planned = sorted((item["start_sample"], item["samples"]) for item in cues["silences"])
    placement = []
    groups = []
    durations = []
    result, rewritten = bytearray(), []
    cursor = 0
    row_index = 0

    def add(left, right, audio):
        start = len(result) // width
        result.extend(audio)
        placement.append((left, right, start, len(result) // width))

    for gap_start, length in [*planned, (total, 0)]:
        if not cursor <= gap_start <= gap_start + length <= total:
            raise ValueError("Pause order or bounds invalid")
        utterances = []
        while row_index < len(rows) and round(rows[row_index]["end"] * rate) <= gap_start:
            row = rows[row_index]
            if round(row["start"] * rate) < cursor:
                raise ValueError("Speech cue overlaps a declared pause")
            utterances.append(row)
            row_index += 1
        block = pcm[cursor * width:gap_start * width]
        if block:
            chars = sum(char.isalnum() for row in utterances for char in row["text"])
            seconds = (gap_start - cursor) / rate
            cpm = chars * 60 / seconds if chars else 0.
            factor = 1.
            if len(utterances) >= 1 and chars >= 17 and seconds >= 2:
                if cpm < 215:
                    factor = min(1.08, 215 / max(cpm, 1))
                elif cpm > 315:
                    factor = max(.92, 315 / cpm)
            if factor != 1:
                ffmpeg = find_ffmpeg(ffmpeg)
                block = _adjust(block, factor, rate, channels, ffmpeg)
            add(cursor, gap_start, block)
            actual = chars * 60 / (len(block) / (width * rate)) if chars else 0.
            groups.append({"cpm_before": cpm, "cpm_after": actual, "speed": factor, "chars": chars})
        if length:
            end = gap_start + length
            if any(pcm[gap_start * width:end * width]):
                raise ValueError("Declared gap is not PCM zero")
            previous_text = (rows[row_index - 1]["text"] if row_index else "").rstrip("”’」』")
            # Preserve long classroom waits and question waits. Rephrase routine
            # near-one-second period gaps without touching acoustic breaths.
            ordinary = .96 <= length / rate <= 1.04 and previous_text.endswith("。")
            hold = .70 if end == total else (.63 if sum(ch.isalnum() for ch in previous_text) >= 24 else .48)
            size = round(hold * rate) if ordinary else length
            rewritten.append({"start_sample": len(result) // width, "samples": size})
            durations.append({"was_seconds": length / rate, "is_seconds": size / rate})
            add(gap_start, end, bytes(size * width))
        cursor = gap_start + length
    if row_index != len(rows):
        raise ValueError("A speech cue passed outside the checked ranges")
    write_pcm(destination, rate, channels, result)
    return {
        **cues, "hash": hashlib.sha256(destination.read_bytes()).hexdigest(),
        "seconds": len(result) / (width * rate), "silences": rewritten,
        "timings": [{**row, **{key: remap_frame(round(row[key] * rate), placement) / rate
                              for key in ("start", "end")}} for row in rows],
        "frame_map": placement, "tempo_groups": groups, "pause_edits": durations,
        "original_seconds": total / rate, "original_hash": raw_digest,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("cues", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--ffmpeg")
    args = parser.parse_args()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    manifest = retime(args.source, json.loads(args.cues.read_text(encoding="utf-8-sig")),
                      args.output, args.ffmpeg)
    args.output.with_suffix(".json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2),
                                                encoding="utf-8")


if __name__ == "__main__":
    main()

