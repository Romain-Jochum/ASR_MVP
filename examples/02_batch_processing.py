#!/usr/bin/env python3
"""Batch transcribe audio files. Usage: uv run examples/02_batch_processing.py [input_dir] [server_url]"""

import sys, time
from pathlib import Path
import requests

FORMATS = {"mp3", "wav", "flac", "ogg", "m4a", "webm", "aac"}

def main():
    t0 = time.perf_counter()
    input_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent.parent / "data/input"
    url = (sys.argv[2] if len(sys.argv) > 2 else "http://localhost:8002").rstrip("/")
    output_dir = Path(__file__).parent.parent / "data/output"
    output_dir.mkdir(parents=True, exist_ok=True)
    
    files = [f for f in input_dir.glob("*") if f.suffix.lower().lstrip(".") in FORMATS]
    if not files:
        sys.exit(f"No audio files in {input_dir}")
    
    print(f"Processing {len(files)} file(s)...\n")
    inference_ms = 0
    
    for i, f in enumerate(files, 1):
        print(f"[{i}/{len(files)}] {f.name}", end=" ")
        try:
            with open(f, 'rb') as audio:
                r = requests.post(f"{url}/transcribe", files={'file': (f.name, audio)}, timeout=300).json()
            (output_dir / f"{f.stem}.txt").write_text(r['text'])
            inference_ms += r['inference_time_ms']
            print(f"✓ {r['inference_time_ms']:.0f}ms")
        except Exception as e:
            print(f"✗ {e}")
    
    total_ms = (time.perf_counter() - t0) * 1000
    print(f"\n⏱ Inference: {inference_ms:.0f}ms | Total: {total_ms:.0f}ms")

if __name__ == "__main__":
    main()
