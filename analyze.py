"""
Automated video analysis pipeline.

Flow:
  1. Take a YouTube URL from the user.
  2. Download it as an MP4 with yt-dlp.
  3. Upload the file to the Gemini API.
  4. Poll until the file finishes PROCESSING.
  5. Stream a frame-by-frame structured breakdown from gemini-2.5-flash.
"""

import os
import sys
import time

import yt_dlp
from dotenv import load_dotenv
from google import genai

# --- Configuration ---------------------------------------------------------

MODEL = "gemini-2.5-flash"
OUTPUT_FILE = "video.mp4"

PROMPT = """\
You are a video analysis engine. Watch the entire video and produce a
frame-by-frame breakdown. Move through the video in short, meaningful
intervals (roughly every 1-2 seconds, or at every notable change).

For EACH interval, output a block in EXACTLY this format:

[Timestamp] MM:SS
[Action Description] What is happening / movement / events in this moment.
[Scene Description] Setting, subjects, lighting, colors, composition, mood.
[Image Generation Prompt] A detailed, self-contained prompt that could be
fed to an image model to recreate this exact frame.

Separate each block with a blank line. Do not add any commentary before
or after the blocks.
"""


# --- Step 1 & 2: download the video ----------------------------------------

def download_video(url: str) -> str:
    """Download a YouTube URL to OUTPUT_FILE as an MP4. Returns the path."""
    print(f"\n[1/4] Downloading video from: {url}")

    ydl_opts = {
        # Prefer mp4 video + m4a audio, fall back to best available.
        "format": "bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best",
        "outtmpl": OUTPUT_FILE,
        "merge_output_format": "mp4",
        "overwrites": True,
        "quiet": False,
        "noprogress": False,
    }

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        ydl.download([url])

    if not os.path.exists(OUTPUT_FILE):
        raise FileNotFoundError("Download finished but no MP4 was produced.")

    size_mb = os.path.getsize(OUTPUT_FILE) / (1024 * 1024)
    print(f"      Saved {OUTPUT_FILE} ({size_mb:.1f} MB)")
    return OUTPUT_FILE


# --- Step 3 & 4: upload + wait for processing ------------------------------

def upload_and_wait(client: genai.Client, path: str):
    """Upload the file and poll until it is ACTIVE. Returns the File object."""
    print(f"\n[2/4] Uploading {path} to the Gemini API...")
    video_file = client.files.upload(file=path)
    print(f"      Uploaded as: {video_file.name}")

    print("\n[3/4] Waiting for Gemini to finish processing the video...")
    while video_file.state.name == "PROCESSING":
        print("      still processing...", flush=True)
        time.sleep(5)
        video_file = client.files.get(name=video_file.name)

    if video_file.state.name == "FAILED":
        raise RuntimeError(f"Video processing failed: {video_file.state.name}")

    print("      Processing complete. Video is ACTIVE.")
    return video_file


# --- Step 5: stream the structured analysis --------------------------------

def analyze(client: genai.Client, video_file) -> None:
    """Stream the frame-by-frame breakdown to the console."""
    print(f"\n[4/4] Analyzing with {MODEL}...\n")
    print("=" * 70)

    stream = client.models.generate_content_stream(
        model=MODEL,
        contents=[video_file, PROMPT],
    )
    for chunk in stream:
        if chunk.text:
            print(chunk.text, end="", flush=True)

    print("\n" + "=" * 70)
    print("Done.")


# --- Entry point ------------------------------------------------------------

def main() -> None:
    load_dotenv()
    if not os.getenv("GEMINI_API_KEY"):
        sys.exit("Error: GEMINI_API_KEY not found. Check your .env file.")

    url = input("Enter a YouTube URL: ").strip()
    if not url:
        sys.exit("Error: no URL provided.")

    # The client picks up GEMINI_API_KEY from the environment automatically.
    client = genai.Client()

    path = download_video(url)
    video_file = upload_and_wait(client, path)
    analyze(client, video_file)


if __name__ == "__main__":
    main()
