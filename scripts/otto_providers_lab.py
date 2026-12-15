"""
Otto provider lab: does ANY outside scraping service get Otto's real search results? A diagnostic, run by hand; saves and commits nothing.

It sends one Otto keyword to each service whose key exists and prints, for each: did a REAL results page come back (about 120 products in page
order), how many products, and where our Otto products are. Services (each runs only when its secret exists):

  APIFY_TOKEN          two ready-made Apify actors: solidcode/otto-de-scraper (returns a position) and abotapi/otto-de-scraper (page order)
  SCRAPFLY_KEY         Scrapfly web scraping API with its anti-bot bypass (asp), German exit
  SCRAPEUNBLOCKER_KEY  ScrapeUnblocker (500 free requests on sign-up)

Money: one keyword, one page per service: cents. Keys are never printed. Raw answers are written to otto-providers/ (uploaded as an artifact).
"""

import json
import os
import re
import sys
import time
import urllib.parse
from pathlib import Path

import requests

import otto_rank_tracker as classic
import otto_studio_report as rep

OUT = Path("otto-providers")
TIMEOUT = 330


def keyword_arg() -> str:
    return (sys.argv[1].strip() if len(sys.argv) > 1 else "") or rep.first_otto_keyword()


def verdict_for(ids, errors, raw_len, refusal_text=""):
    n = len(ids)
    if n >= rep.REAL_PAGE_AT_LEAST:
        return f"REAL RESULTS ({n} products)"
    if n:
        return f"PARTIAL ({n} products; a full page has up to 120)"
    text = " ".join(errors) + " " + refusal_text
    if rep.OTTO_REFUSAL.search(text):
        return "REFUSED BY OTTO (Otto's own error page)"
    return f"NO PRODUCTS (answer of {raw_len:,} characters)" if raw_len else "NO ANSWER"


def apify(actor: str, payload: dict, token: str):
    url = f"https://api.apify.com/v2/acts/{actor}/run-sync-get-dataset-items"
    r = requests.post(url, params={"timeout": 300}, headers={"Authorization": f"Bearer {token}"}, json=payload, timeout=TIMEOUT)
    note = f"HTTP {r.status_code}"
    try:
        data = r.json()
    except ValueError:
        return {"ids": [], "errors": [r.text[:200]], "raw": r.text, "note": note, "sponsored": 0}
    out = rep.read_run(data)
    if r.status_code >= 400:
        out["errors"].append(str(data)[:200])
    out.update(raw=json.dumps(data, ensure_ascii=False)[:200000], note=note)
    return out


def from_html(html: str, note: str):
    ids = classic.extract_ordered_product_ids(html) if html else []
    refusal = re.search(rep.OTTO_REFUSAL, html[:20000]) if html else None
    return {"ids": ids, "errors": [], "raw": html, "note": note, "sponsored": 0, "refusal": refusal.group(0) if refusal else ""}


def scrapfly(url: str, key: str):
    r = requests.get("https://api.scrapfly.io/scrape", timeout=TIMEOUT,
                     params={"key": key, "url": url, "asp": "true", "country": "de", "render_js": "false"})
    try:
        body = r.json()
        html = (body.get("result") or {}).get("content") or ""
        status = (body.get("result") or {}).get("status_code")
        err = (body.get("result") or {}).get("error") or body.get("message") or ""
        cost = (body.get("context") or {}).get("cost", {}).get("total") if isinstance(body.get("context"), dict) else None
        out = from_html(html, f"HTTP {r.status_code}, Otto answered {status}" + (f", cost {cost} credits" if cost is not None else ""))
        if err:
            out["errors"].append(str(err)[:200])
        return out
    except ValueError:
        return {"ids": [], "errors": [r.text[:200]], "raw": r.text, "note": f"HTTP {r.status_code}", "sponsored": 0}


def scrapeunblocker(url: str, key: str):
    last = None
    for extra in ({"country": "de"}, {}):                       # the page does not say whether a country can be chosen: try with, then without
        r = requests.post("https://api.scrapeunblocker.com/getPageSource", params={"url": url, **extra},
                          headers={"x-scrapeunblocker-key": key}, timeout=TIMEOUT)
        last = r
        if r.status_code < 400:
            break
    out = from_html(last.text, f"HTTP {last.status_code}" + (" (country not accepted, sent without)" if not extra and last is r else ""))
    if last.status_code >= 400:
        out["errors"].append(last.text[:200])
    return out


def main():
    keyword = keyword_arg()
    url = rep.search_address(keyword)
    OUT.mkdir(exist_ok=True)
    runs = []
    t = os.environ
    if t.get("APIFY_TOKEN"):
        runs.append(("Apify solidcode/otto-de-scraper", lambda: apify("solidcode~otto-de-scraper",
                    {"searchQueries": [keyword], "maxResults": 120, "includeSponsored": True}, t["APIFY_TOKEN"])))
        runs.append(("Apify abotapi/otto-de-scraper", lambda: apify("abotapi~otto-de-scraper",
                    {"mode": "search", "searchTerm": keyword, "maxItems": 120, "maxPages": 1, "fetchDetails": False, "fetchReviews": False},
                    t["APIFY_TOKEN"])))
    if t.get("SCRAPFLY_KEY"):
        runs.append(("Scrapfly (asp, DE)", lambda: scrapfly(url, t["SCRAPFLY_KEY"])))
    if t.get("SCRAPEUNBLOCKER_KEY"):
        runs.append(("ScrapeUnblocker", lambda: scrapeunblocker(url, t["SCRAPEUNBLOCKER_KEY"])))
    if not runs:
        print("No service key found. Add at least one secret: APIFY_TOKEN, SCRAPFLY_KEY or SCRAPEUNBLOCKER_KEY.")
        return 1
    items = rep.our_otto_items(keyword)
    shown = [i for i in items if i[3]] or items
    print(f"Otto search {keyword!r}: {url}\n")
    lines = ["| Service | Verdict | Products | Our products | Note |", "|---|---|--:|---|---|"]
    for name, fn in runs:
        started = time.time()
        try:
            res = fn()
        except Exception as e:                                  # a broken service must not stop the others
            res = {"ids": [], "errors": [f"{type(e).__name__}: {str(e)[:160]}"], "raw": "", "note": "request failed", "sponsored": 0}
        secs = time.time() - started
        ids = res["ids"]
        v = verdict_for(ids, res["errors"], len(res.get("raw") or ""), res.get("refusal", ""))
        ours = []
        for project, sku, pid, _ in shown:
            pos = classic.position_of(ids, pid) if (pid and ids) else None
            ours.append(f"{sku or pid}: " + (f"#{pos}" if pos else "not found"))
        slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
        (OUT / f"{slug}.txt").write_text((res.get("raw") or "")[:3_000_000], encoding="utf-8", errors="replace")
        print(f"== {name}: {v} in {secs:.0f}s ({res.get('note')})")
        if ids:
            print("   first IDs: " + ", ".join(ids[:8]))
        if res["errors"]:
            print("   said: " + " | ".join(res["errors"][:2]))
        for o in ours:
            print("   " + o)
        lines.append(f"| {name} | {v} | {len(ids)} | {'; '.join(ours) or '-'} | {res.get('note')} {'; '.join(res['errors'][:1])[:120]} |")
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as f:
            f.write(f"### Otto providers, {keyword!r}\n\n" + "\n".join(lines) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
