#!/usr/bin/env python3
"""Build verified ground-truth datasets (JSON, CSV, XLSX) for WTF Analytics."""
import csv
import json
import re
from collections import Counter
from pathlib import Path

PROJ = Path("/home/soham/Projects/wtf-analytics")
DATA = PROJ / "data"
CSV_DIR = DATA / "csv"
CSV_DIR.mkdir(parents=True, exist_ok=True)
TRANS_DIR = PROJ / "transcripts"
META_DIR = DATA / "meta"

episodes = json.loads((DATA / "episodes.json").read_text())

def ts_to_sec(ts_str):
    h, m, s = ts_str.split(",")[0].split(":")
    return int(h) * 3600 + int(m) * 60 + int(s)

# 1. Verified Middle-Class Claims (manually verified against SRT + chapters)
verified_mc = [
    {
        "speaker": "Gaurav Munjal",
        "role_company": "Co-founder, Unacademy",
        "is_guest": True,
        "claim_tier": "Middle Class",
        "episode_id": "01qfxLY2rhQ",
        "episode_title": "Ep #5 | EdTech What's Broken, What's Next?",
        "timestamp": "00:02:12",
        "youtube_url": f"https://www.youtube.com/watch?v=01qfxLY2rhQ&t={ts_to_sec('00:02:12')}s",
        "exact_quote": "Father's a doctor, grew up in Jaipur, middle class family... for me to come from a middle class background and say no to 16 lakhs per annum back in 2012.",
        "notable_detail": "Revisited in Ep 'Other Side of Entrepreneurship' (C4VIsUxa5lI @ 00:55:44) noting he got trolled for mentioning his family's Maruti 800."
    },
    {
        "speaker": "Ronnie Screwvala",
        "role_company": "Co-founder, upGrad / UTV",
        "is_guest": True,
        "claim_tier": "Lower-Middle Class",
        "episode_id": "01qfxLY2rhQ",
        "episode_title": "Ep #5 | EdTech What's Broken, What's Next?",
        "timestamp": "00:09:28",
        "youtube_url": f"https://www.youtube.com/watch?v=01qfxLY2rhQ&t={ts_to_sec('00:09:28')}s",
        "exact_quote": "Proud of having a very low middle class upbringing, keeps your feet on the ground... coming from the lower middle class home.",
        "notable_detail": "Credited lower-middle-class roots for learning soft skills early."
    },
    {
        "speaker": "Jay Kotak",
        "role_company": "Co-head, Kotak811 (son of Uday Kotak)",
        "is_guest": True,
        "claim_tier": "Middle-Class Values",
        "episode_id": "01qfxLY2rhQ",
        "episode_title": "Ep #5 | EdTech What's Broken, What's Next?",
        "timestamp": "00:24:15",
        "youtube_url": f"https://www.youtube.com/watch?v=01qfxLY2rhQ&t={ts_to_sec('00:24:15')}s",
        "exact_quote": "I grew up in Mumbai, middle class values, quite sheltered, and dad founded Kotak.",
        "notable_detail": "Distinguished 'middle-class values' while acknowledging family wealth/privilege."
    },
    {
        "speaker": "Harshil Mathur",
        "role_company": "Co-founder & CEO, Razorpay",
        "is_guest": True,
        "claim_tier": "Middle Class",
        "episode_id": "hBvInWQWpZ0",
        "episode_title": "WTF is Payments? | PhonePe, Razorpay & NPCI",
        "timestamp": "00:14:26",
        "youtube_url": f"https://www.youtube.com/watch?v=hBvInWQWpZ0&t={ts_to_sec('00:14:26')}s",
        "exact_quote": "I was born in Jaipur, grew up in an average middle class family in Jaipur. Dad worked in a bank... He was a clerk, actually.",
        "notable_detail": "Father started as a bank clerk and retired as a manager."
    },
    {
        "speaker": "Howard Marks",
        "role_company": "Co-founder, Oaktree Capital",
        "is_guest": True,
        "claim_tier": "Middle Class",
        "episode_id": "2HIJlD46Kig",
        "episode_title": "Howard Marks: AI, Debt vs Equity & The Next 40 Years Of Investing",
        "timestamp": "00:02:33",
        "youtube_url": f"https://www.youtube.com/watch?v=2HIJlD46Kig&t={ts_to_sec('00:02:33')}s",
        "exact_quote": "Queens, New York... middle-class upbringing. Neither parent went to college... lived a comfortable middle-class existence.",
        "notable_detail": "Father was an accountant; attended NYC public schools."
    },
    {
        "speaker": "Ray Dalio",
        "role_company": "Founder, Bridgewater Associates",
        "is_guest": True,
        "claim_tier": "Lower-Middle Class",
        "episode_id": "0YKTsHr5bDE",
        "episode_title": "WTF Is Wealth? Ray Dalio Breaks It Down",
        "timestamp": "00:03:35",
        "youtube_url": f"https://www.youtube.com/watch?v=0YKTsHr5bDE&t={ts_to_sec('00:03:35')}s",
        "exact_quote": "It was a loving family. It was not poor, not—it was lower middle class. I did jobs when I was young.",
        "notable_detail": "Worked as a golf caddy as a kid."
    },
    {
        "speaker": "Rahul Sharma",
        "role_company": "Co-founder, Micromax",
        "is_guest": True,
        "claim_tier": "Middle Class",
        "episode_id": "lRjprPQHuXw",
        "episode_title": "Ep #23 | WTF are Consumer Electronics?",
        "timestamp": "00:24:37",
        "youtube_url": f"https://www.youtube.com/watch?v=lRjprPQHuXw&t={ts_to_sec('00:24:37')}s",
        "exact_quote": "I grew up in Delhi. Born in a middle class family, father was a school teacher, mother was a housewife.",
        "notable_detail": "Youngest kid in the family."
    },
    {
        "speaker": "Amit Khatri",
        "role_company": "Co-founder, Noise",
        "is_guest": True,
        "claim_tier": "Middle Class",
        "episode_id": "lRjprPQHuXw",
        "episode_title": "Ep #23 | WTF are Consumer Electronics?",
        "timestamp": "01:09:10",
        "youtube_url": f"https://www.youtube.com/watch?v=lRjprPQHuXw&t={ts_to_sec('01:09:10')}s",
        "exact_quote": "I come from a small town, Bikaner, Rajasthan. And typical middle-class family. Father used to work with bank (SBBJ).",
        "notable_detail": "Grandfather was an advocate; small-town expectation was doctor or engineer."
    },
    {
        "speaker": "Adithya (Mossant)",
        "role_company": "Founder, Mossant Fermentary",
        "is_guest": True,
        "claim_tier": "Middle Class",
        "episode_id": "wHQiewz8k9g",
        "episode_title": "Ep #22 | WTF are Craft Beverages?",
        "timestamp": "00:10:37",
        "youtube_url": f"https://www.youtube.com/watch?v=wHQiewz8k9g&t={ts_to_sec('00:10:37')}s",
        "exact_quote": "Not at all, hardworking middle class family, it's just that they wanted the best for their son.",
        "notable_detail": "Clarified after Nikhil joked his dad might be a BBMP politician."
    },
    {
        "speaker": "Kriti Sanon",
        "role_company": "Actor & Founder, Hyphen",
        "is_guest": True,
        "claim_tier": "Upper-Middle Class",
        "episode_id": "2_yA6GoqUnY",
        "episode_title": "Ep #19 | WTF is 'Making it' in an Offbeat Career?",
        "timestamp": "00:25:22",
        "youtube_url": f"https://www.youtube.com/watch?v=2_yA6GoqUnY&t={ts_to_sec('00:25:22')}s",
        "exact_quote": "I've come from a middle class family... anybody who says middle class on camera gets trolled... CA and PhD, so upper middle class whatever.",
        "notable_detail": "Explicitly predicted getting trolled for saying middle class on camera."
    },
    {
        "speaker": "Sean Hyunil Sohn",
        "role_company": "CEO, Krafton India",
        "is_guest": True,
        "claim_tier": "Middle Class",
        "episode_id": "VIlfHB7Jk2s",
        "episode_title": "Ep #17 | WTF is Gaming in India?",
        "timestamp": "00:14:05",
        "youtube_url": f"https://www.youtube.com/watch?v=VIlfHB7Jk2s&t={ts_to_sec('00:14:05')}s",
        "exact_quote": "Parents who are working for one of the largest state company... so I'm from the middle class family.",
        "notable_detail": "Nikhil joked South Korean middle class ($70k-$80k) is much richer than Indian middle class."
    },
    {
        "speaker": "Animesh Agarwal (8bit Thug)",
        "role_company": "Founder, S8UL / 8bit Creatives",
        "is_guest": True,
        "claim_tier": "Middle Class",
        "episode_id": "VIlfHB7Jk2s",
        "episode_title": "Ep #17 | WTF is Gaming in India?",
        "timestamp": "00:44:45",
        "youtube_url": f"https://www.youtube.com/watch?v=VIlfHB7Jk2s&t={ts_to_sec('00:44:45')}s",
        "exact_quote": "I come from a middle class family, my father is a chartered accountant, my sister is a chartered accountant.",
        "notable_detail": "Nikhil teased: 'You're going to get trolled for calling chartered accountant middle class.'"
    },
    {
        "speaker": "Ghazal Alagh",
        "role_company": "Co-founder, Mamaearth (Honasa)",
        "is_guest": True,
        "claim_tier": "Middle Class",
        "episode_id": "FPV5fAkqyBs",
        "episode_title": "Ep #16 | What character 'flaws' make the best entrepreneurs?",
        "timestamp": "00:02:25",
        "youtube_url": f"https://www.youtube.com/watch?v=FPV5fAkqyBs&t={ts_to_sec('00:02:25')}s",
        "exact_quote": "So I come from a humble middle class family, I was born and brought up in Chandigarh.",
        "notable_detail": "Discussed early financial independence drive."
    },
    {
        "speaker": "Sajith Sivanandan",
        "role_company": "Head of Disney+ Hotstar (at recording)",
        "is_guest": True,
        "claim_tier": "Middle Class",
        "episode_id": "hNV6urpwrk8",
        "episode_title": "Ep #8 | WTF is Going on in the World of Content",
        "timestamp": "00:14:22",
        "youtube_url": f"https://www.youtube.com/watch?v=hNV6urpwrk8&t={ts_to_sec('00:14:22')}s",
        "exact_quote": "We were very, very clearly middle class, there was no rags to riches story... neither here nor there.",
        "notable_detail": "Pushed back against 'pretending to be rags-to-riches'."
    },
    {
        "speaker": "Vidit Aatrey / Sujeet Kumar",
        "role_company": "Co-founder, Meesho / Founder, Udaan",
        "is_guest": True,
        "claim_tier": "Lower-Middle Class",
        "episode_id": "UKag4LVAEdU",
        "episode_title": "Ep #3 | WTF is E-commerce",
        "timestamp": "00:11:31",
        "youtube_url": f"https://www.youtube.com/watch?v=UKag4LVAEdU&t={ts_to_sec('00:11:31')}s",
        "exact_quote": "When I was growing up coming from a lower middle class family, it's a very top-of-mind thing to solve.",
        "notable_detail": "Immediate reply to Nikhil's own middle-class upbringing story."
    },
    {
        "speaker": "Nikhil Kamath",
        "role_company": "Host & Co-founder, Zerodha",
        "is_guest": False,
        "claim_tier": "Host (Middle Class)",
        "episode_id": "01qfxLY2rhQ",
        "episode_title": "Multiple Episodes (Ep #3, Ep #5, PM Modi)",
        "timestamp": "00:31:30",
        "youtube_url": f"https://www.youtube.com/watch?v=01qfxLY2rhQ&t={ts_to_sec('00:31:30')}s",
        "exact_quote": "I'm also from a middle class family... my mom was a music teacher and my dad was a bank employee.",
        "notable_detail": "Also repeated in Hindi to PM Modi (yTMYtcQLLaw @ 00:56:29)."
    }
]

