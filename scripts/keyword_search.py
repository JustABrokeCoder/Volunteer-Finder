"""Weekly keyword search, free and with no API key.

For every holiday in index.html's HOLIDAYS list that is coming up in the
next 120 days, searches Google News and Bing News (both offer free RSS
search feeds) for "<keyword> volunteer Houston". Also reads any Google
Alerts RSS feeds listed in scripts/alert-feeds.txt. Writes
keyword-finds.json, which the Keyword search tab shows as "Found this week".
If nothing can be reached, the existing file is kept.
"""
import datetime, email.utils, html, json, re, sys, time, urllib.parse, urllib.request
import xml.etree.ElementTree as ET

OUT = "keyword-finds.json"
FEEDS_FILE = "scripts/alert-feeds.txt"
DAYS_AHEAD, PER_GROUP, MAX_AGE_DAYS = 120, 10, 120
UA = "Mozilla/5.0 (compatible; volunteer-finder-weekly/1.0)"
ATOM = "{http://www.w3.org/2005/Atom}"
AREA = ("houston", "galveston", "katy", "sugar land", "pearland", "cypress", "the woodlands", "spring, tx",
        "humble", "baytown", "pasadena", "kingwood", "conroe", "league city", "friendswood", "tomball",
        "missouri city", "fort bend", "harris county", "clear lake", "bellaire", "richmond", "rosenberg", "khou",
        "abc13", "click2houston", "kprc", "fox 26", "cw39", "community impact")
JUNK = ("obituary", "obituaries", "funeral", "dignity memorial", "legacy.com",
        # crime and politics stories that happen to mention a keyword
        "fbi", "raid", "arrest", "police", "shooting", "killed", "lawsuit", "campaign trail", "election", "indicted")


def relevant(item, kw):
    """News feeds return lots of noise. Keep items about the Houston area that
    mention the keyword or volunteering in the headline."""
    t = item["title"].lower()
    if any(j in t or j in item["source"].lower() for j in JUNK):
        return False
    words = [w for w in re.findall(r"[a-z']+", kw.lower()) if len(w) > 3]
    kw_ok = any(w in t for w in words) or "volunt" in t
    area_ok = any(a in (t + " " + item["source"].lower()) for a in AREA)
    return kw_ok and area_ok


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()


