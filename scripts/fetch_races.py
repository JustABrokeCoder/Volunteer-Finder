"""Weekly search of RunSignup for upcoming Houston-area races.

Writes auto-events.json, which index.html loads and shows as
"found automatically" listings. If RunSignup can't be reached, the
existing file is kept, so the site never loses its listings.

Optional: set RUNSIGNUP_API_KEY and RUNSIGNUP_API_SECRET as repository
secrets if RunSignup ever requires a key.
"""
import json, os, sys, time, datetime, urllib.parse, urllib.request

OUT = "auto-events.json"
CACHE = "scripts/geocache.json"
ZIP, RADIUS_MILES, DAYS_AHEAD = "77002", 40, 120
UA = "volunteer-finder-weekly/1.0 (github.com/JustABrokeCoder/Volunteer-Finder)"
ENDPOINTS = ["https://runsignup.com/Rest/races", "https://api.runsignup.com/rest/races"]


def get_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8"))


def parse_date(s):
    for fmt in ("%m/%d/%Y", "%Y-%m-%d", "%m/%d/%Y %H:%M"):
        try:
            return datetime.datetime.strptime(str(s).strip(), fmt).date()
        except ValueError:
            pass
    return None


def fetch_races():
    today = datetime.date.today()
    params = {
        "format": "json", "zipcode": ZIP, "radius": RADIUS_MILES,
        "start_date": today.isoformat(),
        "end_date": (today + datetime.timedelta(days=DAYS_AHEAD)).isoformat(),
        "results_per_page": 500, "page": 1, "events": "F",
    }
    if os.environ.get("RUNSIGNUP_API_KEY"):
        params["api_key"] = os.environ["RUNSIGNUP_API_KEY"]
        params["api_secret"] = os.environ.get("RUNSIGNUP_API_SECRET", "")
    last_err = None
    for base in ENDPOINTS:
        try:
            data = get_json(base + "?" + urllib.parse.urlencode(params))
            if isinstance(data, dict) and "races" in data:
                return data["races"]
            last_err = f"unexpected response from {base}: {str(data)[:300]}"
        except Exception as e:  # network or HTTP error
            last_err = f"{base}: {e}"
    raise RuntimeError(last_err)


def load(path, default):
    try:
        with open(path) as f:
            return json.load(f)
    except Exception:
        return default


def geocode(address, cache, budget):
    if address in cache:
        return cache[address]
    if budget[0] <= 0:
        return None
    budget[0] -= 1
    time.sleep(1.1)  # OpenStreetMap asks for at most 1 request per second
    url = "https://nominatim.openstreetmap.org/search?" + urllib.parse.urlencode(
        {"format": "json", "limit": 1, "countrycodes": "us", "q": address})
    try:
        res = get_json(url)
        cache[address] = [float(res[0]["lat"]), float(res[0]["lon"])] if res else None
    except Exception:
        return None
    return cache[address]


def main():
    try:
        raw = fetch_races()
    except Exception as e:
        print(f"WARNING: could not search RunSignup ({e}). Keeping the existing {OUT}.")
        return 0
    cache = load(CACHE, {})
    budget = [40]
    races = []
    for item in raw:
        r = item.get("race", item) if isinstance(item, dict) else {}
        d = parse_date(r.get("next_date") or r.get("start_date") or "")
        url = r.get("url") or ""
        if not d or not url:
            continue
        addr = r.get("address") or {}
        city = addr.get("city") or ""
        street_parts = [addr.get("street"), city, addr.get("state"), addr.get("zipcode")]
        address = ", ".join(p for p in street_parts if p)
        entry = {
            "id": str(r.get("race_id") or url),
            "name": (r.get("name") or "Race").strip(),
            "date": d.isoformat(),
            "dateLabel": d.strftime("%a, %b %-d, %Y"),
            "city": city,
            "url": url,
            "slug": url.rstrip("/").rsplit("/", 1)[-1],
            "volunteerUrl": url.replace("/Race/", "/Race/Volunteer/", 1),
        }
        if addr.get("street") and address:
            ll = geocode(address, cache, budget)
            if ll:
                entry.update(address=address, lat=ll[0], lng=ll[1])
        races.append(entry)
    races.sort(key=lambda x: x["date"])
    out = {"updated": datetime.date.today().isoformat(), "source": "RunSignup", "races": races}
    with open(OUT, "w") as f:
        json.dump(out, f, indent=1)
    with open(CACHE, "w") as f:
        json.dump(cache, f, indent=1)
    print(f"Saved {len(races)} races to {OUT}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