# 2. Extract top financial/valuation/scale claims with context
money_pat = re.compile(r"(?:\$|₹|Rs\.?\s?)?\b\d+(?:,\d+)*(?:\.\d+)?\s*(?:billion|million|trillion|crore|crores|lakh|lakhs)\b", re.I)
financial_claims = []
for ep in episodes:
    vid = ep["id"]
    srts = sorted(TRANS_DIR.glob(f"{vid}.*.srt"))
    srt = next((s for s in srts if s.name == f"{vid}.en.srt"), srts[0] if srts else None)
    if not srt:
        continue
    blocks = re.split(r"\n\s*\n", srt.read_text(errors="ignore").strip())
    seen_ep = set()
    for idx, b in enumerate(blocks):
        lines = b.splitlines()
        body = " ".join(lines[2:]) if len(lines) > 2 else ""
        for m in money_pat.finditer(body):
            val = re.sub(r"\s+", " ", m.group(0)).strip()
            if val.lower() in seen_ep:
                continue
            seen_ep.add(val.lower())
            ts = lines[1].split(" --> ")[0].split(",")[0] if len(lines) > 1 and "-->" in lines[1] else "00:00:00"
            ctx = " ".join(" ".join(blocks[j].splitlines()[2:]) for j in range(max(0, idx - 1), min(len(blocks), idx + 2)))
            financial_claims.append({
                "episode_id": vid,
                "episode_title": ep["title"],
                "series": ep["series"],
                "metric_value": val,
                "timestamp": ts,
                "youtube_url": f"https://www.youtube.com/watch?v={vid}&t={ts_to_sec(ts)}s",
                "context": re.sub(r"\s+", " ", ctx).strip()[:260]
            })
            if len(seen_ep) >= 12:
                break

