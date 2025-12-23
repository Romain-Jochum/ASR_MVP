"""Thread-safe ASR service with timing."""

import logging, os, tempfile, threading, time, warnings
from pathlib import Path

import torch, numpy as np, nemo.collections.asr as nemo_asr, soundfile as sf

from .config import MODEL_ID, CACHE_DIR, DEVICE
from .schemas import ModelStatus

# Suppress NeMo/Lhotse warnings
for logger in ["nemo.collections.asr.data.audio_to_text_lhotse", "lhotse"]:
    logging.getLogger(logger).setLevel(logging.ERROR)
warnings.filterwarnings("ignore", category=SyntaxWarning)
warnings.filterwarnings("ignore", category=FutureWarning)


class ASRService:
    def __init__(self):
        self._lock, self._model, self._load_time_ms = threading.RLock(), None, None
        os.environ["HF_HOME"] = str(CACHE_DIR)

    def load(self) -> ModelStatus:
        with self._lock:
            if not self._model:
                t0 = time.perf_counter()
                self._model = nemo_asr.models.ASRModel.from_pretrained(MODEL_ID)
                if DEVICE == "cuda" and torch.cuda.is_available():
                    self._model = self._model.cuda()
                self._warmup()
                self._load_time_ms = (time.perf_counter() - t0) * 1000
            return self.status

    def _warmup(self):
        tmp = Path(tempfile.mktemp(suffix=".wav"))
        sf.write(str(tmp), np.zeros(1600, dtype=np.float32), 16000)
        try: self._model.transcribe([str(tmp)])
        except: pass
        tmp.unlink(missing_ok=True)
        # Don't gc.collect() or empty_cache() - keep GPU memory allocated

    def transcribe(self, path: str, chunk_sec: int = 120) -> tuple[str, float]:
        """Returns (text, inference_time_ms)."""
        with self._lock:
            if not self._model: self.load()
            t0 = time.perf_counter()
            info = sf.info(path)
            if info.duration <= chunk_sec:
                text = self._transcribe(path)
            else:
                data, sr = sf.read(path)
                chunks = [data[i:i + chunk_sec * sr] for i in range(0, len(data), chunk_sec * sr)]
                results = []
                for chunk in chunks:
                    tmp = Path(tempfile.mktemp(suffix=".wav"))
                    sf.write(str(tmp), chunk, sr)
                    results.append(self._transcribe(str(tmp)))
                    tmp.unlink(missing_ok=True)
                text = " ".join(results)
            return text, (time.perf_counter() - t0) * 1000

    def _transcribe(self, path: str) -> str:
        if torch.cuda.is_available():
            torch.cuda.synchronize()  # Ensure GPU ready before inference
        result = self._model.transcribe([path])
        text = result[0].text if result and hasattr(result[0], 'text') else str(result[0]) if result else ""
        if torch.cuda.is_available():
            torch.cuda.synchronize()  # Ensure inference complete
        return text

    @property
    def status(self) -> ModelStatus:
        cuda = torch.cuda.is_available()
        return ModelStatus(
            loaded=self._model is not None,
            model_id=MODEL_ID,
            device=DEVICE if self._model else "none",
            cuda_available=cuda,
            load_time_ms=self._load_time_ms,
            vram_allocated_mb=torch.cuda.memory_allocated() / 1024**2 if cuda else None,
            vram_reserved_mb=torch.cuda.memory_reserved() / 1024**2 if cuda else None,
        )


service = ASRService()
