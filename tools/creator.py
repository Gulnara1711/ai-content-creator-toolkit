#!/usr/bin/env python3
"""Offline Instagram analytics and loss-conscious FFmpeg video assembly."""
import argparse
import csv
import importlib.util
import json
import math
import os
from pathlib import Path
import shutil
import statistics
import subprocess
import tempfile


def number(value, field):
    if value is None or str(value).strip() in {"", "NA", "N/A", "null", "-"}:
        return None
    n = float(value)
    if not math.isfinite(n) or n < 0:
        raise ValueError(f"{field}: expected a non-negative finite value")
    return n


def ratio(a, b, scale=100):
    return round(a / b * scale, 2) if a is not None and b else None


def audit(path):
    with open(path, newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)
        if not {"id", "views", "reach"}.issubset(reader.fieldnames or []):
            raise ValueError("CSV requires id, views, reach columns; see examples/reels.csv")
        rows = list(reader)
    parsed = []
    ids = set()
    for row in rows:
        ident = (row["id"] or "").strip()
        if not ident or ident in ids:
            raise ValueError("Each reel must have a unique, nonempty id")
        ids.add(ident)
        item = {"id": ident}
        for field in ("views", "reach", "likes", "comments", "saves", "shares", "followers",
                      "retention_pct", "avg_watch_seconds", "duration_seconds"):
            item[field] = number(row.get(field), field)
        components = [item[k] for k in ("likes", "comments", "saves", "shares")]
        interaction_count = sum(components) if all(v is not None for v in components) else None
        item["engagement_by_reach_pct"] = ratio(interaction_count, item["reach"])
        for field in ("shares", "saves", "followers"):
            item[f"{field}_by_reach_pct"] = ratio(item[field], item["reach"])
        item["watch_time_over_duration_pct"] = ratio(item["avg_watch_seconds"], item["duration_seconds"])
        parsed.append(item)
    views = [r["views"] for r in parsed if r["views"] is not None]
    median = statistics.median(views) if views else None
    for r in parsed:
        r["views_vs_sample_median"] = ratio(r["views"], median, 1)
    parsed.sort(key=lambda r: (r["views"] is not None, r["views"] or 0), reverse=True)
    return {"reels": parsed, "sample_size": len(rows), "median_views": median,
            "notes": ["Missing values remain null. Ratios with zero reach are null.",
                      "Compare consistent time windows and organic/paid definitions.",
                      "Sample median is not the lifetime account median. Reach per reel is not unique account reach."]}


def ffprobe(path):
    if not path.is_file():
        raise ValueError(f"Local media not found: {path.name}")
    result = subprocess.run(["ffprobe", "-v", "error", "-show_format", "-show_streams",
                             "-of", "json", str(path.resolve())],
                            check=True, capture_output=True, text=True)
    return json.loads(result.stdout)


def normal_media(path):
    data = ffprobe(path)
    video = next((s for s in data["streams"] if s["codec_type"] == "video"
                  and not s.get("disposition", {}).get("attached_pic")), None)
    if video is None:
        raise ValueError(f"No video stream: {path.name}")
    return data, video, next((s for s in data["streams"] if s["codec_type"] == "audio"), None)


def inspect(path):
    data, video, audio = normal_media(path)
    return {"file": path.name, "duration_seconds": data["format"].get("duration"),
            "width": video["width"], "height": video["height"],
            "rotation": video.get("side_data_list", []),
            "audio": bool(audio), "video_codec": video.get("codec_name"),
            "audio_codec": audio.get("codec_name") if audio else None}


def scan(path):
    normal_media(path)
    p = subprocess.run(["ffmpeg", "-hide_banner", "-nostdin", "-i", str(path.resolve()),
                        "-vf", "select='gt(scene,0.35)',showinfo", "-an", "-f", "null", "-"],
                       capture_output=True, text=True, check=True)
    import re
    scene_times = [float(t) for t in re.findall(r"pts_time:([0-9.]+)", p.stderr)]
    return {"scene_candidates_seconds": scene_times,
            "note": "Candidate cuts only. Review for meaning and continuity before rendering."}