# 3. Industry coverage & missed gaps + future guests
industry_coverage = [
    {"industry": "AI & Compute", "episodes_count": 5, "status": "Heavily Covered", "examples": "WTF is AI?, Dario Amodei, Sam Altman, Yann LeCun, Aravind Srinivas"},
    {"industry": "Finance, Investing & Macro", "episodes_count": 7, "status": "Heavily Covered", "examples": "Howard Marks, Ray Dalio, Ruchir Sharma, WTF is VC, Finance Ep 4"},
    {"industry": "Consumer Brands, Beauty & F&B", "episodes_count": 6, "status": "Heavily Covered", "examples": "Beauty/Skincare, Craft Beverages, Restaurants, Fashion/Home, Alcohol"},
    {"industry": "Payments, Crypto & Fintech", "episodes_count": 3, "status": "Covered", "examples": "WTF is Payments (PhonePe/Razorpay/NPCI), Brian Armstrong, Jay Kotak"},
    {"industry": "Consumer Tech & E-commerce", "episodes_count": 4, "status": "Covered", "examples": "Consumer Electronics, E-commerce, Gaming, Travel"},
    {"industry": "Pharma, Health & Biotech", "episodes_count": 4, "status": "Covered", "examples": "Mankind/Dr. Reddy's, Longevity, Kiran Mazumdar-Shaw, Health"},
    {"industry": "Politics & Global Policy", "episodes_count": 5, "status": "Covered", "examples": "PM Modi, Rishi Sunak, Ajay Banga, Omar Al Olama, Nikos Christodoulides"},
    {"industry": "Defense, Space & Aerospace", "episodes_count": 0, "status": "MISSED GAP", "examples": "Zero dedicated episodes on Indian private space/defense"},
    {"industry": "Semiconductors & Chip Design", "episodes_count": 0, "status": "MISSED GAP", "examples": "Zero dedicated episodes on India's fab/OSAT/semiconductor push"},
    {"industry": "Logistics, Ports & Railways", "episodes_count": 0, "status": "MISSED GAP", "examples": "Zero dedicated episodes on freight, cold-chain, or maritime"},
    {"industry": "Agriculture & AgriTech", "episodes_count": 0, "status": "MISSED GAP", "examples": "India's largest employer (~45% workforce) has 0 dedicated episodes"},
    {"industry": "Quick Commerce (10-min Delivery)", "episodes_count": 0, "status": "MISSED GAP", "examples": "Dunzo discussed post-mortem, but no Blinkit/Zepto/Instamart panel"},
    {"industry": "Energy, Nuclear & Power Grids", "episodes_count": 1, "status": "Under-covered", "examples": "Batteries covered, but no solar/nuclear/grid/discom episode"},
    {"industry": "Cybersecurity & Digital Trust", "episodes_count": 0, "status": "MISSED GAP", "examples": "Zero episodes despite massive UPI/digital fraud surface"},
    {"industry": "Sports Business & IPL Economics", "episodes_count": 0, "status": "MISSED GAP", "examples": "KL Rahul appeared on lifestyle, no episode on franchise/media rights"},
]

