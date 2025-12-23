FROM nvcr.io/nvidia/pytorch:25.10-py3

WORKDIR /app

# System deps for NeMo ASR + audio conversion
RUN apt-get update && apt-get install -y --no-install-recommends \
    ffmpeg libsndfile1 \
  && rm -rf /var/lib/apt/lists/*

# Install uv (consider pinning: uv==X.Y.Z)
RUN pip install --no-cache-dir uv

# Copy dependency manifests first (for build cache + reproducibility)
COPY pyproject.toml uv.lock ./
COPY .python-version ./

# Create a virtualenv managed by uv and install deps from lock (non-editable)
ENV UV_PROJECT_ENVIRONMENT=/app/.venv
ENV PATH="/app/.venv/bin:${PATH}"

# Ensure the pinned Python exists (uv will download it if needed)
RUN uv python install 3.12

# Now sync deps using the pinned interpreter
RUN uv sync --locked --no-dev --no-install-project

# Copy application source after deps
COPY README.md ./
COPY src/ src/
COPY cli.py .

RUN uv sync --locked --no-dev --no-editable

# Cache/model dirs (mounted in compose in prod)
RUN mkdir -p /app/models

ENV HF_HOME=/app/models
ENV TORCH_HOME=/app/models
ENV NEMO_CACHE_DIR=/app/models
ENV NEMO_LOG_LEVEL=ERROR
# PyTorch 2.6+ requires this for NeMo model loading
ENV TORCH_FORCE_WEIGHTS_ONLY_LOAD=0

ENV ASR_CACHE_DIR=/app/models
ENV ASR_DEVICE=cuda

EXPOSE 8002

# If you don’t install your project as a package, point uvicorn at src/
CMD ["uvicorn", "asr.api:app", "--app-dir", "src", "--host", "0.0.0.0", "--port", "8002", "--workers", "1"]