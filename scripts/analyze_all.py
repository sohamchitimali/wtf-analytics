#!/usr/bin/env python3
"""Export all middle-class hits for speaker verification and extract deep metrics."""
import json
import re
from pathlib import Path

PROJ = Path("/home/soham/Projects/wtf-analytics")
META_DIR = PROJ / "data" / "meta"
TRANS_DIR = PROJ / "transcripts"
eps = json.loads((PROJ / "data" / "episodes.json").read_text())
hits = json.loads((PROJ / "data" / "middle_class_hits.json").read_text())

lines = []
for i, h in enumerate(hits, 1):
    eid = h["episode_id"]
    ts = h["ts"]
    title = h["title"][:65]
    ctx = h["context"]
    lines.append(f"[{i:02d}] {eid} @ {ts} | {title}\n     {ctx}\n")

# Check Modi Hindi hit
hi_srt = TRANS_DIR / "yTMYtcQLLaw.hi.srt"
if hi_srt.exists():
    blocks = re.split(r"\n\s*\n", hi_srt.read_text(errors="ignore").strip())
    for idx, b in enumerate(blocks):
        if re.search(r"मिडिल|मध्यम", b):
            bl = b.splitlines()
            ts = bl[1].split(" --> ")[0] if len(bl) > 1 and "-->" in bl[1] else "?"
            ctx = " ".join(" ".join(blocks[j].splitlines()[2:]) for j in range(max(0, idx - 3), min(len(blocks), idx + 4)))
            lines.append(f"[HI] yTMYtcQLLaw @ {ts} | People with The Prime Minister Shri Narendra Modi\n     {ctx}\n")

(PROJ / "data" / "mc_review.txt").write_text("\n".join(lines))

num_pat = re.compile(r"(?:\$|₹|Rs\.?\s?)?\b\d+(?:,\d+)*(?:\.\d+)?\s*(?:billion|million|trillion|crore|crores|lakh|lakhs|bn|mn|%|percent)\b", re.I)
metrics = []
for e in eps:
    vid = e["id"]
    srts = sorted(TRANS_DIR.glob(f"{vid}.*.srt"))
    srt = next((s for s in srts if s.name == f"{vid}.en.srt"), srts[0] if srts else None)
    meta_file = META_DIR / f"{vid}.info.json"
    meta = json.loads(meta_file.read_text()) if meta_file.exists() else {}
    desc = meta.get("description", "")
    chapters = [c.get("title", "") for c in (meta.get("chapters") or [])]
    found_nums = []
    if srt:
        body = " ".join(
            " ".join(b.splitlines()[2:])
            for b in re.split(r"\n\s*\n", srt.read_text(errors="ignore").strip())
            if len(b.splitlines()) > 2
        )
        found_nums = num_pat.findall(body)
    metrics.append({
        "id": vid,
        "title": e["title"],
        "series": e["series"],
        "upload_date": e["upload_date"],
        "view_count": e["view_count"],
        "like_count": e["like_count"],
        "comment_count": e["comment_count"],
        "duration_str": e["duration_str"],
        "word_count": e["word_count"],
        "numeric_claims_count": len(found_nums),
        "sample_metrics": list(dict.fromkeys(found_nums))[:25],
        "chapters_count": len(chapters),
        "chapters": chapters[:15],
        "description_snippet": desc[:600],
    })

(PROJ / "data" / "deep_metrics.json").write_text(json.dumps(metrics, indent=2))
print(f"Wrote {len(lines)} middle-class review entries to data/mc_review.txt")
print("Total numeric/financial claims:", sum(m["numeric_claims_count"] for m in metrics))
