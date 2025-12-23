#!/usr/bin/env python3
"""Transcribe audio file via API. Usage: uv run examples/01_basic_transcription.py [audio_file] [server_url]"""

import sys, time
from pathlib import Path
import requests

def main():
    t0 = time.perf_counter()
    url = (sys.argv[2] if len(sys.argv) > 2 else "http://localhost:8002").rstrip("/")
    audio = Path(sys.argv[1]) if len(sys.argv) > 1 else next((Path(__file__).parent.parent / "data/input").glob("*"), None)
    
    if not audio or not audio.exists():
        sys.exit(f"Usage: {sys.argv[0]} <audio_file> [server_url]")
    
    print(f"Transcribing: {audio.name}")
    with open(audio, 'rb') as f:
        r = requests.post(f"{url}/transcribe", files={'file': (audio.name, f)}, timeout=300).json()
    
    print(f"\n{'='*70}\n{r['text']}\n{'='*70}")
    
    out = Path(__file__).parent.parent / "data/output" / f"{audio.stem}.txt"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(r['text'])
    
    total_ms = (time.perf_counter() - t0) * 1000
    print(f"\n⏱ Inference: {r['inference_time_ms']:.0f}ms | Total: {total_ms:.0f}ms")
    print(f"✓ Saved: {out}")

if __name__ == "__main__":
    main()
