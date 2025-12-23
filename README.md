# ASR Service

Speech-to-text service using NVIDIA Parakeet TDT 0.6B model.

## Quick Start

### Local Development

```bash
# Install dependencies
uv sync

# CLI usage
python cli.py data/input/audio.wav
python cli.py data/input/audio.mp3 -o data/output/result.txt
```

### Docker (GPU)

```bash
docker compose up --build

# Test
curl -X POST -F "file=@audio.mp3" http://localhost:8002/transcribe
```

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/transcribe` | POST | Upload audio, get transcription |
| `/model/load` | POST | Load model to VRAM |
| `/model/unload` | POST | Unload model from VRAM |
| `/health` | GET | Service status + VRAM metrics |

## Configuration

Environment variables:

| Variable | Default | Description |
|----------|---------|-------------|
| `ASR_MODEL_ID` | `nvidia/parakeet-tdt-0.6b-v3` | Model identifier |
| `ASR_CACHE_DIR` | `models` | Model cache directory |
| `ASR_DEVICE` | `cuda` | Device (`cuda` or `cpu`) |
| `ASR_LOAD_ON_STARTUP` | `true` | Auto-load model on startup |

## Important: Single Worker Only

**Do NOT run with multiple workers.** Each worker loads its own model copy, doubling VRAM usage.

```bash
# Correct
uvicorn asr.api:app --workers 1

# Wrong - will OOM
uvicorn asr.api:app --workers 4
```

## Supported Audio Formats

mp3, wav, flac, ogg, m4a, webm, aac

Requires FFmpeg installed for format conversion.

