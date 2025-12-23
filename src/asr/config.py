"""Configuration."""

import os
from pathlib import Path

MODEL_ID = os.getenv("ASR_MODEL_ID", "nvidia/parakeet-tdt-0.6b-v3")
CACHE_DIR = Path(os.getenv("ASR_CACHE_DIR", "models"))
DEVICE = os.getenv("ASR_DEVICE", "cuda")
