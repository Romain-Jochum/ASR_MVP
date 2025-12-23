<div align="center">

![ASR-MVP Example](assets/example.png)

# ASR-MVP

**Speech-to-text service using NVIDIA Parakeet TDT 0.6B V3 model**

</div>

---

## Quick Start

### Local Development

```bash
# Install dependencies
uv sync

# CLI usage
python cli.py data/input/audio.wav
python cli.py data/input/audio.mp3 -o data/output/result.txt
```

### Docker Deployment

```bash
# Build and start the service
docker compose up --build

# Test the API
curl -X POST -F "file=@audio.mp3" http://localhost:8002/transcribe
```

## API Reference

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/transcribe` | `POST` | Upload audio file and receive transcription |
| `/model/load` | `POST` | Load model into VRAM |
| `/model/unload` | `POST` | Unload model from VRAM |
| `/health` | `GET` | Service status and VRAM metrics |

## Configuration

Configure the service using environment variables:

| Variable | Default | Description |
|----------|---------|-------------|
| `ASR_MODEL_ID` | `nvidia/parakeet-tdt-0.6b-v3` | Hugging Face model identifier |
| `ASR_CACHE_DIR` | `models` | Local model cache directory |
| `ASR_DEVICE` | `cuda` | Compute device (`cuda` or `cpu`) |
| `ASR_LOAD_ON_STARTUP` | `true` | Automatically load model on service startup |

## Important Notes

### Single Worker Requirement

**Do not run with multiple workers.** Each worker loads its own model copy, which will double VRAM usage and may cause out-of-memory errors.

```bash
# Correct: Single worker
uvicorn asr.api:app --workers 1

# Incorrect: Will cause OOM errors
uvicorn asr.api:app --workers 4
```

### Supported Audio Formats

The service supports the following audio formats:

- MP3
- WAV
- FLAC
- OGG
- M4A
- WebM
- AAC

**Note:** FFmpeg must be installed for format conversion.