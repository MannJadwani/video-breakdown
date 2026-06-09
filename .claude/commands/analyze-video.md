---
description: Download a video URL, extract a frame-by-frame transcript via Gemini, then analyze it like a content strategist.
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

2. **Extract the transcript**, passing the URL (and any flags) straight through.
   This produces the frame-by-frame breakdown:
   ```
   .venv/bin/python .claude/skills/video-breakdown/scripts/analyze.py $ARGUMENTS
   ```

3. **Analyze the transcript like a content strategist.** This is the main
   deliverable — do NOT just echo the raw transcript back. Read the
   frame-by-frame output and write a thorough expert analysis: Summary,
   Structure & Pacing (with timestamps), Hook Analysis, Content & Messaging,
   Audience & Intent, Strengths, Weaknesses & Opportunities, and a prioritized
   list of Suggested Improvements. Be specific and opinionated, referencing
   timestamps. Offer to save it to `breakdown.md`.

Notes:
- If yt-dlp fails with a login/private error, suggest re-running with
  `--cookies-from-browser firefox` (or `chrome`).
- Long videos are slow and token-heavy; warn if the clip looks long.
