#!/usr/bin/env python3
"""Reproducible 2026 Firecrawl vs DIY Playwright monthly cost calculator."""
import argparse
import math

TIERS = [
    ("Free", 0, 1000, None),
    ("Hobby", 16, 5000, 1000),
    ("Standard", 83, 100000, 2000),
    ("Growth", 333, 500000, 2500),
    ("Scale", 599, 1000000, 5000),
]

def vps_cost(pages: int) -> int:
    if pages <= 25000:
        return 15
    if pages <= 100000:
        return 35
    if pages <= 250000:
        return 70
    return 120

def compare(pages: int, mode: str, rate: float, hours: float) -> dict:
    credits = pages * (5 if mode == "json" else 1)
    best = None
    for name, base, incl, per5 in TIERS:
        if credits > incl and per5 is None:
            continue
        extra = max(0, credits - incl)
        overage = math.ceil(extra / per5) * 5 if extra > 0 and per5 else 0
        total = base + overage
        if best is None or total < best[1]:
            best = (name, total, base, overage)
    vps = vps_cost(pages)
    proxy = round((pages / 1000) * 2)
    eng = round(rate * hours)
    diy_total = vps + proxy + eng
    return {
        "pages": pages,
        "mode": mode,
        "credits": credits,
        "firecrawl_tier": best[0],
        "firecrawl_total": best[1],
        "firecrawl_base": best[2],
        "firecrawl_overage": best[3],
        "diy_vps": vps,
        "diy_proxy": proxy,
        "diy_eng": eng,
        "diy_total": diy_total,
        "savings": diy_total - best[1],
    }

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--pages", type=int, default=10000)
    p.add_argument("--mode", choices=["markdown", "json"], default="markdown")
    p.add_argument("--rate", type=float, default=50)
    p.add_argument("--hours", type=float, default=2)
    a = p.parse_args()
    r = compare(a.pages, a.mode, a.rate, a.hours)
    print(f"Pages/mo: {r['pages']:,} ({r['mode']}, {r['credits']:,} credits)")
    print(f"Firecrawl {r['firecrawl_tier']}: ${r['firecrawl_total']}/mo (base ${r['firecrawl_base']} + overage ${r['firecrawl_overage']})")
    print(f"DIY Playwright: ${r['diy_total']}/mo (VPS ${r['diy_vps']} + proxies ${r['diy_proxy']} + upkeep ${r['diy_eng']})")
    print(f"Net difference (DIY - Firecrawl): ${r['savings']}/mo")

if __name__ == "__main__":
    main()
