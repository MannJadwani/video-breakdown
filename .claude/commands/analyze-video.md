---
description: Download a video URL and generate a frame-by-frame breakdown (timestamp, action, scene, image-generation prompt) via Gemini.
argument-hint: <video-url> [--cookies-from-browser firefox]
allowed-tools: Bash(bash .claude/skills/video-breakdown/scripts/setup.sh), Bash(.venv/bin/python:*)
---

Run the video-breakdown pipeline on this URL: $ARGUMENTS

Steps:

1. **Ensure the environment is ready** by running the idempotent setup script:
   ```
   bash .claude/skills/video-breakdown/scripts/setup.sh
   ```
   If it prints `ACTION NEEDED` (missing ffmpeg or an empty GEMINI_API_KEY),
   relay the `[NEED]` items to the user and stop — those require sudo or their
   API key. Never ask the user to paste the key into chat; they edit `.env`.

2. **Run the analysis**, passing the URL (and any flags) straight through:
   ```
   .venv/bin/python .claude/skills/video-breakdown/scripts/analyze.py $ARGUMENTS
   ```

3. **Show the breakdown** to the user. If they want it saved, write it to
   `breakdown.md` in the working directory.

Notes:
- If yt-dlp fails with a login/private error, suggest re-running with
  `--cookies-from-browser firefox` (or `chrome`).
- Long videos are slow and token-heavy; warn if the clip looks long.
