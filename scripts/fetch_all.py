#!/usr/bin/env python3
"""Fetch metadata and English subtitles for all 68 Nikhil Kamath podcast episodes."""
import concurrent.futures
import json
import os
import subprocess
from pathlib import Path

PROJ = Path("/home/soham/Projects/wtf-analytics")
TRANSCRIPTS = PROJ / "transcripts"
META_DIR = PROJ / "data" / "meta"
TRANSCRIPTS.mkdir(parents=True, exist_ok=True)
META_DIR.mkdir(parents=True, exist_ok=True)

TSV = Path("/home/soham/.gemini/antigravity-cli/brain/88a72d01-7e93-486a-848a-843904830d2c/scratch/channel_videos.tsv")

episodes = []
for line in TSV.read_text().splitlines():
    parts = line.split("\\t") if "\\t" in line else line.split("\t")
    if len(parts) < 4:
        continue
    vid, dur_raw, dstr, title = parts[0], parts[1], parts[2], parts[3]
    dur = int(float(dur_raw)) if dur_raw != "NA" else 0
    tl = title.lower()
    if "stitch" in tl or "trailer" in tl or dur < 1800:
        continue
    episodes.append({"id": vid, "duration": dur, "duration_string": dstr, "title": title})

def fetch_one(ep):
    vid = ep["id"]
    url = f"https://www.youtube.com/watch?v={vid}"
    meta_path = META_DIR / f"{vid}.info.json"
    # Check if already downloaded
    existing_subs = list(TRANSCRIPTS.glob(f"{vid}.*.srt"))
    if meta_path.exists() and existing_subs:
        return (vid, "cached", existing_subs[0].name)

    cmd = [
        "yt-dlp",
        "--skip-download",
        "--write-info-json",
        "--write-sub",
        "--write-auto-sub",
        "--sub-langs", "en,en-IN,en-US,en-GB,en-orig",
        "--sub-format", "srt",
        "--no-warnings",
        "-o", str(TRANSCRIPTS / "%(id)s.%(ext)s"),
        url,
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, timeout=90)
    # Move info.json to META_DIR if written in TRANSCRIPTS
    written_info = TRANSCRIPTS / f"{vid}.info.json"
    if written_info.exists():
        written_info.replace(meta_path)
    subs = list(TRANSCRIPTS.glob(f"{vid}.*.srt"))
    status = "ok" if subs else f"no_sub(rc={res.returncode})"
    return (vid, status, subs[0].name if subs else res.stderr[-120:].strip())

print(f"Fetching {len(episodes)} episodes with 6 workers...")
ok = 0
with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:
    for vid, status, detail in ex.map(fetch_one, episodes):
        if status in ("ok", "cached"):
            ok += 1
        print(f"{vid}: {status} ({detail})", flush=True)
print(f"DONE: {ok}/{len(episodes)} transcripts ready.")
