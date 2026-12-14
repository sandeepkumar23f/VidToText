import os

import yt_dlp
from yt_dlp.utils import DownloadError

DOWNLOAD_DIR = "downloads"
os.makedirs(DOWNLOAD_DIR, exist_ok=True)


def download_audio(url: str) -> str:
    # %(id)s keeps filenames safe (no spaces/unicode from the video title)
    output_path = os.path.join(DOWNLOAD_DIR, "%(id)s.%(ext)s")

    ydl_opts = {
        "format": "bestaudio/best",
        "outtmpl": output_path,
        "noplaylist": True,     
        "quiet": True,
        "no_warnings": True,
        "postprocessors": [
            {
                "key": "FFmpegExtractAudio",
                "preferredcodec": "wav",
            }
        ],
        # Whisper works at 16 kHz mono, so convert here and skip pydub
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

print(download_audio("https://www.youtube.com/watch?v=yr9ZWiLdegQ"))