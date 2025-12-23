"""API schemas."""

from pydantic import BaseModel


class ModelStatus(BaseModel):
    loaded: bool
    model_id: str
    device: str
    cuda_available: bool
    load_time_ms: float | None = None
    vram_allocated_mb: float | None = None
    vram_reserved_mb: float | None = None


class TranscriptionResponse(BaseModel):
    text: str
    inference_time_ms: float


class HealthResponse(BaseModel):
    status: str
    model: ModelStatus