future_pitches = [
    {"topic": "WTF is Space & Defense?", "missed_industry": "SpaceTech & Defense", "suggested_guests": "Pawan Chandana (Skyroot), Awais Ahmed (Pixxel), Baba Kalyani (Bharat Forge), S. Somanath (ex-ISRO)", "why_it_hits": "India's private space/defense export boom is completely untouched across all 68 episodes."},
    {"topic": "WTF is Quick Commerce?", "missed_industry": "10-Min Delivery & Urban Logistics", "suggested_guests": "Albinder Dhindsa (Blinkit), Aadit Palicha (Zepto), Sriharsha Majety (Swiggy)", "why_it_hits": "Direct sequel to 'Other Side of Entrepreneurship' (Dunzo) — unit economics of dark stores."},
    {"topic": "WTF is Semiconductors?", "missed_industry": "Chips & DeepTech Hardware", "suggested_guests": "Ashwini Vaishnaw, Randhir Thakur (Tata Electronics), Lip-Bu Tan, Raja Koduri", "why_it_hits": "AI compute was covered 5x from the software side, 0x from the silicon/fab side."},
    {"topic": "WTF is Indian Agriculture?", "missed_industry": "AgriTech & Food Supply Chain", "suggested_guests": "Taranjeet Singh Bhamra (AgNext), Ananda Verma (Fasal), R.S. Sodhi (ex-Amul)", "why_it_hits": "45%+ of India's workforce & Kishore Biyani's 'India 3' has 0 dedicated episodes."},
    {"topic": "WTF is the Business of Sports?", "missed_industry": "IPL, Broadcast & Sports Tech", "suggested_guests": "Jay Shah / Arun Dhumal, Parth Jindal (JSW Sports), Harsh Jain (Dream11)", "why_it_hits": "Multi-billion dollar media rights & franchise valuations untouched."},
    {"topic": "WTF is Energy & Nuclear?", "missed_industry": "Power Grids, Solar & SMRs", "suggested_guests": "Sumant Sinha (ReNew), G.V. Sanjay Reddy, Dr. Anil Kakodkar", "why_it_hits": "AI data centers need power; Nikhil covered batteries (1h10m) but not generation/grids."},
]

