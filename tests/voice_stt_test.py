
from alma.voice.audio_recorder import record_audio
from alma.voice.speech_to_text import transcribe_audio


def test_voice_to_text():
    audio_path = record_audio(
        duration=7,
        output_path="temp/voice_test.wav",
    )

    print("\nTranscribing audio...")

    text = transcribe_audio(audio_path)

    print("\nRecognized text:")
    print(text)

    assert text, "No speech was recognized."

    print("\nPASS: Voice-to-text is working!")


if __name__ == "__main__":
    test_voice_to_text()
