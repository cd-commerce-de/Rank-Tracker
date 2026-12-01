"""
Reads what a Bright Data Scraper Studio scraper returned for an Otto search page and answers: is it a REAL results page, and where are our products?

  python scripts/otto_studio_report.py keyword [keyword]        prints the keyword to use (blank = the first Otto keyword of the sheet)
  python scripts/otto_studio_report.py url [keyword]            prints Otto's search address for the keyword (same rule)
  python scripts/otto_studio_report.py report run.json [keyword]  reads the scraper's output file

The scraper is built by Bright Data's AI from a description (workflow "Otto via Scraper Studio"), so the exact shape of its output is not known in advance.
This reader therefore accepts any JSON: it looks everywhere for rows that carry a product_id or a product_url, takes the Otto product ID from the
product_id field or from the end of the product address (the same rule the trackers use), keeps their order (or their "position" field when every row has
one), and reports sponsored cards and any "error" text the scraper returned. Nothing is saved or committed.
"""

import contextlib
import json
import os
import re
import sys
import urllib.parse

import config_loader
import otto_rank_tracker as classic

ID_OK = re.compile(r"^[A-Z][A-Za-z0-9]{4,14}$")
REAL_PAGE_AT_LEAST = 20        # a results page has up to 120 cards; fewer than this means a partial, blocked or error page


def search_address(keyword: str) -> str:
    return classic.search_url(urllib.parse.quote(keyword.strip()), 0)


def first_otto_keyword() -> str:
    try:
        with contextlib.redirect_stdout(sys.stderr):          # the sheet loader prints progress lines: they must never end up in the keyword
            projects = config_loader.load_projects()
        for project in projects:
            for item in project.get("items", []):
                if item.get("marketplace") == "otto" and item.get("keywords"):
                    return item["keywords"][0]
    except Exception:
        pass
    return "anhänger hochplane"


def walk(node):
    """Every dict found anywhere in the JSON."""
    if isinstance(node, dict):
        yield node
        for v in node.values():
            yield from walk(v)
    elif isinstance(node, list):
        for v in node:
            yield from walk(v)


def truthy(v) -> bool:
    return v is True or str(v).strip().lower() in ("true", "yes", "1", "ja")


def product_id_of(row: dict):
    pid = str(row.get("product_id") or "").strip()
    if ID_OK.match(pid):
        return pid
    for key in ("product_url", "url", "link", "href"):
        m = classic.PRODUCT_ID_RE.search(str(row.get(key) or ""))
        if m:
            return m.group(1)
    return None


def read_run(data):
    """-> dict(ids=[ordered product ids], sponsored=int, cards=int, errors=[str])"""
    rows = [d for d in walk(data) if any(k in d for k in ("product_id", "product_url"))]
    errors, seen = [], set()
    for d in walk(data):
        e = d.get("error")
        if isinstance(e, str) and e.strip() and e.strip() not in seen:
            seen.add(e.strip())
            errors.append(e.strip()[:200])
    positions = [r.get("position") for r in rows]
    if rows and all(isinstance(p, (int, float)) or (isinstance(p, str) and p.strip().isdigit()) for p in positions):
        order = sorted(range(len(rows)), key=lambda k: (int(float(positions[k])), k))      # the scraper's own position field wins over document order
        rows = [rows[k] for k in order]
    ids, sponsored = [], 0
    for r in rows:
        pid = product_id_of(r)
        if truthy(r.get("is_sponsored")):
            sponsored += 1
        if pid and pid not in ids:
            ids.append(pid)
    return {"ids": ids, "sponsored": sponsored, "cards": len(rows), "errors": errors}


def our_otto_items(keyword: str):
    out = []
    try:
        with contextlib.redirect_stdout(sys.stderr):
            projects = config_loader.load_projects()
    except Exception:
        return out
    for project in projects:
        for item in project.get("items", []):
            if item.get("marketplace") != "otto":
                continue
            pid = item.get("otto_product_id") or item.get("product_id") or ""
            has_kw = keyword.strip().lower() in {k.strip().lower() for k in item.get("keywords", [])}
            out.append((project.get("project_name", ""), item.get("sku") or item.get("item_key", ""), pid, has_kw))
    return out


def report(path: str, keyword: str):
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    r = read_run(data)
    n = len(r["ids"])
    print(f"Scraper Studio output for the Otto search {keyword!r}: {r['cards']} card rows, {n} different product IDs, {r['sponsored']} marked as ads.")
    if n:
        print("  first IDs in page order: " + ", ".join(r["ids"][:8]))
    if r["errors"]:
        print("  the scraper reported: " + " | ".join(r["errors"][:3]))
    items = our_otto_items(keyword)
    shown = [i for i in items if i[3]] or items
    lines = []
    for project, sku, pid, has_kw in shown:
        pos = classic.position_of(r["ids"], pid) if (pid and n) else None
        lines.append(f"  {project} / {sku} ({pid}): " + (f"position {pos}" if pos else (f"not among the {n} cards" if n else "no cards to look in")) + ("" if has_kw else "  [this keyword is not in the sheet for this product]"))
    if lines:
        print("Our Otto products in that list:\n" + "\n".join(lines))
    if n >= REAL_PAGE_AT_LEAST and not r["errors"]:
        verdict = f"REAL RESULTS: {n} products in page order. Scraper Studio got through Otto's search. Next: build the daily Otto run on this collector (pay per delivered page, failures free)."
    elif n >= REAL_PAGE_AT_LEAST:
        verdict = f"RESULTS with a warning: {n} products, but the scraper also reported an error text (above). Check that the list is a real page before relying on it."
    elif n:
        verdict = f"PARTIAL: only {n} products (a full page has up to 120). Probably a blocked or lazily loaded page: describe the page better to the AI (heal the scraper) or compare with the page in a browser."
    else:
        verdict = "NO RESULTS: the scraper returned no product cards" + (f" ({r['errors'][0]})" if r["errors"] else "") + ". Otto's bot protection probably stopped it, as it did the Web Unlocker."
    print(f"\nVerdict: {verdict}")
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        try:
            with open(summary, "a", encoding="utf-8") as f:
                f.write(f"### Otto via Scraper Studio, {keyword!r}\n\n{r['cards']} card rows, {n} product IDs, {r['sponsored']} ads.\n\n" + ("\n".join(lines).replace("  ", "- ") + "\n\n" if lines else "") + f"**{verdict.replace('$', 'USD ')}**\n")
        except OSError:
            pass
    return verdict


def main(argv):
    if len(argv) >= 2 and argv[1] == "keyword":
        print(argv[2].strip() if len(argv) > 2 and argv[2].strip() else first_otto_keyword())
        return 0
    if len(argv) >= 2 and argv[1] == "url":
        print(search_address(argv[2] if len(argv) > 2 and argv[2].strip() else first_otto_keyword()))
        return 0
    if len(argv) >= 3 and argv[1] == "report":
        report(argv[2], argv[3] if len(argv) > 3 and argv[3].strip() else first_otto_keyword())
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
