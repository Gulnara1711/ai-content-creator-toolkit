---
name: reels-edit
description: Inspect and edit user-supplied footage into short vertical videos, preserve identity and audio, and deliver checked MP4 files or authorized CapCut drafts.
---
# Reels editing

1. Review the supplied videos, goal and any reference. Inspect resolution, duration, rotation, and audio with `tools/creator.py inspect`. Use `scan` only for suggested scene boundaries, never as proof of semantic quality.
2. Plan opening hook (1–3 seconds), strongest shots, concise captions and meaningful cuts. Remove repeated or silent content only when the brief permits; preserve meaningful source audio and requested timing. Use the user's exact portrait and avoid face alteration.
3. When authorized and supported, CapCut can provide a rough cut, speech captions, and editable project. Otherwise produce a JSON clip plan using `examples/edit-plan.json` and render with `python3 tools/creator.py render <plan.json> <output.mp4>`. The offline renderer pads rather than crops, keeps source clip audio and outputs 1080×1920 H.264/AAC.
4. Verify the whole export: clip sequence, duration, audio, legibility, no unintended framing/cropping. Review visual frames and playback when available. Disclose any re-encoding, absent audio, or unsupported effects. Do not claim an edit exists before checking the actual file.
5. Deliver a private MP4 or approved CapCut draft. Never upload private clips to a public repo.
