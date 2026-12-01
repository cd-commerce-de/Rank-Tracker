"""
Otto.de keyword rank tracker.

Otto has no public search API, so unlike eBay this goes through Bright
Data's Web Unlocker (see bright_data.py) to fetch the actual search-results
page, then finds your product's position in it.

How matching works: every Otto product page URL ends in a stable ID right
before the trailing slash, e.g.
    https://www.otto.de/p/some-product-title-S0ECP02L/
That ID (confirmed against a live otto.de search page while building this)
is what identifies "your" listing — not the page's CSS/HTML structure,
which changes often and would make a class-name-based scraper fragile.
This script instead just looks for that ID pattern anywhere in the raw
HTML, in the order it appears, and counts position from there. It's a
deliberately low-maintenance approach: Otto can redesign its result tiles
completely and this still works, as long as product URLs keep this shape.

Products tab of the tracking sheet, per Otto product:
    product_id: the ID from your listing's own URL, e.g. "S0ECP02L"

Caveat: pagination uses Otto's "?o=" offset parameter (confirmed from
observed search-result URLs), but the exact page size wasn't verified
against a live paginated request while building this — the OFFSET_STEP
below is a reasonable starting guess, not a confirmed value. If ranks look
consistently truncated (your product never found despite being on Otto),
try adjusting OFFSET_STEP, or check a page 2/3 URL manually to see the
real per-page count.

Requires (see README.md):
    BRIGHTDATA_API_KEY, BRIGHTDATA_ZONE
"""

import json
import os
import re
import sys
import urllib.parse
from datetime import date, datetime, timezone
from pathlib import Path

import bright_data
import config_loader
import history_store
import page_savings as ps
import requests

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "docs" / "data" / "ranks.json"

SEARCH_URL = "https://www.otto.de/suche/{query}/?o={offset}"


def search_url(query: str, offset: int) -> str:
    """Otto's first results page is the plain search address (what a shopper lands on); later pages add the offset."""
    return f"https://www.otto.de/suche/{query}/" if offset == 0 else SEARCH_URL.format(query=query, offset=offset)

OFFSET_STEP = 120  # otto.de shows 120 products per results page (stated by MarktRank, a tracker that reads the pages, Nov 2026; page 2 starts at position 121). The URL parameter o=<offset> is still a guess
MAX_PAGES = ps.env_int("OTTO_MAX_PAGES", 2, 1, 10)   # results pages read per keyword = Bright Data requests per keyword per day

# Matches the trailing product ID in an Otto product URL, e.g. the
# "S0ECP02L" in ".../p/some-slug-S0ECP02L/". IDs observed so far start
# with an uppercase letter followed by alphanumerics.
PRODUCT_ID_RE = re.compile(r"/p/[\w-]+-([A-Z][A-Za-z0-9]{4,14})/")


def id_matches(tile_id: str, target: str) -> bool:
    """
    Does a results tile belong to the product in your sheet? A tile links Otto's PRODUCT id (the code at the end of the
    product address, e.g. S02H50KY). The sheet may instead hold a VARIATION id: the product id plus a short ending for the
    colour or size (e.g. S02H50KYLF8 = S02H50KY + LF8). Both are accepted: an exact match, or a sheet id that starts with
    the tile's product id. All variations of a product share one tile, so they share one position.
    """
    return tile_id == target or (len(tile_id) >= 6 and len(target) > len(tile_id) and target.startswith(tile_id))


def position_of(ordered: list, target: str):
    """1-based position of the tile for `target` in an ordered list of tile ids, or None."""
    for i, tile_id in enumerate(ordered, 1):
        if id_matches(tile_id, target):
            return i
    return None


def extract_ordered_product_ids(html: str) -> list[str]:
    """Return product IDs in the order they first appear on the page."""
    seen = set()
    ordered = []
    for match in PRODUCT_ID_RE.finditer(html):
        pid = match.group(1)
        if pid not in seen:
            seen.add(pid)
            ordered.append(pid)
    return ordered


# One fetch per results page per run, shared by every product checked for the
# same keyword (a page costs a Bright Data request, so never fetch it twice).
_PAGE_CACHE = {}


_PAGE_ERRORS = {}


def _page_ids(url: str, country: str, first: bool = False) -> list[str]:
    return ps.fetch_ids(url, country, extract_ordered_product_ids, _PAGE_CACHE, _PAGE_ERRORS, first)


_SCANNED = {}   # (country, keyword) -> how many results were actually read today (never an assumed number)
# A page that holds well under a full page of tiles is a PARTIAL page: Otto shows only the first tiles in the page itself and
# loads the rest while you scroll. The next page's offset would then skip the unseen tiles, so reading on would give wrong
# positions. We stop there and report exactly how many results were read.
PARTIAL_PAGE_BELOW = 0.8


def find_rank(keyword: str, target_product_id: str, country: str):
    query = urllib.parse.quote(keyword)
    all_ids: list[str] = []
    for page in range(MAX_PAGES):
        offset = page * OFFSET_STEP
        url = search_url(query, offset)
        ids = _page_ids(url, country, first=(page == 0))
        if not ids:
            break
        all_ids.extend(ids)
        if position_of(all_ids, target_product_id):
            break
        if len(ids) < OFFSET_STEP * PARTIAL_PAGE_BELOW:
            break

    # De-dupe while preserving order, in case pages overlap
    seen = set()
    ordered = []
    for pid in all_ids:
        if pid not in seen:
            seen.add(pid)
            ordered.append(pid)

    _SCANNED[(country, keyword)] = len(ordered)
    return position_of(ordered, target_product_id)


