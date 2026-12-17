
from pathlib import Path

import sounddevice as sd
import soundfile as sf


SAMPLE_RATE = 16000
CHANNELS = 1


def record_audio(
    duration: int = 5,
    output_path: str = "temp_audio.wav",
) -> Path:
    """
    Record audio from the default microphone and save it as a WAV file.
    """

    if duration <= 0:
        raise ValueError("Recording duration must be greater than zero.")

    output_file = Path(output_path)
    output_file.parent.mkdir(parents=True, exist_ok=True)

    print(f"Recording for {duration} seconds... Speak now!")

    audio = sd.rec(
        int(duration * SAMPLE_RATE),
        samplerate=SAMPLE_RATE,
        channels=CHANNELS,
        dtype="float32",
    )

    sd.wait()

    sf.write(
        str(output_file),
        audio,
        SAMPLE_RATE,
        subtype="PCM_16",
    )

    print(f"Recording saved: {output_file}")

    return output_file
