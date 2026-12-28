#!/usr/bin/env python3
"""FIKRA STUDIO V5.1 PRO ULTIMATE — Word-Level Arabic Voice Aligner.

Uses `faster-whisper` (CPU int8) to align spoken Arabic voiceover down to
millisecond word timestamps, outputting `word_timestamps.json`.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any, Dict, List


def align_audio(
    audio_path: Path,
    language: str = "ar",
    model_size: str = "base",
    compute_type: str = "int8",
) -> Dict[str, Any]:
    import subprocess
    import numpy as np
    from faster_whisper import WhisperModel

    # Decode via ffmpeg to 16kHz mono float32 PCM (avoids PyAV metadata_errors bug)
    proc = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", str(audio_path), "-f", "f32le", "-acodec", "pcm_f32le", "-ac", "1", "-ar", "16000", "-"],
        capture_output=True,
        check=True,
    )
    audio_np = np.frombuffer(proc.stdout, dtype=np.float32)

    model = WhisperModel(model_size, device="cpu", compute_type=compute_type)
    segments, info = model.transcribe(
        audio_np,
        language=language,
        word_timestamps=True,
        vad_filter=True,
        vad_parameters={"min_silence_duration_ms": 220},
    )

    words: List[Dict[str, Any]] = []
    segs_out: List[Dict[str, Any]] = []
    for seg in segments:
        seg_words = []
        for w in seg.words or []:
            entry = {
                "word": w.word.strip(),
                "start_ms": int(round(w.start * 1000)),
                "end_ms": int(round(w.end * 1000)),
                "start_s": round(w.start, 3),
                "end_s": round(w.end, 3),
                "prob": round(float(getattr(w, "probability", 1.0)), 3),
            }
            if entry["word"]:
                words.append(entry)
                seg_words.append(entry)
        segs_out.append(
            {
                "text": seg.text.strip(),
                "start_s": round(seg.start, 3),
                "end_s": round(seg.end, 3),
                "words": seg_words,
            }
        )

    duration = float(getattr(info, "duration", 0.0) or 0.0)
    first_word_s = words[0]["start_s"] if words else None
    last_word_s = words[-1]["end_s"] if words else None
    return {
        "audio": str(audio_path),
        "language": language,
        "model": model_size,
        "duration_s": round(duration, 3),
        "word_count": len(words),
        "first_word_s": first_word_s,
        "last_word_s": last_word_s,
        "segments": segs_out,
        "words": words,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Align Arabic voiceover to millisecond word timestamps.")
    parser.add_argument("audio", help="Input WAV/MP3/M4A file")
    parser.add_argument("--out", default="word_timestamps.json", help="Output JSON path")
    parser.add_argument("--lang", default="ar", help="Language code (default: ar)")
    parser.add_argument("--model", default="base", help="Whisper model size (tiny/base/small)")
    args = parser.parse_args(argv)

    result = align_audio(Path(args.audio).resolve(), language=args.lang, model_size=args.model)
    out = Path(args.out).resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"OK -> {out} ({result['word_count']} words, first={result['first_word_s']}s, dur={result['duration_s']}s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
