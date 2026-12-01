"""
Otto lab: which TYPE of connection gets Otto's search results, and with which kind of client?

Why. Through Bright Data's Web Unlocker and Browser API, Otto's homepage opens but every search page is refused (0 of 94 attempts). MarktRank, a
rank tracker for otto.de, says in its own articles that it measures "through a German connection, without a login, without history", that pages are
read "the way a shopper's browser does, with pauses between requests", and that otto.de "treats German data-centre addresses differently from
connections out of a private household: sometimes with differing results, sometimes with blocks after a few searches". So the type of address (and
the behaviour: one clean session, homepage first, pauses) may be what decides. This lab tests exactly that, in the order a shopper would go:

    1. which network the exit address belongs to (country, provider, city), read from Bright Data's geo test page;
    2. Otto's homepage;     3. a short pause;     4. the search page, with the cookies of step 2 and the homepage as referer.

Routes (each only when its secret is set; the first is always tried):
    direct       the GitHub runner's own address (a data centre: the control)
    residential  BRIGHTDATA_PROXY_RESIDENTIAL   Bright Data residential zone (real households); "-country-de" and a new "-session-" are added for you
    mobile       BRIGHTDATA_PROXY_MOBILE        Bright Data mobile zone (same flags)
    isp          BRIGHTDATA_PROXY_ISP           Bright Data ISP zone (static household-registered addresses)
    datacenter   BRIGHTDATA_PROXY_DATACENTER    Bright Data datacenter zone (the other control)
    custom       LAB_PROXY_CUSTOM               any other proxy
  A proxy secret is  user:password@host:port  (or http://user:password@host:port); special characters in the password are fine.
Clients (each route is tried with each):
    requests     the plain Python client with browser-like headers
    chrome-tls   curl_cffi, which speaks TLS and HTTP/2 like Chrome does (needs pip install curl_cffi)
    browser      a real headless Chromium through the same proxy (LAB_BROWSER=1; needs playwright and its Chromium), pictures not loaded

It saves nothing and changes no data. Cost: a few MB per route (plain clients download the HTML only); the lab stops a route at LAB_MAX_MB (default 8)
and prints the bytes used with a price estimate. Proxy secrets are never printed.

Settings (environment): LAB_SKIP_DIRECT=1 leaves out the control run from the runner's own address; LAB_KEYWORD (default: the first Otto keyword of the sheet, else "anhänger hochplane"); LAB_SESSIONS = new sessions per route and
client (default 3; a rotating route gets a new address each time); LAB_BROWSER=1; LAB_MAX_MB; LAB_PRICE_GB (default 8, the list price per GB used
for the estimate); LAB_COUNTRY (default de); LAB_BASE and LAB_GEO_URL (for testing the lab itself).
"""

import json
import os
import random
import secrets
import sys
import time
import urllib.parse
from collections import Counter, OrderedDict

import requests

import config_loader
import otto_rank_tracker as classic
import otto_unlocker_tracker as ot
import page_savings as ps

BASE = (os.environ.get("LAB_BASE") or "https://www.otto.de").rstrip("/")
GEO_URL = os.environ.get("LAB_GEO_URL") or "https://geo.brdtest.com/mygeo.json"
DIRECT_GEO_URL = os.environ.get("LAB_DIRECT_GEO_URL") or "https://ipinfo.io/json"
CHROME_UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"
PAGE_HEADERS = {
    "User-Agent": CHROME_UA,
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
    "Accept-Language": "de-DE,de;q=0.9,en-US;q=0.8,en;q=0.7",
    "Accept-Encoding": "gzip, deflate",
    "Upgrade-Insecure-Requests": "1",
    "Sec-Fetch-Dest": "document", "Sec-Fetch-Mode": "navigate", "Sec-Fetch-Site": "none", "Sec-Fetch-User": "?1",
}
# route name, secret that holds its proxy, does Bright Data rotate it (so "-country-xx" and "-session-xx" are added)
ROUTES = [("direct", None, False), ("residential", "BRIGHTDATA_PROXY_RESIDENTIAL", True), ("mobile", "BRIGHTDATA_PROXY_MOBILE", True),
          ("isp", "BRIGHTDATA_PROXY_ISP", False), ("datacenter", "BRIGHTDATA_PROXY_DATACENTER", False), ("custom", "LAB_PROXY_CUSTOM", False)]


