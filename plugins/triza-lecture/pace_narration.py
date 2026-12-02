"""Calibrate a PCM16 narration page, keeping explicitly timed classroom pauses intact."""
import argparse
import json
import os
import re
from pathlib import Path
import shutil
import subprocess
import tempfile
import wave


DEFAULT_CPM = 270
PERIOD_PAUSE_SECONDS = 1.0


def narration_pauses(text, cues, period_seconds=PERIOD_PAUSE_SECONDS):
    """Return pause anchors in the spoken text, before any engine-specific respelling."""
    paragraphs = text.splitlines()
    anchors = {}
    for index, paragraph in enumerate(paragraphs):
        for match in re.finditer(r'。[”’」』]*', paragraph):
            anchors[index, match.end()] = {"period_seconds": period_seconds, "director_seconds": 0.0}
    for cue in cues:
        if "silence_seconds" not in cue:
            continue
        before = cue["before_paragraph"]
        if not 0 <= before <= len(paragraphs):
            raise ValueError("Pause cue outside the spoken text")
        key = (before - 1, len(paragraphs[before - 1])) if before else (0, 0)
        anchor = anchors.setdefault(key, {"period_seconds": 0.0, "director_seconds": 0.0})
        anchor["director_seconds"] += cue["silence_seconds"]
    return [
        dict(paragraph=paragraph, char_offset=offset, seconds=max(lengths.values()), **lengths)
        for (paragraph, offset), lengths in sorted(anchors.items())
    ]


def find_ffmpeg(explicit):
    if explicit:
        return explicit
    executable = shutil.which("ffmpeg")
    if executable:
        return executable
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


def fit_page(source, destination, chars, pauses, cpm, ffmpeg):
    if source.resolve() == destination.resolve():
        raise ValueError("Use a separate output file")
    if chars <= 0 or cpm <= 0:
        raise ValueError("Character count and target CPM must be positive")
    with wave.open(str(source), "rb") as wav:
        if wav.getsampwidth() != 2 or wav.getcomptype() != "NONE":
            raise ValueError("Input must be an uncompressed PCM16 WAV")
        rate, channels = wav.getframerate(), wav.getnchannels()
        total = wav.getnframes()
        data = wav.readframes(total)
    width = 2 * channels
    if len(data) != total * width:
        raise ValueError("Incomplete input WAV")
    blocks = []
    cursor = 0
    for start, length in sorted(pauses):
        if length <= 0 or not cursor <= start < start + length <= total:
            raise ValueError("Invalid or overlapping pause")
        gap = data[start * width:(start + length) * width]
        if any(gap):
            raise ValueError("Declared pause contains nonzero samples")
        blocks.extend([("speech", data[cursor * width:start * width]), ("pause", gap)])
        cursor = start + length
    blocks.append(("speech", data[cursor * width:]))
    speech_frames = total - sum(length for _, length in pauses)
    if speech_frames <= 0:
        raise ValueError("Input has no narration time")
    factor = speech_frames * cpm / (rate * chars * 60)
    # Split large speedups into factors <= 2 so atempo uses overlap-add at every stage.
    factors = []
    while factor > 2 or factor < 0.5:
        step = 2 if factor > 2 else 0.5
        factors.append(step)
        factor /= step
    filters = ",".join(f"atempo={value:.10g}" for value in [*factors, factor])
    pcm = ["-f", "s16le", "-ar", str(rate), "-ac", str(channels)]
    command = [ffmpeg, "-nostdin", "-v", "error", *pcm, "-i", "pipe:0",
               "-af", filters, *pcm, "pipe:1"]
    frames = 0
    timing = []
    with tempfile.TemporaryDirectory(dir=destination.parent) as work:
        temp = Path(work) / "paced.wav"
        with wave.open(str(temp), "wb") as out:
            out.setparams((channels, 2, rate, 0, "NONE", "not compressed"))
            for kind, block in blocks:
                if not block:
                    continue
                audio = block
                if kind == "speech":
                    audio = subprocess.run(command, input=block, stdout=subprocess.PIPE,
                                           check=True).stdout
                    if not audio or len(audio) % width:
                        raise ValueError("Tempo adjustment returned an incomplete speech block")
                end = frames + len(audio) // width
                timing.append(dict(kind=kind, input_frames=len(block) // width,
                                   start_frame=frames, end_frame=end))
                frames = end
                out.writeframesraw(audio)
        spoken = frames - sum(length for _, length in pauses)
        os.replace(temp, destination)
    return dict(target_cpm=cpm, measured_cpm=round(chars * 60 * rate / spoken, 2),
                chars=chars, rate_hz=rate, total_seconds=round(frames / rate, 4),
                blocks=timing)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    parser.add_argument("--chars", required=True, type=int, help="spoken letters, digits and Han characters")
    parser.add_argument("--cpm", type=int, default=DEFAULT_CPM)
    parser.add_argument("--pause", action="append", default=[], metavar="START_FRAME:FRAMES",
                        help="preserve an explicit zero-PCM pause, repeat for each pause")
    parser.add_argument("--ffmpeg", help="ffmpeg executable if not on PATH")
    args = parser.parse_args()
    try:
        pauses = [tuple(map(int, item.split(":"))) for item in args.pause]
        result = fit_page(args.source, args.destination, args.chars, pauses,
                          args.cpm, find_ffmpeg(args.ffmpeg))
    except (ValueError, OSError, ImportError, wave.Error, subprocess.CalledProcessError) as exc:
        parser.exit(1, f"Could not pace narration: {exc}\n")
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
