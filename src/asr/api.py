"""FastAPI ASR endpoints."""

from contextlib import asynccontextmanager
from fastapi import FastAPI, UploadFile, HTTPException

from .audio import AudioProcessor
from .model import service
from .schemas import TranscriptionResponse, HealthResponse


@asynccontextmanager
async def lifespan(app: FastAPI):
    service.load()
    yield

app = FastAPI(title="ASR Service", lifespan=lifespan)


@app.post("/transcribe", response_model=TranscriptionResponse)
def transcribe(file: UploadFile):
    if not AudioProcessor.validate(file.filename or ""):
        raise HTTPException(400, "Unsupported format")
    with AudioProcessor.to_wav(file.file.read()) as wav:
        text, time_ms = service.transcribe(wav)
    return TranscriptionResponse(text=text, inference_time_ms=round(time_ms, 2))


@app.get("/health", response_model=HealthResponse)
def health():
    return HealthResponse(status="ok", model=service.status)
