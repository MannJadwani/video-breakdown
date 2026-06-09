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

## Setup (automatic, run once)

On the first run, bootstrap the environment with the bundled setup script. It is
idempotent — safe to run every time; it only fixes what's missing:

```bash
bash .claude/skills/video-breakdown/scripts/setup.sh
```

This creates the `.venv`, installs dependencies, scaffolds `.env`, and updates
`.gitignore`. It prints `READY` when done. If it exits with `ACTION NEEDED`,
two things can't be automated and the script will tell you which apply:

- **ffmpeg** — needs `sudo` to install. Ask the user to run
  `sudo apt install -y ffmpeg` (Debian/Ubuntu) or `brew install ffmpeg` (macOS).
  (If `python3 -m venv` failed, also `sudo apt install -y python3-venv`.)
- **GEMINI_API_KEY** — the script scaffolds an empty `.env`; the user must paste
  their key from https://aistudio.google.com/apikey into it. Never ask the user
  to paste the key into chat — they edit `.env` directly.

After resolving any `[NEED]` items, re-run the script. Once it prints `READY`,
proceed to **Running**.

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

## Analyze the breakdown (this is the main deliverable)

The script's job is **extraction**: it produces a frame-by-frame transcript.
After it finishes, YOU (Claude) must read that transcript and analyze it **like
a content strategist / short-form video expert**. This second step is the point
of the skill — do not just hand the raw transcript back to the user.

Write a thorough analysis covering:
- **Summary** — what the video is, format, language, core message.
- **Structure & Pacing** — the major beats with timestamps and their purpose
  (hook, brand stamp, demo, CTA…), and a judgment on pacing.
- **Hook Analysis** — how the first few seconds grab attention and how well.
- **Content & Messaging** — the substance: key points, products/tools shown,
  claims, the takeaway.
- **Audience & Intent** — who it's for and what action it drives.
- **Strengths** — what works.
- **Weaknesses & Opportunities** — specific, actionable gaps (retention,
  clarity, CTA, pacing).
- **Suggested Improvements** — a short prioritized list of concrete changes.

Reference timestamps from the transcript throughout. Be specific and opinionated,
like an expert reviewing a creator's work — not a neutral summary.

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