class Resp:
    def __init__(self, status, text, nbytes, cookies):
        self.status, self.text, self.nbytes, self.cookies = status, text or "", nbytes, cookies


# ---------- proxy secrets ----------
def parse_proxy(value: str):
    """'user:password@host:port' or 'http://user:password@host:port' (or just 'host:port' for a proxy that needs no login) -> (user, password, host, port).
    The password may contain any character: the LAST @ separates the login from the host."""
    v = (value or "").strip()
    if "://" in v:
        v = v.split("://", 1)[1]
    creds, _, hostport = v.rpartition("@")
    if not hostport:
        raise ValueError("a proxy secret must look like user:password@host:port")
    user, _, password = creds.partition(":")
    host, _, port = hostport.rpartition(":")
    if not host or not port.isdigit():
        raise ValueError("a proxy secret must look like user:password@host:port")
    return user, password, host, int(port)


def proxy_url(value: str, session: str, rotating: bool, country: str) -> str:
    user, password, host, port = parse_proxy(value)
    if rotating:
        if country and "-country-" not in user:
            user += f"-country-{country}"
        if "-session-" not in user:
            user += f"-session-{session}"
    q = lambda s: urllib.parse.quote(s, safe="")
    login = f"{q(user)}:{q(password)}@" if user or password else ""
    return f"http://{login}{host}:{port}"


# ---------- clients ----------
class RequestsClient:
    name = "requests"

    def __init__(self, proxy):
        self.s = requests.Session()
        self.s.headers.update(PAGE_HEADERS)
        if proxy:
            self.s.proxies = {"http": proxy, "https": proxy}

    def get(self, url, referer=None):
        h = {"Referer": referer, "Sec-Fetch-Site": "same-origin"} if referer else {}
        r = self.s.get(url, headers=h, timeout=60, allow_redirects=True)
        return Resp(r.status_code, r.text, len(r.content), sorted(c.name for c in self.s.cookies))

    def close(self):
        self.s.close()


class ChromeTlsClient:
    name = "chrome-tls"

    def __init__(self, proxy):
        from curl_cffi import requests as cr                       # optional: only when installed
        self.s = cr.Session(impersonate="chrome")
        self.s.headers.update({"Accept-Language": PAGE_HEADERS["Accept-Language"]})
        if proxy:
            self.s.proxies = {"http": proxy, "https": proxy}

    def get(self, url, referer=None):
        h = {"Referer": referer} if referer else {}
        r = self.s.get(url, headers=h, timeout=60, allow_redirects=True)
        try:
            names = sorted(self.s.cookies.keys())
        except Exception:
            names = []
        return Resp(r.status_code, r.text, len(r.content), names)

    def close(self):
        try:
            self.s.close()
        except Exception:
            pass


def curl_cffi_available() -> bool:
    try:
        import curl_cffi  # noqa: F401
        return True
    except Exception:
        return False


# ---------- what came back ----------
def classify(resp: Resp):
    t = resp.text
    if resp.status in (401, 402, 407):
        return "proxy or account problem", f"HTTP {resp.status}"
    msg = ps.refusal(t)
    if msg:
        return "refused by Bright Data", msg[:140]
    if ps.challenge(t):
        return "bot check", ""
    if ot._otto_error(t):
        return "Otto error page", ""
    ids = classic.extract_ordered_product_ids(t)
    if ids:
        return "real page", f"{len(ids)} product links"
    if not t.strip():
        return "empty answer", f"HTTP {resp.status}"
    return "other", f"HTTP {resp.status}, {len(t)} characters"


