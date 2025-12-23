"""Audio conversion utilities."""

import tempfile
from contextlib import contextmanager
from pathlib import Path
from pydub import AudioSegment

FORMATS = {"mp3", "wav", "flac", "ogg", "m4a", "webm", "aac"}


class AudioProcessor:
    @classmethod
    def validate(cls, filename: str) -> bool:
        return Path(filename).suffix.lower().lstrip(".") in FORMATS

    @classmethod
    @contextmanager
    def to_wav(cls, source: bytes):
        tmp = tempfile.NamedTemporaryFile(suffix=".wav", delete=False)
        tmp.close()
        try:
            src = tempfile.NamedTemporaryFile(delete=False)
            src.write(source)
            src.close()
            audio = AudioSegment.from_file(src.name).set_channels(1).set_frame_rate(16000)
            Path(src.name).unlink(missing_ok=True)
            audio.export(tmp.name, format="wav")
            yield tmp.name
        finally:
            Path(tmp.name).unlink(missing_ok=True)
