import os

import whisper
from dotenv import load_dotenv

load_dotenv()

WHISPER_MODEL = os.getenv("WHISPER_MODEL", "small")

def load_model():
    """Load the Whisper model once and reuse it."""
    global _model

    if _model is None:
        print(f"Loading Whisper model '{WHISPER_MODEL}'...")
        _model = whisper.load_model(WHISPER_MODEL)
        print("Whisper model loaded successfully")

    return _model

def transcribe_chunk(chunk_path: str, translate: bool = False) -> str:
    """Transcribe one audio file. translate=True outputs English text."""
    model = load_model()
    task = "translate" if translate else "transcribe"
    result = model.transcribe(chunk_path, task=task)

    return result["text"]

def transcribe_all(chunks: list, translate: bool = False) -> str:
    """Transcribe a list of chunk files and join them into one transcript."""
    full_transcript = ""
    for i, chunk in enumerate(chunks):
        print(f"Transcribing chunk {i + 1}")
        text = transcribe_chunk(chunk, translate=translate)

        full_transcript += text + " "
    print("Transcription completed")

    return full_transcript