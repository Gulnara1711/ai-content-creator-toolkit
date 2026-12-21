# Tool selection and optional setup

The core deliberately avoids downloading arbitrary third-party scripts or needing Instagram credentials.

| Project | Role | Setup |
| --- | --- | --- |
| [FFmpeg](https://github.com/FFmpeg/FFmpeg) | Inspect, cut, concatenate and encode video | Required; install from a trusted OS package manager |
| [Instagram Agent for ChatGPT/Codex](https://github.com/Domotech-Solutions/instagram-agent-chatgpt) | Optional 14-skill editorial plugin, drafts and supplied analytics (MIT) | Review its README and code; install only in a compatible Codex environment |
| [Original Instagram Agent Skill](https://github.com/Jakeschincariol/instagram-agent-skill) | Source methodology for hooks, audit, captions, profile review | Claude-oriented; not required for this toolkit |
| [PySceneDetect](https://github.com/Breakthrough/PySceneDetect) | Advanced scene detection | Optional Python package with OpenCV |
| [faster-whisper](https://github.com/SYSTRAN/faster-whisper) | Local speech transcription where model weights are available | Optional; requires model download and suitable resources |
| [MoviePy](https://github.com/Zulko/moviepy) | Python video compositing | Optional |
| [Remotion](https://github.com/remotion-dev/remotion) | React-based motion graphics | Optional; review its license and installation requirements before use |

Trusted OS examples: `brew install ffmpeg` on macOS, or `sudo apt install ffmpeg` on Debian/Ubuntu.

For optional Python extras, install in a separate virtual environment after reviewing applicable dependency versions and licenses:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install "scenedetect[opencv]" faster-whisper moviepy
```

This does not make the optional packages part of the CLI; use their own documented APIs. For speech recognition, use the official model distribution and validate transcript accuracy in the original language. Recheck upstream docs before any plugin installation. An optional package can coexist with the FFmpeg-only core; absence is not an error. For motion graphics, use Remotion separately or CapCut's authorized editor. No unofficial Instagram login, session-cookie libraries or automated engagement tools are recommended.
