#!/usr/bin/env python3
"""Bootstrap historical CSV and append newly published lotto draws."""
import csv, io, json, os, re, sys, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CSV_PATH = ROOT / "data" / "draws.csv"
SEED_URL = "https://raw.githubusercontent.com/asdfry/lotto645-recommender/main/data/draws.csv"
HEADERS = {"User-Agent": "Mozilla/5.0", "Referer": "https://www.dhlottery.co.kr/"}

def get(url):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8")

def bootstrap():
    if CSV_PATH.exists() and CSV_PATH.stat().st_size > 1000:
        return
    print("Initial CSV missing; downloading public historical seed.")
    text = get(SEED_URL)
    CSV_PATH.parent.mkdir(parents=True, exist_ok=True)
    CSV_PATH.write_text(text, encoding="utf-8")
    print(f"Seeded {len(text.splitlines())-1} draws.")

def latest_round():
    obj = json.loads(get("https://www.dhlottery.co.kr/selectMainInfo.do"))
    # Locate latest round in the known response structure.
    def walk(x):
        if isinstance(x, dict):
            if "lt645" in x and isinstance(x["lt645"], list) and x["lt645"]:
                vals = [v for v in x["lt645"] if isinstance(v, dict)]
                for v in reversed(vals):
                    for k in ("ltEpsd", "srchLtEpsd", "drawNo", "drwNo"):
                        if k in v:
                            try: return int(v[k])
                            except (TypeError, ValueError): pass
            for v in x.values():
                got = walk(v)
                if got: return got
        elif isinstance(x, list):
            for v in x:
                got = walk(v)
                if got: return got
        return None
    n = walk(obj)
    if not n: raise RuntimeError("Could not identify latest draw number from lottery response.")
    return n

def parse_record(obj):
    # API response property names may vary as the official site evolves.
    aliases = {
      "draw": ("ltEpsd","srchLtEpsd","drawNo","drwNo","epsd"),
      "bonus": ("bnsNum","bnusNo","bonusNo","bonusNumber"),
    }
    def find(d, keys):
        for k in keys:
            if k in d:
                try: return int(d[k])
                except (TypeError, ValueError): pass
        return None
    if not isinstance(obj, dict): return None
    draw = find(obj, aliases["draw"])
    bonus = find(obj, aliases["bonus"])
    nums = []
    for i in range(1,7):
        n = find(obj, (f"tm1WnNo{i}", f"drwtNo{i}", f"lt645WnNo{i}", f"wnNo{i}"))
        if n is None: return None
        nums.append(n)
    if not draw or not bonus or any(n<1 or n>45 for n in nums): return None
    return {"draw_no":draw, **{f"n{i+1}":n for i,n in enumerate(sorted(nums))}, "bonus":bonus,
            "first_prize_winners":0, "first_prize_amount":0}

def records(obj):
    out=[]
    def walk(x):
        if isinstance(x, dict):
            rec=parse_record(x)
            if rec: out.append(rec)
            for v in x.values(): walk(v)
        elif isinstance(x, list):
            for v in x: walk(v)
    walk(obj)
    unique={r["draw_no"]:r for r in out}
    return list(unique.values())

def main():
    bootstrap()
    with CSV_PATH.open(encoding="utf-8-sig", newline="") as f:
        old=list(csv.DictReader(f))
    have={int(r["draw_no"]) for r in old}
    latest=latest_round()
    print(f"Latest draw reported by site: {latest}; local CSV: {max(have) if have else 0}")
    added=[]
    # New endpoint returns a batch around requested round. Walk forward in batches.
    for target in range(max(have, default=0)+1, latest+1, 10):
        url=f"https://www.dhlottery.co.kr/lt645/selectPstLt645InfoNew.do?srchDir=center&srchLtEpsd={target}"
        batch=records(json.loads(get(url)))
        for r in batch:
            if r["draw_no"] not in have:
                added.append(r); have.add(r["draw_no"])
    if not added:
        print("No new parseable draws. Existing data retained.")
        return
    fields=["draw_no","n1","n2","n3","n4","n5","n6","bonus","first_prize_winners","first_prize_amount"]
    with CSV_PATH.open("a",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=fields)
        for r in sorted(added,key=lambda x:x["draw_no"]): w.writerow(r)
    print(f"Added {len(added)} draw(s).")
if __name__=="__main__": main()
