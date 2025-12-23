#!/usr/bin/env python3
"""Check service health. Usage: uv run examples/03_health_status.py [server_url]"""

import sys, time
import requests

def main():
    t0 = time.perf_counter()
    url = (sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8002").rstrip("/")
    
    try:
        r = requests.get(f"{url}/health", timeout=5).json()
        m = r["model"]
        total_ms = (time.perf_counter() - t0) * 1000
        
        print(f"Status: {r['status']} | Model: {m['model_id']} | Device: {m['device']}")
        if m["load_time_ms"]:
            print(f"Model load: {m['load_time_ms']:.0f}ms (download + init + warmup)")
        if m["vram_allocated_mb"]:
            print(f"VRAM: {m['vram_allocated_mb']:.0f}MB allocated, {m['vram_reserved_mb']:.0f}MB reserved")
        print(f"\n⏱ Request: {total_ms:.0f}ms")
    except requests.RequestException:
        sys.exit(f"Cannot connect to {url}")

if __name__ == "__main__":
    main()
