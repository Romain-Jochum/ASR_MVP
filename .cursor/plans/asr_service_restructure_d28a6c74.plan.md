---
name: ASR Service Restructure
overview: Restructure into a minimal, production-ready OOP architecture with CLI, FastAPI on port 8002, Docker deployment, Pydantic validation, and local model storage - optimized for VRAM persistence and fast inference.
todos:
  - id: structure
    content: Create folder structure (src/asr/, models/, data/output/)
    status: pending
  - id: schemas
    content: Create Pydantic schemas for API validation (~25 lines)
    status: pending
  - id: audio-processor
    content: Implement AudioProcessor with format validation (~30 lines)
    status: pending
  - id: asr-service
    content: Implement ASRService singleton with VRAM persistence (~50 lines)
    status: pending
  - id: cli
    content: Create CLI with argparse and output file support (~30 lines)
    status: pending
  - id: api
    content: Create FastAPI app on port 8002 with Pydantic responses (~40 lines)
    status: pending
  - id: pyproject
    content: Update pyproject.toml with new dependencies for UV
    status: pending
  - id: docker
    content: Create Dockerfile + docker-compose.yml with GPU support
    status: pending
  - id: readme
    content: Update README with setup and usage instructions
    status: pending
---

# ASR Service Restructure Plan

## Project Structure

```
last_chance/
├── src/
│   └── asr/
│       ├── __init__.py
│       ├── schemas.py     # Pydantic models
│       ├── audio.py       # AudioProcessor class
│       ├── model.py       # ASRService (singleton)
│       └── api.py         # FastAPI app
├── models/                # Local model weights
├── data/
│   ├── input/             # CLI input files
│   └── output/            # CLI output files
├── Dockerfile
├── docker-compose.yml
├── pyproject.toml
├── README.md
└── cli.py
```

## Architecture

```mermaid
flowchart LR
    subgraph input [Input]
        CLI[CLI]
        API[FastAPI:8002]
    end
    
    subgraph validation [Validation]
        PYD[Pydantic Schemas]
    end
    
    subgraph core [Core]
        AP[AudioProcessor]
        ASR[ASRService]
        GPU[(VRAM)]
    end
    
    CLI --> AP
    API --> PYD
    PYD --> AP
    AP -->|mono 16kHz| ASR
    ASR <-->|persistent| GPU
    ASR --> PYD
    PYD --> API
```

## Core Components

### 1. Pydantic Schemas (`src/asr/schemas.py`) ~25 lines

```python
class TranscriptionResponse(BaseModel):
    text: str
    duration_ms: float

class ModelStatus(BaseModel):
    loaded: bool
    model_id: str
    device: str

class HealthResponse(BaseModel):
    status: Literal["ok", "error"]
    model: ModelStatus
```

Validates all API responses and provides clear contracts.

### 2. AudioProcessor (`src/asr/audio.py`) ~30 lines

```python
class AudioProcessor:
    SAMPLE_RATE = 16000
    ALLOWED_FORMATS = {"mp3", "wav", "flac", "ogg", "m4a", "webm"}
    
    @classmethod
    def validate(cls, filename: str) -> bool
    
    @classmethod
    def to_wav(cls, source: str | bytes) -> str
```

### 3. ASRService (`src/asr/model.py`) ~50 lines

Singleton keeping model in VRAM:

```python
class ASRService:
    _instance: "ASRService | None" = None
    MODEL_ID = "nvidia/parakeet-tdt-0.6b-v3"
    
    def load(self) -> None
    def unload(self) -> None
    def transcribe(self, audio_path: str) -> str
    
    @property
    def status(self) -> ModelStatus  # Returns Pydantic model
```

### 4. FastAPI App (`src/asr/api.py`) ~40 lines

Port **8002**, no auth, Pydantic response models:

| Endpoint | Method | Response Model |
|----------|--------|----------------|
| `/transcribe` | POST | `TranscriptionResponse` |
| `/model/load` | POST | `ModelStatus` |
| `/model/unload` | POST | `ModelStatus` |
| `/health` | GET | `HealthResponse` |

File upload validated for allowed audio formats.

### 5. CLI (`cli.py`) ~30 lines

```bash
python cli.py audio.mp3                      # Print to stdout
python cli.py audio.mp3 -o result.txt        # Save to file
```

## Docker Setup

- Base: `nvcr.io/nvidia/pytorch:24.01-py3`
- FFmpeg for audio conversion
- Port 8002 exposed
- `./models` volume for weights
- GPU passthrough

## Dependencies (pyproject.toml)

Existing + add:
- `pydub` - Audio conversion
- `fastapi` - API framework (includes Pydantic)
- `uvicorn` - ASGI server
- `python-multipart` - File uploads

## Quick Start (README)

```bash
git clone <repo> && cd last_chance
uv sync
python cli.py data/input/sample.wav

# Docker
docker compose up --build
curl -X POST -F "file=@audio.mp3" http://localhost:8002/transcribe
```

## Design Principles

1. **Pydantic everywhere** - Type-safe I/O, auto-documented API
2. **VRAM persistence** - Model stays loaded
3. **No disk I/O in API** - Temp files cleaned immediately
4. **~175 total lines** - Lean, readable, maintainable
