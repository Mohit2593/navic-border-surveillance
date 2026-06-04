"""
Connectivity check for India Border Drone Coverage analysis data sources.
Run: python3 check_sources.py
"""

import urllib.request
import urllib.error
import urllib.parse
import ssl

# macOS Python 3.9 ships without default CA certs installed.
# We skip SSL verification only for ideaForge (their cert hostname mismatch).
UNVERIFIED_CTX = ssl._create_unverified_context()

# Nominatim requires a descriptive User-Agent per their usage policy.
NOMINATIM_UA = "navic-border-research/1.0 (github.com/mohitaga/navic-border-india)"
DEFAULT_UA = "Mozilla/5.0 (research project)"

SOURCES = [
    {
        "name": "Natural Earth — India border (10m)",
        "url": "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_10m_admin_0_countries.geojson",
        "note": "Full border GeoJSON — download once, filter for India",
    },
    {
        "name": "GADM India Level-0 GeoJSON",
        "url": "https://geodata.ucdavis.edu/gadm/gadm4.1/json/gadm41_IND_0.json",
        "note": "India country boundary polygon",
    },
    {
        "name": "Geofabrik OSM — India (download index)",
        "url": "https://download.geofabrik.de/asia/india.html",
        "note": "Road network PBF — use region extracts to avoid 700MB full download",
    },
    {
        "name": "CGIAR SRTM 5x5 tile (India NW sample)",
        "url": "https://srtm.csi.cgiar.org/wp-content/uploads/files/srtm_5x5/TIFF/srtm_57_07.zip",
        "note": "Free SRTM 90m elevation tiles, no auth needed",
    },
    {
        "name": "USGS EarthExplorer (SRTM 30m portal)",
        "url": "https://earthexplorer.usgs.gov/",
        "note": "Higher-res SRTM 30m — requires free USGS account for bulk download",
    },
    {
        "name": "ideaForge — SWITCH UAV product page",
        "url": "https://ideaforge.co.in/",
        "ssl_skip": True,
        "note": "Drone specs — SSL cert hostname mismatch on their end, skipping verify",
    },
    {
        "name": "Skylark Drones — product page",
        "url": "https://www.skylarkdrones.com/",
        "note": "Drone specs reference for Orca UAV",
    },
    {
        "name": "OSM Nominatim — geocoding (Wagah border test)",
        "url": "https://nominatim.openstreetmap.org/search?q=Wagah+Border+Punjab&format=json&limit=1&countrycodes=in",
        "user_agent": NOMINATIM_UA,
        "validate": lambda b: b"lat" in b,
        "note": "Geocode border crossing points — requires descriptive User-Agent",
    },
    {
        "name": "Overpass API — OSM query",
        "url": "https://overpass-api.de/api/interpreter",
        "method": "POST",
        "post_data": "[out:json];node(32.5,74.5,32.6,74.6);out count;",
        "user_agent": NOMINATIM_UA,  # Overpass also blocks generic Python UA
        "validate": lambda b: b"total" in b,
        "note": "Query road/path nodes near border — requires descriptive User-Agent",
    },
]


def check(source):
    url = source["url"]
    ctx = UNVERIFIED_CTX if source.get("ssl_skip") else None
    ua = source.get("user_agent", DEFAULT_UA)
    headers = {"User-Agent": ua}

    try:
        if source.get("method") == "POST":
            data = urllib.parse.urlencode({"data": source["post_data"]}).encode()
            req = urllib.request.Request(url, data=data, headers=headers)
            req.add_header("Content-Type", "application/x-www-form-urlencoded")
        else:
            req = urllib.request.Request(url, method="HEAD", headers=headers)

        with urllib.request.urlopen(req, timeout=12, context=ctx) as resp:
            status = resp.status
            validator = source.get("validate")
            if validator:
                body = resp.read(1024)
                if not validator(body):
                    return "WARN", f"HTTP {status} but response body unexpected"
            return "OK", f"HTTP {status}"

    except urllib.error.HTTPError as e:
        if e.code in (403, 405, 401):
            return "OK", f"HTTP {e.code} (reachable — auth/method restricted)"
        return "FAIL", f"HTTP {e.code}"
    except Exception as e:
        return "FAIL", str(e)[:80]


if __name__ == "__main__":
    print(f"\n{'Source':<45} {'Status':<6} {'Detail'}")
    print("-" * 95)
    for s in SOURCES:
        status, detail = check(s)
        icon = "✅" if status == "OK" else ("⚠️ " if status == "WARN" else "❌")
        print(f"{icon} {s['name']:<43} {status:<6} {detail}")
        print(f"      → {s['note']}")
    print()
