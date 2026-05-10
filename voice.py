import numpy as np
import sounddevice as sd
from faster_whisper import WhisperModel

# Load whisper-turbo for fastest latency
# You can also try "base.en" or "small.en" if turbo isn’t available
model = WhisperModel("turbo", device="auto", compute_type="int8")


def record_audio(duration: int = 10, samplerate: int = 16000) -> np.ndarray:
    """Record audio from microphone."""
    print(f"🎙️ Recording {duration} seconds... speak now.")
    audio = sd.rec(int(duration * samplerate), samplerate=samplerate, channels=1, dtype="float32")
    sd.wait()
    print("✅ Recording complete.")
    return np.squeeze(audio)


def transcribe_audio(audio: np.ndarray, samplerate: int = 16000) -> str:
    """Transcribe audio using faster-whisper."""
    segments, _ = model.transcribe(audio, language="en")
    text = " ".join(segment.text for segment in segments).strip()
    return text


def voice_input(duration: int = 5) -> str:
    """Record + transcribe audio and return text."""
    audio = record_audio(duration=duration)
    text = transcribe_audio(audio)
    print(f"📝 Transcribed: {text}")
    return text

