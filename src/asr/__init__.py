"""ASR Service - Speech-to-text using NVIDIA Parakeet."""

from .model import service
from .audio import AudioProcessor

__all__ = ["service", "AudioProcessor"]

