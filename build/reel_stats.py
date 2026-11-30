"""Measured numbers for the influencer portfolio's reels.

One build-time fetch (``python build/reel_stats.py --fetch``) reads each reel's
public play, like and comment counts through Apify and writes
``content/influencer-results.json``. The site never calls out at run time.

The token is read from the environment (APIFY_TOKEN) for the one run and is
never written to disk. Engagement is (likes + comments) / views for every reel;
a reel without a view count carries no numbers and stays out of the totals.
"""

from __future__ import annotations

import argparse
import datetime as _dt
import json
import os
import pathlib
import time
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
RESULTS = ROOT / "content" / "influencer-results.json"
ACTOR = "data-slayer~instagram-post-details"
API = "https://api.apify.com/v2"


INTERACTIONS = ("likes", "comments", "shares", "saves")


def _inter(s: dict) -> int | None:
    vals = [s.get(k) for k in INTERACTIONS]
    if all(v is None for v in vals):
        return None
    return sum(v or 0 for v in vals)


def engagement(s: dict) -> float | None:
    """(likes + comments + shares + saves) / views — Bido's rule, every reel."""
    views, inter = s.get("views"), _inter(s)
    if not views or inter is None:
        return None
    return inter / views


def totals(stats: dict[str, dict], shortcodes: list[str],
           creators_by_code: dict[str, str]) -> dict:
    measured = [c for c in shortcodes if (stats.get(c) or {}).get("views")]
    views = sum(stats[c]["views"] for c in measured)
    inter = sum(_inter(stats[c]) or 0 for c in measured)
    return {
        "views": views,
        "engagement": inter / views if views else None,
        "creators": len({creators_by_code.get(c) for c in measured} - {None}),
        "posts": len(measured),
    }


def load(path: pathlib.Path = RESULTS) -> dict[str, dict]:
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8")).get("stats", {})


def _call(method: str, url: str, token: str, body: dict | None = None) -> dict:
    req = urllib.request.Request(
        url, method=method,
        data=json.dumps(body).encode() if body is not None else None,
        headers={"Authorization": f"Bearer {token}",
                 "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read())


def _num(item: dict, *keys) -> int | None:
    for k in keys:
        v = item.get(k)
        if isinstance(v, (int, float)) and v >= 0:
            return int(v)
    return None


def parse_item(it: dict) -> tuple[str, dict]:
    return it.get("code") or it.get("shortCode") or "", {
        "views": _num(it, "play_count", "view_count", "videoPlayCount"),
        "likes": _num(it, "like_count", "likesCount"),
        "comments": _num(it, "comment_count", "commentsCount"),
        "shares": _num(it, "share_count"),
        "saves": _num(it, "save_count"),
    }


def fetch(shortcodes: list[str], token: str, max_usd: float = 1.0) -> dict[str, dict]:
    run = _call("POST", f"{API}/acts/{ACTOR}/runs?maxTotalChargeUsd={max_usd}",
                token, {"postUrls": shortcodes})["data"]
    while run["status"] in ("READY", "RUNNING"):
        time.sleep(10)
        run = _call("GET", f"{API}/actor-runs/{run['id']}", token)["data"]
    if run["status"] != "SUCCEEDED":
        raise SystemExit(f"reel_stats: Apify run {run['id']} ended {run['status']}")
    items = _call("GET", f"{API}/datasets/{run['defaultDatasetId']}/items?clean=true",
                  token)
    out: dict[str, dict] = {}
    for it in items:
        code, st = parse_item(it)
        if code in shortcodes:
            out[code] = st
    return out


def _portfolio_codes() -> list[str]:
    import influencer_page as IP
    d = IP.load()
    return [p["code"] for p in d["posts"] if not IP._pulled(p)]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--fetch", action="store_true")
    ap.add_argument("--only", nargs="*", help="shortcodes to (re)fetch")
    a = ap.parse_args()
    if not a.fetch:
        ap.error("nothing to do: pass --fetch")
    token = os.environ.get("APIFY_TOKEN", "").strip()
    if not token:
        raise SystemExit("reel_stats: set APIFY_TOKEN for this run")
    codes = a.only or _portfolio_codes()
    stats = load()
    stats.update(fetch(codes, token))
    RESULTS.write_text(json.dumps(
        {"_fetched": _dt.datetime.now(_dt.timezone.utc).isoformat(timespec="seconds"),
         "_actor": ACTOR, "stats": stats}, indent=1), encoding="utf-8")
    measured = sum(1 for c in codes if (stats.get(c) or {}).get("views"))
    print(f"reel_stats: {measured}/{len(codes)} reels have views")


if __name__ == "__main__":
    import sys
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
    main()
