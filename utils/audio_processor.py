import os

import yt_dlp
from pydub import AudioSegment
from yt_dlp.utils import DownloadError

DOWNLOAD_DIR = "downloads"
os.makedirs(DOWNLOAD_DIR, exist_ok=True)


def download_youtube_audio(url: str) -> str:
    # %(id)s keeps filenames safe (no spaces/unicode from the video title)
    output_path = os.path.join(DOWNLOAD_DIR, "%(id)s.%(ext)s")

    ydl_opts = {
        "format": "bestaudio/best",
        "outtmpl": output_path,
        "noplaylist": True,
        "quiet": True,
        "no_warnings": True,
        "postprocessors": [
            {"key": "FFmpegExtractAudio", "preferredcodec": "wav"}
        ],
        # Whisper works at 16 kHz mono, so convert here
        "postprocessor_args": {"ffmpeg": ["-ar", "16000", "-ac", "1"]},
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
    except DownloadError as e:
        raise RuntimeError(f"Could not download audio: {e}") from e

    # If a pure playlist URL was given, use its first video
    if "entries" in info:
        info = info["entries"][0]

    # The final filename can differ after post-processing, so read the real path
    downloads = info.get("requested_downloads") or []
    if downloads and downloads[0].get("filepath"):
        return downloads[0]["filepath"]

    return os.path.join(DOWNLOAD_DIR, f"{info['id']}.wav")


def convert_to_wav(input_path: str) -> str:
    """Convert any audio/video file to 16 kHz mono WAV using pydub."""
    base_name = os.path.splitext(os.path.basename(input_path))[0]
    # "_16k" suffix avoids overwriting the input if it is already a .wav
    output_path = os.path.join(DOWNLOAD_DIR, f"{base_name}_16k.wav")

    audio = AudioSegment.from_file(input_path)
    audio = audio.set_channels(1).set_frame_rate(16000)
    audio.export(output_path, format="wav")
    return output_path



data = download_youtube_audio("https://www.youtube.com/watch?v=b7QwhuXFbKg&list=RDb7QwhuXFbKg&start_radio=1")

print(convert_to_wav(data))