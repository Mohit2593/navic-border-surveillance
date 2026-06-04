"""
Stage 3: Greedy set cover — find minimum drone bases to cover all border segments.

For each drone type, find the minimum set of road-accessible candidate base locations
such that every border segment midpoint is within the drone's effective range.

Output: output/deployment_<drone_type>.geojson  (base locations + coverage)
        output/coverage_summary.json
"""

import os
import json
import math
import geopandas as gpd
from shapely.geometry import Point, mapping

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
OUT_DIR = os.path.join(os.path.dirname(__file__), "output")

# Drone specs: name → (base_range_km, sensor_footprint_km)
# Range is halved for round-trip; effective coverage radius = range/2
DRONES = {
    "ideaForge_SWITCH": {"range_km": 15, "footprint_km": 0.5},
    "Skylark_Orca":     {"range_km": 10, "footprint_km": 0.3},
    "DRDO_Rustom1":     {"range_km": 250, "footprint_km": 2.0},
}

# Candidate base spacing along border (km) — denser = better coverage, slower solve
BASE_SPACING_KM = 5


def haversine_km(lon1, lat1, lon2, lat2):
    R = 6371
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = (math.sin(dlat / 2) ** 2
         + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon / 2) ** 2)
    return R * 2 * math.asin(math.sqrt(a))


def generate_candidate_bases(segments_gdf, spacing_km):
    """
    Generate candidate base locations by sampling segment midpoints every spacing_km.
    In a real deployment these would be road-accessible points from OSM.
    Using segment midpoints as proxies keeps this self-contained.

    @param segments_gdf GeoDataFrame of border segments with mid_lat, mid_lon
    @param spacing_km approximate spacing between candidates in km
    @return list of (lon, lat) candidate base coordinates
    """
    candidates = []
    accumulated = 0.0
    prev = None

    for _, row in segments_gdf.iterrows():
        if prev is None:
            candidates.append((row.mid_lon, row.mid_lat))
            prev = (row.mid_lon, row.mid_lat)
            continue
        dist = haversine_km(prev[0], prev[1], row.mid_lon, row.mid_lat)
        accumulated += dist
        if accumulated >= spacing_km:
            candidates.append((row.mid_lon, row.mid_lat))
            prev = (row.mid_lon, row.mid_lat)
            accumulated = 0.0

    return candidates


def greedy_set_cover(segments, candidates, effective_range_fn):
    """
    Greedy approximation of weighted set cover.

    Each candidate base covers all segments within effective_range_fn(segment) km.
    Greedily pick the base that covers the most uncovered segments until all covered.

    @param segments list of dicts with mid_lon, mid_lat, id, range_factor
    @param candidates list of (lon, lat) candidate base locations
    @param effective_range_fn callable(segment) → effective range in km
    @return list of selected base (lon, lat) tuples, set of uncovered segment ids
    """
    # Precompute which segments each candidate covers
    seg_ids = [s["id"] for s in segments]
    uncovered = set(seg_ids)

    candidate_coverage = {}
    for base in candidates:
        covered = set()
        for seg in segments:
            eff_range = effective_range_fn(seg)
            dist = haversine_km(base[0], base[1], seg["mid_lon"], seg["mid_lat"])
            if dist <= eff_range:
                covered.add(seg["id"])
        candidate_coverage[base] = covered

    selected_bases = []
    while uncovered:
        # Pick candidate covering the most uncovered segments
        best = max(candidate_coverage, key=lambda b: len(candidate_coverage[b] & uncovered))
        newly_covered = candidate_coverage[best] & uncovered
        if not newly_covered:
            break  # remaining segments unreachable from any candidate
        selected_bases.append(best)
        uncovered -= newly_covered
        del candidate_coverage[best]

    return selected_bases, uncovered


def run_for_drone(drone_name, specs, segments_gdf, candidates):
    base_range = specs["range_km"]
    # Effective radius = half range (round trip), adjusted per terrain
    def effective_range(seg):
        return (base_range / 2) * seg["range_factor"]

    segments = segments_gdf[["id", "mid_lon", "mid_lat", "range_factor", "terrain"]].to_dict("records")
    bases, uncovered = greedy_set_cover(segments, candidates, effective_range)

    total = len(segments)
    covered_count = total - len(uncovered)
    coverage_pct = round(100 * covered_count / total, 1)

    print(f"\n{drone_name}:")
    print(f"  Bases needed:    {len(bases)}")
    print(f"  Segments covered: {covered_count}/{total} ({coverage_pct}%)")
    print(f"  Uncovered:       {len(uncovered)} segments")

    # Save base locations as GeoJSON
    features = [
        {"type": "Feature", "geometry": mapping(Point(lon, lat)),
         "properties": {"drone": drone_name, "lon": lon, "lat": lat}}
        for lon, lat in bases
    ]
    out_path = os.path.join(OUT_DIR, f"bases_{drone_name}.geojson")
    with open(out_path, "w") as f:
        json.dump({"type": "FeatureCollection", "features": features}, f)

    return {
        "drone": drone_name,
        "range_km": base_range,
        "bases": len(bases),
        "covered": covered_count,
        "total": total,
        "coverage_pct": coverage_pct,
        "uncovered_segment_ids": list(uncovered),
    }


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    gdf = gpd.read_file(os.path.join(DATA_DIR, "border_segments_terrain.geojson"))
    print(f"Loaded {len(gdf)} terrain-classified segments")

    candidates = generate_candidate_bases(gdf, BASE_SPACING_KM)
    print(f"Candidate bases ({BASE_SPACING_KM}km spacing): {len(candidates)}")

    results = []
    for name, specs in DRONES.items():
        result = run_for_drone(name, specs, gdf, candidates)
        results.append(result)

    summary_path = os.path.join(OUT_DIR, "coverage_summary.json")
    with open(summary_path, "w") as f:
        json.dump(results, f, indent=2)
    print(f"\nSummary saved: {summary_path}")

    print("\n=== TRADEOFF TABLE ===")
    print(f"{'Drone':<22} {'Range':>8} {'Bases':>7} {'Coverage':>10}")
    print("-" * 52)
    for r in results:
        print(f"{r['drone']:<22} {r['range_km']:>6}km {r['bases']:>7} {r['coverage_pct']:>9}%")


if __name__ == "__main__":
    main()
