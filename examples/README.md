# API Examples

Lean examples for the ASR transcription service.



## Quick Start

```bash
# Start server
sudo docker compose up -d

# Run examples
uv run examples/01_basic_transcription.py audio.mp3
uv run examples/02_batch_processing.py data/input/
uv run examples/03_health_status.py
```

## Examples

| Script | Description |
|--------|-------------|
| `01_basic_transcription.py` | Transcribe single file |
| `02_batch_processing.py` | Transcribe directory |
| `03_health_status.py` | Check service health |
| `example_usage.py` | Run all examples |

## API Endpoints

| Method | Endpoint | Response |
|--------|----------|----------|
| `POST` | `/transcribe` | `{text, inference_time_ms}` |
| `GET` | `/health` | `{status, model: {loaded, model_id, device, load_time_ms, vram_*}}` |

## Timing Metrics

- **`load_time_ms`**: Model download + initialization + warmup (measured in `/health`)
- **`inference_time_ms`**: Pure transcription time (measured in `/transcribe`)
- **Total time**: Includes network overhead, shown in examples

## Usage

```python
import requests

# Transcribe
with open('audio.mp3', 'rb') as f:
    r = requests.post('http://localhost:8002/transcribe', files={'file': f}).json()
print(f"{r['text']} ({r['inference_time_ms']}ms)")

# Health
r = requests.get('http://localhost:8002/health').json()
print(f"Load time: {r['model']['load_time_ms']}ms")
```

## Notes

- Model loads on startup, stays loaded for performance
- To free VRAM: `sudo docker compose restart asr`
- Supported formats: mp3, wav, flac, ogg, m4a, webm, aac