def run_ffmpeg(args):
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-nostdin", "-y", *args],
                   check=True)


def render(plan, output):
    spec = json.loads(plan.read_text(encoding="utf-8"))
    clips = spec.get("clips", [])
    if not isinstance(clips, list) or not clips:
        raise ValueError("Plan must include a nonempty clips array")
    if output.exists():
        raise ValueError("Output already exists; choose a different filename")
    if output.suffix.lower() != ".mp4":
        raise ValueError("Output filename must end in .mp4")
    output = output.resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="creator-", dir=output.parent) as tmp:
        folder = Path(tmp)
        segments = []
        vf = ("scale=1080:1920:force_original_aspect_ratio=decrease:force_divisible_by=2,"
              "pad=1080:1920:(ow-iw)/2:(oh-ih)/2,setsar=1,fps=30,format=yuv420p")
        for i, clip in enumerate(clips):
            source = (plan.parent / clip["file"]).resolve()
            data, video, audio = normal_media(source)
            start = number(clip.get("start", 0), "start")
            end = number(clip.get("end"), "end")
            duration = number(video.get("duration") or data["format"].get("duration"), "duration")
            if start is None or end is None or duration is None or not start < end <= duration + 0.02:
                raise ValueError(f"Invalid clip range for {source.name}: {start}, {end}, duration {duration}")
            segment = folder / f"{i:04d}.mp4"
            cmd = ["-ss", str(start), "-i", str(source)]
            if audio is None:
                cmd += ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo"]
            cmd += ["-map", f"0:{video['index']}", "-map", f"0:{audio['index']}" if audio else "1:a:0",
                    "-t", str(end-start), "-vf", vf, "-af", "apad", "-c:v", "libx264",
                    "-preset", "fast", "-crf", "18", "-threads", "2", "-filter_threads", "1",
                    "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                    "-ac", "2", "-movflags", "+faststart", str(segment)]
            run_ffmpeg(cmd)
            segments.append(segment)
        playlist = folder / "concat.txt"
        playlist.write_text("".join(f"file '{s.name}'\n" for s in segments), encoding="utf-8")
        result = folder / "output.mp4"
        run_ffmpeg(["-f", "concat", "-safe", "1", "-i", str(playlist), "-c", "copy",
                    "-movflags", "+faststart", str(result)])
        details = inspect(result)
        if details["width"] != 1080 or details["height"] != 1920:
            raise ValueError("Unexpected output dimensions")
        # Hard-link is atomic and refuses to replace a newly created destination.
        os.link(result, output)
    return inspect(output)


def doctor():
    return {"ffmpeg": shutil.which("ffmpeg"), "ffprobe": shutil.which("ffprobe"),
            "optional_python_packages": {n: importlib.util.find_spec(n) is not None for n in
                                         ("pandas", "moviepy", "scenedetect", "cv2", "faster_whisper")},
            "network_required_for_core": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    sub.add_parser("doctor")
    for name in ("audit", "inspect", "scan"):
        p = sub.add_parser(name)
        p.add_argument("input", type=Path)
    p = sub.add_parser("render")
    p.add_argument("plan", type=Path)
    p.add_argument("output", type=Path)
    opts = parser.parse_args()
    try:
        if opts.action == "render":
            result = render(opts.plan, opts.output)
        elif opts.action == "doctor":
            result = doctor()
        else:
            result = {"audit": audit, "inspect": inspect, "scan": scan}[opts.action](opts.input)
        print(json.dumps(result, indent=2, ensure_ascii=False))
    except (ValueError, KeyError, OSError, subprocess.SubprocessError) as error:
        parser.exit(1, f"Error: {error}\n")


if __name__ == "__main__":
    main()