# Write JSONs
(DATA / "middle_class_verified.json").write_text(json.dumps(verified_mc, indent=2))
(DATA / "financial_claims.json").write_text(json.dumps(financial_claims, indent=2))
(DATA / "industry_coverage.json").write_text(json.dumps(industry_coverage, indent=2))
(DATA / "future_pitches.json").write_text(json.dumps(future_pitches, indent=2))

# Write CSVs
def write_csv(name, rows):
    if not rows:
        return
    with open(CSV_DIR / name, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

write_csv("episodes_master.csv", episodes)
write_csv("middle_class_claims.csv", verified_mc)
write_csv("financial_claims.csv", financial_claims)
write_csv("industry_coverage.csv", industry_coverage)
write_csv("future_pitches.csv", future_pitches)

# Write multi-sheet XLSX if openpyxl available
try:
    import openpyxl
    wb = openpyxl.Workbook()
    sheets = [
        ("Middle Class Claims", verified_mc),
        ("Episodes Master (68)", episodes),
        ("Financial & Valuation Claims", financial_claims),
        ("Industry Gaps", industry_coverage),
        ("Future Podcast Pitches", future_pitches),
    ]
    for idx, (sname, rows) in enumerate(sheets):
        ws = wb.active if idx == 0 else wb.create_sheet(title=sname)
        ws.title = sname
        if not rows:
            continue
        headers = list(rows[0].keys())
        ws.append(headers)
        for r in rows:
            ws.append([str(r.get(h, "")) for h in headers])
    wb.save(DATA / "WTF_Analytics_Ground_Truth.xlsx")
    print("Saved multi-sheet Excel:", DATA / "WTF_Analytics_Ground_Truth.xlsx")
except ImportError:
    print("openpyxl not installed; CSVs saved in", CSV_DIR)

print(f"Verified MC claims: {len(verified_mc)} ({sum(1 for x in verified_mc if x['is_guest'])} guests + 1 host)")
print(f"Financial/valuation claims extracted: {len(financial_claims)}")