def where(route: str, proxy):
    """Which network does the exit address belong to? {'ip','country','asn','city'} (strings, may be empty)."""
    url = DIRECT_GEO_URL if route == "direct" else GEO_URL
    try:
        kw = {"proxies": {"http": proxy, "https": proxy}} if proxy else {}
        d = requests.get(url, timeout=45, headers={"Accept": "application/json"}, **kw).json()
        asn = d.get("asn")
        org = asn.get("org_name") if isinstance(asn, dict) else (d.get("org") or "")
        return {"ip": str(d.get("ip") or ""), "country": str(d.get("country") or "").upper(), "asn": str(org or ""), "city": str((d.get("geo") or {}).get("city") or d.get("city") or "")}
    except Exception as e:
        return {"ip": "", "country": "", "asn": "", "city": "", "error": type(e).__name__}


def http_session(make_client, route, proxy, keyword, pause):
    """One shopper-like session over a plain HTTP client: homepage, pause, search (same cookies, homepage as referer)."""
    c = make_client(proxy)
    out = []
    try:
        r1 = c.get(BASE + "/")
        kind, detail = classify(r1)
        out.append({"step": "homepage", "kind": kind, "detail": detail, "bytes": r1.nbytes, "status": r1.status, "cookies": r1.cookies})
        time.sleep(random.uniform(*pause))
        r2 = c.get(BASE + "/suche/" + urllib.parse.quote(keyword) + "/", referer=BASE + "/")
        kind, detail = classify(r2)
        out.append({"step": "search", "kind": kind, "detail": detail, "bytes": r2.nbytes, "status": r2.status, "cookies": r2.cookies})
    except Exception as e:
        out.append({"step": "search" if out else "homepage", "kind": "connection error", "detail": f"{type(e).__name__}: {str(e)[:100]}", "bytes": 0, "status": 0, "cookies": []})
    finally:
        c.close()
    return out


def browser_session(proxy_value_url, keyword, pause):
    """One session in a real headless Chromium (optionally through the proxy): homepage, pause, the keyword typed into Otto's own search box."""
    from playwright.sync_api import sync_playwright
    out = []
    counter = {"bytes": 0}
    with sync_playwright() as pw:
        launch = {"headless": True, "args": ["--disable-blink-features=AutomationControlled"]}
        if os.environ.get("LAB_CHROMIUM_PATH"):
            launch["executable_path"] = os.environ["LAB_CHROMIUM_PATH"]
        if proxy_value_url:
            u = urllib.parse.urlsplit(proxy_value_url)
            launch["proxy"] = {"server": f"http://{u.hostname}:{u.port}", "username": urllib.parse.unquote(u.username or ""), "password": urllib.parse.unquote(u.password or "")}
        browser = pw.chromium.launch(**launch)
        try:
            ctx = browser.new_context(locale="de-DE", timezone_id="Europe/Berlin", viewport={"width": 1366, "height": 768}, user_agent=CHROME_UA)
            ctx.add_init_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined});")

            def route_handler(route):
                if route.request.resource_type in ("image", "media", "font"):
                    route.abort()
                else:
                    route.continue_()

            ctx.route("**/*", route_handler)
            page = ctx.new_page()
            page.on("response", lambda r: counter.__setitem__("bytes", counter["bytes"] + int(r.headers.get("content-length", "0") or 0)))

            def snap(step):
                html = page.content()
                kind, detail = classify(Resp(200, html, len(html.encode("utf-8")), []))
                if step == "search" and "/suche/" not in page.url:
                    kind, detail = "no search happened", f"still on {page.url[:60]}"
                out.append({"step": step, "kind": kind, "detail": detail, "bytes": counter["bytes"], "status": 200, "cookies": []})

            page.goto(BASE + "/", wait_until="domcontentloaded", timeout=60000)
            page.wait_for_timeout(2500)
            snap("homepage")
            time.sleep(random.uniform(*pause))
            box = page.locator('input[role="searchbox"], input[type="search"], input[name="q"]').first
            box.click(timeout=15000)
            box.fill(keyword)
            box.press("Enter")
            try:
                page.wait_for_url("**/suche/**", timeout=30000)
            except Exception:
                pass
            page.wait_for_timeout(6000)
            snap("search")
        except Exception as e:
            out.append({"step": "search" if out else "homepage", "kind": "browser error", "detail": f"{type(e).__name__}: {str(e)[:100]}", "bytes": counter["bytes"], "status": 0, "cookies": []})
        finally:
            browser.close()
    return out


