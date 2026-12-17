
from functools import lru_cache
from pathlib import Path

from faster_whisper import WhisperModel


@lru_cache(maxsize=1)
def get_whisper_model() -> WhisperModel:
    """
    Load the Whisper model once and reuse it.
    """

    print("Loading Faster-Whisper model...")

    return WhisperModel(
        "small",
        device="cpu",
        compute_type="int8",
    )


def transcribe_audio(audio_path: str | Path) -> str:
    """
    Convert recorded audio into text.
    Supports multilingual speech.
    
    """

    path = Path(audio_path)

    if not path.exists():
        raise FileNotFoundError(f"Audio file not found: {path}")

    model = get_whisper_model()

    segments, info = model.transcribe(
        str(path),
        beam_size=5,
        vad_filter=True,
    )

    print(f"Detected language: {info.language}")

    transcription = " ".join(
        segment.text.strip()
        for segment in segments
    ).strip()

    return transcription
