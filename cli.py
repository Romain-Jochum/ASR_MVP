#!/usr/bin/env python3
"""CLI for ASR transcription."""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))

from asr.audio import AudioProcessor
from asr.model import service


def main():
    parser = argparse.ArgumentParser(description="Transcribe audio files")
    parser.add_argument("audio", help="Path to audio file")
    parser.add_argument("-o", "--output", help="Output file path (default: stdout)")
    args = parser.parse_args()

    if not Path(args.audio).exists():
        print(f"Error: File not found: {args.audio}", file=sys.stderr)
        sys.exit(1)

    if not AudioProcessor.validate(args.audio):
        print(f"Error: Unsupported audio format", file=sys.stderr)
        sys.exit(1)

    print("Loading model...", file=sys.stderr)
    service.load()

    print("Transcribing...", file=sys.stderr)
    with AudioProcessor.to_wav(args.audio) as wav_path:
        text = service.transcribe(wav_path)

    if args.output:
        Path(args.output).parent.mkdir(parents=True, exist_ok=True)
        Path(args.output).write_text(text)
        print(f"Saved to {args.output}", file=sys.stderr)
    else:
        print(text)


if __name__ == "__main__":
    main()

