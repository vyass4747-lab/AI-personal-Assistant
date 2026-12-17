
import asyncio

from alma.voice.text_to_speech import generate_speech
from alma.voice.audio_player import play_audio


async def test_text_to_speech():
    text = (
        "Hello! I am ALma, your personal AI assistant. "
        "I can now listen to your voice and speak back to you."
    )

    print("Generating speech...")

    audio_path = await generate_speech(text)

    print(f"Audio generated: {audio_path}")
    print("Playing ALma's voice...")

    play_audio(audio_path)

    print("\nPASS: Text-to-speech is working!")


if __name__ == "__main__":
    asyncio.run(test_text_to_speech())
