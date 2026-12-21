# AI Content Creator Toolkit

An open-source toolkit for content planning, Instagram Reels analytics, and local video editing.

## Quick start

Requirements: Python 3.10+ and FFmpeg/ffprobe with libx264 and AAC; no Python packages or account credentials are needed for the offline core.

```sh
python3 tools/creator.py doctor
python3 tools/creator.py audit examples/reels.csv
python3 tools/creator.py inspect media/clip1.mp4
python3 tools/creator.py scan media/clip1.mp4
python3 tools/creator.py render examples/edit-plan.json outputs/reel.mp4
python3 -m unittest discover -s tests
```

The example CSV contains synthetic data. Replace it with normalized, authorized exports. Set actual paths and in/out timestamps in the edit-plan JSON before rendering. Rendering preserves source framing with padding (rather than cropping) and source audio if present; clips with no audio are silent. Output is H.264/AAC MP4 at 1080×1920, 30 fps. It does not apply face-altering effects. It does re-encode, and cannot restore detail absent in source media.

## AI workflows

- [Instagram strategy and analytics](.agents/skills/instagram-workflow/SKILL.md) — connected analytics or CSV, hooks, scripts, captions, recommendations.
- [Reels editing](.agents/skills/reels-edit/SKILL.md) — source review, edit decisions, CapCut or offline assembly and quality checks.
- Existing Claude skills are preserved under `.claude/skills/`.
- [Authentication and request flow](docs/AUTHENTICATION.md)
- [Recommended GitHub projects and optional installation](docs/TOOLS.md)

Live social analytics and cloud video editing require a separately authorized integration (e.g. Metricool and CapCut in ChatGPT). The command-line tool only processes local files. It does not scrape, log in to, post to, or send messages on Instagram.

## Community
Contributions and feedback are welcome. MIT License.