def load_json(path: Path, default):
    if path.exists():
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    return default


def save_json(path: Path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def main():
    if os.environ.get("OTTO_LEGACY_TRACKER") != "1":
        print("otto: this step is retired. Otto is read by the 'Track Otto only' workflow (scripts/otto_unlocker_tracker.py), which tries every "
              "keyword many times and saves \"?\" for a keyword that stays blocked. This old tracker made ONE attempt per keyword, stopped after 5 "
              "failures and saved nothing for a failure. Set OTTO_LEGACY_TRACKER=1 to run it anyway.")
        return
    projects = config_loader.load_projects()
    history = history_store.load(DATA_PATH)
    today = date.today().isoformat()
    seen_today = {
        (r["project_id"], r["item_key"], r["keyword"])
        for r in history if r["date"] == today
    }

    # ONLY_NEW=1 (the hourly pick-up run): only check keywords that have never
    # been checked before, i.e. products/keywords added since the last run.
    only_new = os.environ.get("ONLY_NEW") == "1"
    known_any = {(r["project_id"], r["item_key"], r["keyword"]) for r in history}

    # Keywords where none of your products has been found in their last few checks are only re-checked weekly.
    dormant = ps.dormant_skip(history, "otto", today)
    skipped_dormant = set()
    counted, failed_in_a_row = set(), 0
    pages_before = len(_PAGE_CACHE)

    try:
        for project in projects:
            project_id = project["project_id"]
            project_name = project["project_name"]

            for item in project.get("items", []):
                if item.get("marketplace") != "otto":
                    continue

                item_key = item["item_key"]
                country = item.get("country", "DE")
                target_id = item.get("otto_product_id")
                if not target_id:
                    print(f"  ! skipping {item_key}: no otto_product_id set", file=sys.stderr)
                    continue

                for keyword in item.get("keywords", []):
                    if (project_id, item_key, keyword) in seen_today or (
                        only_new and (project_id, item_key, keyword) in known_any
                    ):
                        continue
                    if (country, keyword) in dormant:
                        skipped_dormant.add((country, keyword))
                        history.append({
                            "date": today, "checked_at": datetime.now(timezone.utc).isoformat(), "project_id": project_id,
                            "project_name": project_name, "item_key": item_key, "marketplace": "otto", "country": country,
                            "keyword": keyword, "rank": None, "item_id": target_id, "item_label": item.get("label"),
                            "item_sku": item.get("sku"), "title": None, "results_scanned": None,
                            "carried": True,    # not re-checked today: nothing of yours was found in its last checks
                        })
                        continue
                    try:
                        rank = find_rank(keyword, target_id, country)
                    except ps.ChallengeBlocked as e:
                        print(f"  !! Stopping otto: {e}", file=sys.stderr)
                        raise ps.StopRun()
                    except ps.PolicyRefused as e:
                        print(f"  !! Bright Data refuses otto for your account, so nothing was read or saved: {e}", file=sys.stderr)
                        raise ps.StopRun()
                    except (requests.RequestException, ps.EmptyPage) as e:
                        # a page that could not be read is NOT "not found": nothing is saved for this keyword today
                        if keyword not in counted:
                            print(f"  ! could not read results for '{keyword}': {e}", file=sys.stderr)
                            counted.add(keyword)
                            failed_in_a_row += 1
                            if failed_in_a_row >= ps.MAX_FAILED_KEYWORDS_IN_A_ROW:
                                raise ps.StopRun()
                        continue
                    failed_in_a_row = 0
                    counted.clear()

                    row = {
                        "date": today,
                        "checked_at": datetime.now(timezone.utc).isoformat(),
                        "project_id": project_id,
                        "project_name": project_name,
                        "item_key": item_key,
                        "marketplace": "otto",
                        "country": country,
                        "keyword": keyword,
                        "rank": rank,
                        "item_id": target_id,
                    "item_label": item.get("label"),
                    "item_sku": item.get("sku"),
                        "title": None,
                        "results_scanned": _SCANNED.get((country, keyword)),
                    }
                    history.append(row)
                    print(f"  [{project_name} / {item_key}] {keyword!r} -> rank {rank}")

    except ps.StopRun:
        print(f"  !! Stopping the otto run: it cannot continue (see the message above). "
              "Stopping here so a blocked marketplace cannot keep spending Bright Data credit.", file=sys.stderr)
    finally:
        history_store.save_and_report(DATA_PATH, history)
    partial = sorted({n for n in _SCANNED.values() if 0 < n < OFFSET_STEP * PARTIAL_PAGE_BELOW})
    if partial:
        print(f"otto: some pages held only {partial[0]}-{partial[-1]} results (Otto loads the rest while scrolling), so only those were read; ranks beyond them show as not found in the top N read.")
    print(f"otto: {len(_PAGE_CACHE) - pages_before} results page(s) requested, up to {MAX_PAGES} per keyword; "
          f"{len(skipped_dormant)} keyword(s) skipped as dormant (re-checked every {ps.env_int('DORMANT_RECHECK_DAYS', 7, 1, 60)} days).")


if __name__ == "__main__":
    main()