def clean(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", s or ""))).strip()


def holidays(today):
    """Read the HOLIDAYS list from index.html so there's only one list to edit."""
    src = open("index.html", encoding="utf-8").read()
    block = src[src.index("const HOLIDAYS = ["):]
    block = block[:block.index("\n];")]
    out = []
    for line in block.splitlines():
        m = re.search(r'name:"([^"]+)"', line)
        if not m:
            continue
        kws = re.findall(r'"([^"]+)"', re.search(r"kws:\[([^\]]*)\]", line).group(1))
        on = re.search(r'on:"(\d\d-\d\d)"', line)
        if on:
            d = datetime.date.fromisoformat(f"{today.year}-{on.group(1)}")
            if d < today:
                d = d.replace(year=today.year + 1)
        else:
            ds = sorted(datetime.date.fromisoformat(x) for x in re.findall(r'"(\d{4}-\d\d-\d\d)"', line))
            ds = [x for x in ds if x >= today]
            if not ds:
                continue
            d = ds[0]
        out.append({"name": html.unescape(m.group(1)), "date": d, "kws": kws})
    return out


def always():
    """Groups in index.html's ALWAYS list are searched every week, whatever the date."""
    src = open("index.html", encoding="utf-8").read()
    block = src[src.index("const ALWAYS = ["):]
    block = block[:block.index("\n];")]
    out = []
    for line in block.splitlines():
        m = re.search(r'name:"([^"]+)"', line)
        k = re.search(r"kws:\[([^\]]*)\]", line)
        if m and k:
            out.append({"name": html.unescape(m.group(1)), "date": None, "kws": re.findall(r'"([^"]+)"', k.group(1))})
    return out


def parse_date(s):
    try:
        return email.utils.parsedate_to_datetime(s).date()
    except Exception:
        try:
            return datetime.date.fromisoformat((s or "")[:10])
        except Exception:
            return None


def real_url(link):
    """Google Alerts and Bing wrap the real link in a redirect; unwrap it."""
    q = urllib.parse.parse_qs(urllib.parse.urlparse(link).query)
    for key in ("url", "q"):
        if key in q and q[key][0].startswith("http"):
            return q[key][0]
    return link


def rss_items(xml_bytes, default_source):
    root = ET.fromstring(xml_bytes)
    items = []
    for it in root.iter("item"):
        src = it.find("source")
        items.append({
            "title": clean(it.findtext("title")),
            "url": real_url(it.findtext("link") or ""),
            "source": clean(src.text) if src is not None and src.text else default_source,
            "published": parse_date(it.findtext("pubDate")),
        })
    for e in root.iter(ATOM + "entry"):  # Google Alerts feeds are Atom
        link = e.find(ATOM + "link")
        items.append({
            "title": clean(e.findtext(ATOM + "title")),
            "url": real_url(link.get("href") if link is not None else ""),
            "source": default_source,
            "published": parse_date(e.findtext(ATOM + "published") or e.findtext(ATOM + "updated")),
            "snippet": clean(e.findtext(ATOM + "content"))[:220],
        })
    return [i for i in items if i["title"] and i["url"].startswith("http")]


def search(kw):
    q = f'{kw} volunteer Houston'
    urls = [
        ("Google News", "https://news.google.com/rss/search?" + urllib.parse.urlencode(
            {"q": q + " when:60d", "hl": "en-US", "gl": "US", "ceid": "US:en"})),
        ("Bing News", "https://www.bing.com/news/search?" + urllib.parse.urlencode({"q": q, "format": "rss"})),
    ]
    found, ok = [], False
    for name, url in urls:
        try:
            found += [i for i in rss_items(fetch(url), name) if relevant(i, kw)]
            ok = True
        except Exception as e:
            print(f"  {name} failed for {kw!r}: {e}")
        time.sleep(1.5)
    return found, ok


def keep(items, today, seen):
    out = []
    for i in sorted(items, key=lambda x: x["published"] or datetime.date.min, reverse=True):
        key = i["url"].split("?")[0].rstrip("/").lower()
        tkey = i["title"].lower()[:60]
        if key in seen or tkey in seen:
            continue
        if i["published"] and (today - i["published"]).days > MAX_AGE_DAYS:
            continue
        seen.update((key, tkey))
        out.append({**i, "published": i["published"].isoformat() if i["published"] else None})
    return out


def main():
    today = datetime.date.today()
    seen, groups, any_ok = set(), [], False
    for h in always() + holidays(today):
        if h["date"] and (h["date"] - today).days > DAYS_AHEAD:
            continue
        print(f"{h['name']} ({h['date'] or 'weekly'})")
        items = []
        for kw in h["kws"]:
            got, ok = search(kw)
            items += got
            any_ok = any_ok or ok
        kept = keep(items, today, seen)[:PER_GROUP]
        print(f"  kept {len(kept)}")
        groups.append({"name": h["name"], "date": h["date"].isoformat() if h["date"] else None, "items": kept})

    alerts = []
    try:
        feeds = [l.strip() for l in open(FEEDS_FILE) if l.strip().startswith("http")]
    except FileNotFoundError:
        feeds = []
    for url in feeds:
        try:
            alerts += rss_items(fetch(url), "Google Alerts")
            any_ok = True
        except Exception as e:
            print(f"Alert feed failed: {url[:80]}: {e}")
    alerts = keep(alerts, today, seen)[:40]

    if not any_ok:
        print(f"WARNING: no feed could be reached. Keeping the existing {OUT}.")
        return 0
    with open(OUT, "w") as f:
        json.dump({"updated": today.isoformat(), "groups": groups, "alerts": alerts}, f, indent=1)
    print(f"Saved {sum(len(g['items']) for g in groups)} news finds and {len(alerts)} alert finds to {OUT}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
