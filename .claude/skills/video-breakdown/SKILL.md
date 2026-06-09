---
name: video-breakdown
description: Download a video from a URL (YouTube, Instagram Reels/posts, or any yt-dlp-supported site) and generate a frame-by-frame structured breakdown using the Gemini API. Each frame yields a timestamp, action description, scene description, and an image-generation prompt to recreate the frame. Use when the user provides a video URL and wants a shot-by-shot analysis, a storyboard, or prompts to recreate the video's frames.
---

# Video Breakdown

Turns any video URL into a frame-by-frame breakdown. For each interval it emits:

```
[Timestamp] MM:SS
[Action Description] ...
[Scene Description] ...
[Image Generation Prompt] ...
```

The bundled script (`scripts/analyze.py`) handles: download via yt-dlp → upload
to the Gemini API → poll until processing completes → stream the breakdown.

## Prerequisites (set up once)

Before the first run, make sure the environment is ready. Check each item and
only fix what's missing — don't redo steps that already pass.

1. **ffmpeg** (system package, needed by yt-dlp to merge video+audio):
   ```bash
   command -v ffmpeg || echo "MISSING — install with: sudo apt install -y ffmpeg  (Debian/Ubuntu) | brew install ffmpeg (macOS)"
   ```
   ffmpeg requires sudo to install — ask the user to run the install command themselves.

2. **Python virtual environment + dependencies.** Create a `.venv` in the working
   directory if one doesn't exist, then install from this skill's requirements:
   ```bash
   [ -d .venv ] || python3 -m venv .venv
   .venv/bin/pip install -q -r .claude/skills/video-breakdown/requirements.txt
   ```
   (On Debian/Ubuntu, `python3 -m venv` needs the `python3-venv` system package;
   if it fails, ask the user to `sudo apt install -y python3-venv`.)

3. **GEMINI_API_KEY.** The script reads it from a `.env` file in the working
   directory (or the environment). Check it exists:
   ```bash
   grep -q GEMINI_API_KEY .env 2>/dev/null && echo "key present" || echo "MISSING — create .env with: GEMINI_API_KEY=your_key"
   ```
   Get a key from https://aistudio.google.com/apikey. Never paste the key into
   chat — write it directly into `.env`. Ensure `.env` is gitignored.

## Running

Pass the URL as an argument so it runs non-interactively:

```bash
.venv/bin/python .claude/skills/video-breakdown/scripts/analyze.py "<VIDEO_URL>"
```

Options:
- `--model gemini-2.5-flash` — change the model (default: gemini-2.5-flash).
- `--output clip.mp4` — change the downloaded filename (default: video.mp4).
- `--cookies-from-browser firefox` — for **private / login-walled Instagram**
  posts or age-gated content. Reads cookies from the named browser
  (`firefox`, `chrome`, etc.). Only add this if a plain run fails with a login error.

## Guidance

- **Start short.** A frame-by-frame breakdown of a long video is slow and
  token-heavy. Suggest a 15–60s clip for the first run.
- **Instagram:** public Reels/posts work directly. Instagram rate-limits
  aggressively — if downloads start failing, space requests out or use cookies.
- **Errors:**
  - `FAILED` processing state → the upload was rejected; re-download and retry.
  - yt-dlp "Unsupported URL" or "login required" → check the URL is public, or
    add `--cookies-from-browser`.
  - Hanging on "still processing" → normal for larger videos; Gemini processing
    scales with length. Let it poll.
