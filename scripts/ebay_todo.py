"""
Which eBay website keywords have NO reading yet today (UTC)?  Makes no request, so it costs nothing.

Same rule as the tracker (ebay_web_tracker.py): a (project, product, keyword) with a website reading dated today is done; the rest is
what a run would read. Writes todo=N (pages to request) to $GITHUB_OUTPUT and a table to $GITHUB_STEP_SUMMARY, so the workflow can stop
here when nothing is missing.
"""

import os
from collections import OrderedDict
from datetime import date

import config_loader
import history_store



def main():
    import ebay_web_tracker as tr
    projects = config_loader.load_projects()
    history = history_store.load(tr.DATA_PATH)
    today = date.today().isoformat()
    seen = {(r["project_id"], r["item_key"], r["keyword"]) for r in history if r["date"] == today and r.get("source") == "web"}
    missing, pages, per = 0, set(), OrderedDict()
    total = 0
    for p in projects:
        for item in p.get("items", []):
            if item.get("marketplace") != "ebay" or item.get("source") != "web" or not item.get("ebay_item_id"):
                continue
            for kw in item.get("keywords", []):
                total += 1
                if (p["project_id"], item["item_key"], kw) in seen:
                    continue
                missing += 1
                pages.add((kw, item.get("country", "DE")))
                per[p["project_name"]] = per.get(p["project_name"], 0) + 1
    print(f"eBay website, {today} (UTC): {total - missing} of {total} product/keyword pairs already read today; "
          f"{missing} missing = {len(pages)} page request(s) (one per keyword, shared by its products).")
    for name, n in per.items():
        print(f"  {name}: {n} missing")
    out = os.environ.get("GITHUB_OUTPUT")
    if out:
        with open(out, "a", encoding="utf-8") as f:
            f.write(f"todo={len(pages)}\nmissing={missing}\n")
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as f:
            f.write(f"### eBay website, {today} (UTC)\n\n| | |\n|---|--:|\n| already read today | {total - missing} |\n"
                    f"| missing (to read now) | {missing} |\n| page requests needed | {len(pages)} |\n")
            for name, n in per.items():
                f.write(f"\n- {name}: {n}")


if __name__ == "__main__":
    main()