# ---------- the lab ----------
def pick_keyword() -> str:
    kw = (os.environ.get("LAB_KEYWORD") or "").strip()
    if kw:
        return kw
    try:
        for project in config_loader.load_projects():
            for item in project.get("items", []):
                if item.get("marketplace") == "otto" and item.get("keywords"):
                    return item["keywords"][0]
    except Exception:
        pass
    return "anhänger hochplane"


def skip_direct() -> bool:
    return (os.environ.get("LAB_SKIP_DIRECT") or "").strip().lower() in ("1", "true", "yes", "on")


def run_lab(keyword, sessions, use_browser, max_mb, country, pause):
    """Returns (rows, geo_notes): rows[(route, client)] = counters."""
    rows = OrderedDict()
    clients = [("requests", RequestsClient)]
    if curl_cffi_available():
        clients.append(("chrome-tls", ChromeTlsClient))
    for route, secret_name, rotating in ROUTES:
        value = os.environ.get(secret_name, "").strip() if secret_name else ""
        if secret_name and not value:
            continue
        if route == "direct" and skip_direct():
            continue
        spent = 0
        for cname, cls in clients + ([("browser", None)] if use_browser else []):
            row = rows.setdefault((route, cname), {"sessions": 0, "home_ok": 0, "search_ok": 0, "search_kinds": Counter(), "home_kinds": Counter(), "ips": [], "asns": Counter(), "countries": Counter(), "bytes": 0, "errors": Counter()})
            for i in range(sessions):
                if spent > max_mb * 1_000_000:
                    row["errors"]["stopped at the byte limit"] += 1
                    break
                token = secrets.token_hex(4)
                try:
                    purl = proxy_url(value, token, rotating, country) if value else None
                except ValueError as e:
                    row["errors"][str(e)] += 1
                    break
                g = where(route, purl)
                if g.get("ip") and g["ip"] not in row["ips"]:
                    row["ips"].append(g["ip"])
                if g.get("asn"):
                    row["asns"][g["asn"]] += 1
                if g.get("country"):
                    row["countries"][g["country"]] += 1
                steps = browser_session(purl, keyword, pause) if cname == "browser" else http_session(cls, route, purl, keyword, pause)
                row["sessions"] += 1
                for st in steps:
                    row["bytes"] += st["bytes"] if cname != "browser" else 0
                    spent += st["bytes"] if cname != "browser" else 0
                    if st["step"] == "homepage":
                        row["home_kinds"][st["kind"]] += 1
                        row["home_ok"] += st["kind"] == "real page"
                    else:
                        row["search_kinds"][st["kind"]] += 1
                        row["search_ok"] += st["kind"] == "real page"
                if cname == "browser" and steps:                 # the browser reports its running total: this session's traffic is the last figure
                    row["bytes"] += steps[-1]["bytes"]
                    spent += steps[-1]["bytes"]
                if i < sessions - 1:
                    time.sleep(random.uniform(3, 6))
    return rows


