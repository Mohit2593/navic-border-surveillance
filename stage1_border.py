"""
Stage 1: Fetch India border geometry and segment it into ~10km coverage units.

Output: data/border_segments.geojson
"""

import json
import math
import urllib.request
import geopandas as gpd
from shapely.geometry import shape, LineString, Point, mapping
from shapely.ops import unary_union
import os

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
GADM_URL = "https://geodata.ucdavis.edu/gadm/gadm4.1/json/gadm41_IND_0.json"
SEGMENT_KM = 10  # target segment length


def fetch_india_border():
    """Download GADM India boundary, extract exterior border as LineString."""
    cache = os.path.join(DATA_DIR, "india_boundary.geojson")
    if not os.path.exists(cache):
        print("Downloading India boundary from GADM...")
        req = urllib.request.Request(GADM_URL, headers={"User-Agent": "navic-border-research/1.0"})
        with urllib.request.urlopen(req, timeout=60) as r:
            with open(cache, "wb") as f:
                f.write(r.read())
        print(f"  Saved to {cache}")
    else:
        print(f"  Using cached {cache}")

    gdf = gpd.read_file(cache)
    # Dissolve to single geometry; India is a MultiPolygon (mainland + islands).
    # Take the largest polygon — the mainland — for the land border.
    merged = unary_union(gdf.geometry)
    if merged.geom_type == "MultiPolygon":
        mainland = max(merged.geoms, key=lambda p: p.area)
    else:
        mainland = merged
    return LineString(mainland.exterior.coords)


def haversine_km(lon1, lat1, lon2, lat2):
    """Great-circle distance in km between two lat/lon points."""
    R = 6371
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = math.sin(dlat / 2) ** 2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon / 2) ** 2
    return R * 2 * math.asin(math.sqrt(a))


def segment_line(line, segment_km):
    """
    Split a LineString into segments of approximately segment_km length.

    @param line the border as a LineString
    @param segment_km target length per segment in kilometres
    @return list of (segment_index, midpoint_lon, midpoint_lat, length_km, LineString)
    """
    coords = list(line.coords)
    segments = []
    current_seg = [coords[0]]
    current_len = 0.0
    seg_idx = 0

    for i in range(1, len(coords)):
        lon1, lat1 = current_seg[-1]
        lon2, lat2 = coords[i]
        step_km = haversine_km(lon1, lat1, lon2, lat2)
        current_len += step_km
        current_seg.append(coords[i])

        if current_len >= segment_km:
            seg_line = LineString(current_seg)
            mid = seg_line.interpolate(0.5, normalized=True)
            segments.append({
                "id": seg_idx,
                "length_km": round(current_len, 2),
                "mid_lon": round(mid.x, 5),
                "mid_lat": round(mid.y, 5),
                "geometry": seg_line,
            })
            seg_idx += 1
            current_seg = [coords[i]]
            current_len = 0.0

    # Append any remaining tail segment
    if len(current_seg) > 1:
        seg_line = LineString(current_seg)
        mid = seg_line.interpolate(0.5, normalized=True)
        segments.append({
            "id": seg_idx,
            "length_km": round(current_len, 2),
            "mid_lon": round(mid.x, 5),
            "mid_lat": round(mid.y, 5),
            "geometry": seg_line,
        })

    return segments


def main():
    os.makedirs(DATA_DIR, exist_ok=True)
    border = fetch_india_border()

    total_km = sum(
        haversine_km(border.coords[i][0], border.coords[i][1],
                     border.coords[i + 1][0], border.coords[i + 1][1])
        for i in range(len(border.coords) - 1)
    )
    print(f"  Total border length: {total_km:.0f} km")

    segments = segment_line(border, SEGMENT_KM)
    print(f"  Segments (~{SEGMENT_KM}km each): {len(segments)}")

    gdf = gpd.GeoDataFrame(segments, crs="EPSG:4326")
    out = os.path.join(DATA_DIR, "border_segments.geojson")
    gdf.to_file(out, driver="GeoJSON")
    print(f"  Saved: {out}")

    # Quick sanity check
    print(f"\nSample segments:")
    for s in segments[:3]:
        print(f"  [{s['id']}] {s['length_km']} km  midpoint=({s['mid_lat']:.3f}, {s['mid_lon']:.3f})")


if __name__ == "__main__":
    main()
