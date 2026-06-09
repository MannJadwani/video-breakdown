# Video Breakdown — a Claude Code Skill

Turn any video URL (YouTube, Instagram Reels/posts, or any
[yt-dlp](https://github.com/yt-dlp/yt-dlp)-supported site) into a
**frame-by-frame structured breakdown** using the Gemini API.

For each interval the skill emits:

```
[Timestamp] MM:SS
[Action Description] What is happening in this moment.
[Scene Description] Setting, subjects, lighting, colors, composition, mood.
[Image Generation Prompt] A prompt to recreate this exact frame.
```

Under the hood: `yt-dlp` downloads the video → it's uploaded to the Gemini
Files API → the script polls until processing completes → `gemini-2.5-flash`
streams the breakdown to your console.

## Install (Claude Code skill)

Copy the skill folder into your Claude skills directory:

```bash
git clone https://github.com/<your-username>/<this-repo>.git
# Global (available in every project):
cp -r <this-repo>/.claude/skills/video-breakdown ~/.claude/skills/
# — or — project-local (committed with one project):
cp -r <this-repo>/.claude/skills/video-breakdown your-project/.claude/skills/
```

Then in Claude Code, just ask:

> break down this video: https://www.youtube.com/watch?v=...

Claude loads the `video-breakdown` skill, sets up the environment (venv +
dependencies), checks your API key, and runs the analysis.

## Prerequisites

The skill checks and sets these up on first run, but you'll need:

1. **ffmpeg** (system package — lets yt-dlp merge video + audio):
   - Debian/Ubuntu: `sudo apt install -y ffmpeg`
   - macOS: `brew install ffmpeg`
2. **Python 3.10+** with `venv` support
   (Debian/Ubuntu may need `sudo apt install -y python3-venv`).
3. **A Gemini API key.** Get one at https://aistudio.google.com/apikey and put
   it in a `.env` file in your working directory:
   ```
   GEMINI_API_KEY=your_key_here
   ```
   Never commit `.env` — it's gitignored here.

## Manual usage (without Claude)

```bash
python3 -m venv .venv
.venv/bin/pip install -r .claude/skills/video-breakdown/requirements.txt
.venv/bin/python .claude/skills/video-breakdown/scripts/analyze.py "<VIDEO_URL>"
```

Options:

| Flag | Purpose |
|------|---------|
| `--model gemini-2.5-flash` | Choose the Gemini model (default shown). |
| `--output clip.mp4` | Set the downloaded filename. |
| `--cookies-from-browser firefox` | For private / login-walled Instagram posts. Reads cookies from the named browser. |

## Notes

- **Start short.** Frame-by-frame analysis of long videos is slow and
  token-heavy — try a 15–60s clip first.
- **Instagram:** public Reels/posts work directly; Instagram rate-limits hard,
  so space out requests or use `--cookies-from-browser` for private content.