def summarize(rows, price_gb):
    lines, table = [], []
    for (route, client), r in rows.items():
        net = ", ".join(f"{a} x{n}" for a, n in r["asns"].most_common(3)) or "unknown"
        ctry = "/".join(r["countries"]) or "?"
        sk = ", ".join(f"{n}x {k}" for k, n in r["search_kinds"].most_common()) or "-"
        hk = ", ".join(f"{n}x {k}" for k, n in r["home_kinds"].most_common()) or "-"
        mb = r["bytes"] / 1_000_000
        est = mb * 1.15 / 1000 * price_gb
        err = ("; " + "; ".join(r["errors"])) if r["errors"] else ""
        lines.append(f"  {route:12} {client:11} sessions {r['sessions']:2} | homepage {r['home_ok']}/{r['sessions']} | SEARCH {r['search_ok']}/{r['sessions']} | exit {ctry}: {net} | {mb:5.2f} MB (about {est:.3f} USD at {price_gb:g} per GB)")
        lines.append(f"{'':26}homepage: {hk} | search: {sk}{err}")
        table.append((route, client, f"{r['home_ok']}/{r['sessions']}", f"{r['search_ok']}/{r['sessions']}", f"{ctry}: {net}", f"{mb:.2f}", sk))
    winners = sorted(((r["search_ok"] / r["sessions"], route, client) for (route, client), r in rows.items() if r["sessions"] and r["search_ok"]), reverse=True)
    home_any = any(r["home_ok"] for r in rows.values())
    kyc = any("refused by Bright Data" in r["search_kinds"] or "refused by Bright Data" in r["home_kinds"] for r in rows.values())
    if winners:
        rate, route, client = winners[0]
        others = ", ".join(f"{rt}/{cl}" for _, rt, cl in winners[1:4])
        verdict = (f"A real Otto search page was reached: best is route '{route}' with client '{client}' ({rate:.0%} of its sessions)"
                   + (f"; also: {others}" if others else "") + ". Next step: build the tracker on that route (one clean session per keyword group, homepage first, pauses), and compare its cost per page with the estimate above.")
        direct_ok = any(r["search_ok"] for (rt, _), r in rows.items() if rt in ("direct", "datacenter"))
        if not direct_ok and any(rt in ("residential", "isp", "mobile") for _, rt, _ in winners):
            verdict += " The data-centre routes did not get through while household-type routes did: the type of address matters, as MarktRank describes."
    elif kyc:
        verdict = "Bright Data refused a route (see the lines above). If it names 'kyc', complete Bright Data's verification at brightdata.com/cp/kyc and run the lab again."
    elif home_any:
        verdict = ("No route and no client got a real search page, although the homepage opened. So neither the type of address nor the plain/Chrome/browser client changed the "
                   "outcome in this run: Otto's search is protected beyond what these routes can pass. Remaining options: Bright Data's Scraper Studio (workflow 'Otto via Scraper Studio'), "
                   "a vendor with its own Otto know-how, or MarktRank.")
    else:
        verdict = "Not even the homepage opened on any route: check the proxy secrets, the zones and their usage limits."
    return lines, table, verdict


def main():
    keyword = pick_keyword()
    sessions = ps.env_int("LAB_SESSIONS", 3, 1, 10)
    max_mb = ps.env_int("LAB_MAX_MB", 8, 1, 100)
    use_browser = (os.environ.get("LAB_BROWSER") or "").strip().lower() in ("1", "true", "yes", "on")
    country = (os.environ.get("LAB_COUNTRY") or "de").strip().lower()
    price_gb = float(os.environ.get("LAB_PRICE_GB") or 8)
    configured = [r for r, s, _ in ROUTES if (not s and not skip_direct()) or (s and os.environ.get(s, "").strip())]
    print(f"Otto lab: keyword {keyword!r}; routes {configured}; clients requests{', chrome-tls' if curl_cffi_available() else ' (curl_cffi is not installed: no chrome-tls)'}"
          f"{', browser' if use_browser else ''}; {sessions} session(s) each; country {country}.")
    for route, secret_name, _ in ROUTES:
        if secret_name and os.environ.get(secret_name, "").strip():
            try:
                _, _, host, port = parse_proxy(os.environ[secret_name])
                print(f"  {route}: proxy {host}:{port} (credentials not shown)")
            except ValueError as e:
                print(f"  !! {route}: {e}", file=sys.stderr)
    rows = run_lab(keyword, sessions, use_browser, max_mb, country, (3.0, 6.0))
    lines, table, verdict = summarize(rows, price_gb)
    print("\nWhat came back (a real page = Otto's results with product links):")
    print("\n".join(lines))
    print(f"\nVerdict: {verdict}")
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        try:
            with open(summary, "a", encoding="utf-8") as f:
                f.write(f"### Otto lab, {keyword!r}\n\n| route | client | homepage | search | exit address (provider) | MB | search answers |\n|---|---|--:|--:|---|--:|---|\n"
                        + "".join(f"| {a} | {b} | {c} | {d} | {e} | {g} | {h} |\n" for a, b, c, d, e, g, h in table)
                        + f"\n**{verdict.replace('$', 'USD ')}**\n")
        except OSError:
            pass


if __name__ == "__main__":
    main()
