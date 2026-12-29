#!/usr/bin/env python3
"""Build master episode dataset and extract middle-class & numeric mentions."""
import csv
import json
import re
from pathlib import Path

PROJ = Path("/home/soham/Projects/wtf-analytics")
META_DIR = PROJ / "data" / "meta"
TRANS_DIR = PROJ / "transcripts"
TSV = Path("/home/soham/.gemini/antigravity-cli/brain/88a72d01-7e93-486a-848a-843904830d2c/scratch/channel_videos.tsv")

ep_ids = []
for line in TSV.read_text().splitlines():
    parts = line.split("\\t") if "\\t" in line else line.split("\t")
    if len(parts) < 4:
        continue
    vid, dur_raw, dstr, title = parts[0], parts[1], parts[2], parts[3]
    dur = int(float(dur_raw)) if dur_raw != "NA" else 0
    tl = title.lower()
    if "stitch" in tl or "trailer" in tl or dur < 1800:
        continue
    ep_ids.append(vid)

episodes = []
mc_hits = []

for vid in ep_ids:
    meta_file = META_DIR / f"{vid}.info.json"
    meta = json.loads(meta_file.read_text()) if meta_file.exists() else {}
    srts = sorted(TRANS_DIR.glob(f"{vid}.*.srt"))
    srt = next((s for s in srts if s.name == f"{vid}.en.srt"), srts[0] if srts else None)

    word_count = 0
    mc_count = 0
    if srt:
        text = srt.read_text(errors="ignore")
        blocks = re.split(r"\n\s*\n", text.strip())
        plain_words = []
        for idx, b in enumerate(blocks):
            lines = b.splitlines()
            body = " ".join(lines[2:]) if len(lines) > 2 else ""
            plain_words.extend(body.split())
            if re.search(r"middle[\s\-]?class|lower[\s\-]?middle", body, re.I):
                mc_count += 1
                ts = lines[1].split(" --> ")[0] if len(lines) > 1 and "-->" in lines[1] else "00:00:00,000"
                ctx = " ".join(
                    " ".join(blocks[j].splitlines()[2:])
                    for j in range(max(0, idx - 3), min(len(blocks), idx + 4))
                )
                mc_hits.append({
                    "episode_id": vid,
                    "title": meta.get("title", vid),
                    "ts": ts,
                    "context": re.sub(r"\s+", " ", ctx).strip(),
                })
        word_count = len(plain_words)

    title = meta.get("title", vid)
    tl = title.lower()
    if "people by wtf" in tl or "people with" in tl:
        series = "People by WTF"
    elif "wtf is finance" in tl:
        series = "WTF is Finance"
    elif "wtf online" in tl:
        series = "WTF Online"
    elif "wtfund" in tl:
        series = "WTFund"
    elif "the foundery" in tl:
        series = "The Foundery"
    else:
        series = "WTF is"

    episodes.append({
        "id": vid,
        "title": title,
        "series": series,
        "upload_date": meta.get("upload_date", ""),
        "duration_sec": meta.get("duration", 0),
        "duration_str": meta.get("duration_string", ""),
        "view_count": meta.get("view_count", 0),
        "like_count": meta.get("like_count", 0),
        "comment_count": meta.get("comment_count", 0),
        "word_count": word_count,
        "middle_class_mentions": mc_count,
        "url": f"https://www.youtube.com/watch?v={vid}",
        "has_transcript": bool(srt),
    })

(PROJ / "data" / "episodes.json").write_text(json.dumps(episodes, indent=2))
(PROJ / "data" / "middle_class_hits.json").write_text(json.dumps(mc_hits, indent=2))

with open(PROJ / "data" / "episodes.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(episodes[0].keys()))
    w.writeheader()
    w.writerows(episodes)

total_views = sum(e["view_count"] or 0 for e in episodes)
total_hrs = sum(e["duration_sec"] or 0 for e in episodes) / 3600
total_words = sum(e["word_count"] for e in episodes)
ep_with_mc = len(set(h["episode_id"] for h in mc_hits))
print(f"Episodes: {len(episodes)} | With transcript: {sum(e['has_transcript'] for e in episodes)}")
print(f"Total views: {total_views:,}")
print(f"Total duration: {total_hrs:.1f} hrs")
print(f"Total spoken words: {total_words:,}")
print(f"Middle-class hits: {len(mc_hits)} across {ep_with_mc} episodes")
