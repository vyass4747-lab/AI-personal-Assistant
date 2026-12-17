
import time
from pathlib import Path

import pygame


def play_audio(audio_path: str | Path) -> None:
    """
    Play an audio file through the default speaker.
    """

    path = Path(audio_path)

    if not path.exists():
        raise FileNotFoundError(f"Audio file not found: {path}")

    if pygame.mixer.get_init() is None:
        pygame.mixer.init()

    try:
        pygame.mixer.music.load(str(path))
        pygame.mixer.music.play()

        while pygame.mixer.music.get_busy():
            time.sleep(0.1)

    finally:
        pygame.mixer.music.stop()
        pygame.mixer.music.unload()
