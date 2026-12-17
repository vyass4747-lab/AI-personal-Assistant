import edge_tts
from pathlib import Path


DEFAULT_VOICE = "en-IN-NeerjaNeural"


async def generate_speech(
    text: str,
    output_path: str = "temp/alma_response.mp3",
    voice: str = DEFAULT_VOICE,
) -> Path:
    """
    Convert text into speech and save it as an MP3 file.
    """

    if not text or not text.strip():
        raise ValueError("Text cannot be empty.")

    output_file = Path(output_path)
    output_file.parent.mkdir(parents=True, exist_ok=True)

    communicator = edge_tts.Communicate(
        text=text.strip(),
        voice=voice,
    )

    await communicator.save(str(output_file))

    return output_file
