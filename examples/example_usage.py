#!/usr/bin/env python3
"""Run all examples. Usage: uv run examples/example_usage.py [server_url]"""

import sys, subprocess, time
from pathlib import Path

def main():
    t0 = time.perf_counter()
    url = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8002"
    examples = ["03_health_status.py", "01_basic_transcription.py", "02_batch_processing.py"]
    
    print(f"{'='*50}\nRunning examples against {url}\n{'='*50}\n")
    
    for ex in examples:
        path = Path(__file__).parent / ex
        if not path.exists():
            continue
        print(f"▶ {ex}")
        subprocess.run([sys.executable, str(path), url], timeout=300)
        print()
    
    print(f"{'='*50}\n⏱ Total: {(time.perf_counter() - t0) * 1000:.0f}ms\nResults in data/output/")

if __name__ == "__main__":
    main()
