"""
Stage 2: Classify each border segment by terrain using SRTM elevation data.

Terrain classes drive drone endurance adjustment:
  flat      (<500m elevation, <5% slope)  → full range
  hilly     (500-1500m or 5-15% slope)   → 80% range
  mountain  (>1500m or >15% slope)       → 50% range
  riverine  (<100m, near coast/delta)    → full range, different sensor angle needed

Output: data/border_segments_terrain.geojson
"""

import os
import math
import urllib.request
import zipfile
import geopandas as gpd
import numpy as np

try:
    import rasterio
    from rasterio.sample import sample_gen
    HAS_RASTERIO = True
except ImportError:
    HAS_RASTERIO = False

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")

# CGIAR SRTM 5x5 degree tiles covering India's border regions.
# Tile naming: srtm_XX_YY where XX=col (01-72), YY=row (01-24)
# India spans roughly cols 55-62, rows 06-09
SRTM_TILES = [
    # Northwest — J&K, Ladakh, Aksai Chin
    ("51", "06"), ("52", "06"), ("53", "06"), ("54", "06"),
    ("51", "07"), ("52", "07"), ("53", "07"), ("54", "07"),
    # North-central — Himachal, Uttarakhand, Nepal border
    ("55", "06"), ("56", "06"), ("57", "06"), ("58", "06"),
    ("55", "07"), ("56", "07"), ("57", "07"), ("58", "07"),
    # Northeast — Sikkim, Arunachal, Assam
    ("59", "06"), ("59", "07"),
    ("56", "08"), ("57", "08"), ("58", "08"),
    # East/South — Bangladesh, Myanmar border
    ("56", "09"), ("57", "09"), ("58", "09"),
]
SRTM_BASE = "https://srtm.csi.cgiar.org/wp-content/uploads/files/srtm_5x5/TIFF"


def download_srtm_tiles():
    """Download SRTM tiles covering India's land border."""
    tile_dir = os.path.join(DATA_DIR, "srtm_tiles")
    os.makedirs(tile_dir, exist_ok=True)
    tif_files = []

    for col, row in SRTM_TILES:
        name = f"srtm_{col}_{row}"
        tif_path = os.path.join(tile_dir, f"{name}.tif")
        if os.path.exists(tif_path):
            tif_files.append(tif_path)
            continue

        zip_path = os.path.join(tile_dir, f"{name}.zip")
        if not os.path.exists(zip_path):
            url = f"{SRTM_BASE}/{name}.zip"
            print(f"  Downloading {name}...")
            try:
                req = urllib.request.Request(url, headers={"User-Agent": "navic-border-research/1.0"})
                with urllib.request.urlopen(req, timeout=60) as r, open(zip_path, "wb") as f:
                    f.write(r.read())
            except Exception as e:
                print(f"  SKIP {name}: {e}")
                continue

        with zipfile.ZipFile(zip_path) as z:
            tif_name = next((n for n in z.namelist() if n.endswith(".tif")), None)
            if tif_name:
                z.extract(tif_name, tile_dir)
                os.rename(os.path.join(tile_dir, tif_name), tif_path)
        tif_files.append(tif_path)

    return tif_files


def classify_terrain(elevation_m, slope_pct):
    """
    Assign terrain class from elevation and slope.

    @param elevation_m elevation in metres
    @param slope_pct slope as percentage
    @return terrain class string
    """
    if elevation_m < 100:
        return "riverine"
    if elevation_m > 1500 or slope_pct > 15:
        return "mountain"
    if elevation_m > 500 or slope_pct > 5:
        return "hilly"
    return "flat"


RANGE_FACTOR = {"flat": 1.0, "hilly": 0.8, "mountain": 0.5, "riverine": 1.0}


def sample_elevation_fallback(segments_gdf):
    """
    Classify terrain using a simple lat/lon heuristic when SRTM tiles
    are unavailable. Based on known geography of India's border regions.
    """
    print("  Using geographic heuristic for terrain (no SRTM tiles available)")

    def heuristic(row):
        lat, lon = row.mid_lat, row.mid_lon
        # Ladakh / Himachal / Uttarakhand high Himalayas
        if lat > 32 and lon < 80:
            return "mountain", 3500, 25
        # Arunachal / Sikkim
        if lat > 27 and lon > 88:
            return "mountain", 2800, 20
        # Himachal / Uttarakhand foothills
        if lat > 29 and lon < 82:
            return "hilly", 1200, 10
        # Assam / Bengal / Mizoram — low riverine
        if lon > 88 and lat < 27:
            return "riverine", 80, 2
        # Rajasthan / Punjab flat
        if lat > 26 and lon < 76:
            return "flat", 250, 2
        return "flat", 300, 3

    results = segments_gdf.apply(heuristic, axis=1)
    segments_gdf["terrain"] = [r[0] for r in results]
    segments_gdf["elev_m"] = [r[1] for r in results]
    segments_gdf["slope_pct"] = [r[2] for r in results]
    return segments_gdf


def sample_elevation_rasterio(segments_gdf, tif_files):
    """Sample SRTM elevation at each segment midpoint using rasterio."""
    from rasterio.merge import merge
    import rasterio

    print(f"  Merging {len(tif_files)} SRTM tiles...")
    datasets = [rasterio.open(f) for f in tif_files]
    mosaic, transform = merge(datasets)
    elev = mosaic[0]  # single band

    elevations = []
    for _, row in segments_gdf.iterrows():
        col_idx = int((row.mid_lon - transform.c) / transform.a)
        row_idx = int((row.mid_lat - transform.f) / transform.e)
        if 0 <= row_idx < elev.shape[0] and 0 <= col_idx < elev.shape[1]:
            elevations.append(float(elev[row_idx, col_idx]))
        else:
            elevations.append(300.0)  # default if out of bounds

    for ds in datasets:
        ds.close()

    # Approximate slope from elevation variance in a 3x3 neighbourhood
    segments_gdf["elev_m"] = elevations
    segments_gdf["slope_pct"] = segments_gdf["elev_m"].rolling(3, center=True).std().fillna(0) / 100
    segments_gdf["terrain"] = segments_gdf.apply(
        lambda r: classify_terrain(r.elev_m, r.slope_pct), axis=1
    )
    return segments_gdf


def main():
    in_path = os.path.join(DATA_DIR, "border_segments.geojson")
    gdf = gpd.read_file(in_path)
    print(f"Loaded {len(gdf)} border segments")

    tif_files = []
    if HAS_RASTERIO:
        tif_files = download_srtm_tiles()
        print(f"  Downloaded {len(tif_files)} SRTM tiles")

    if tif_files:
        gdf = sample_elevation_rasterio(gdf, tif_files)
    else:
        gdf = sample_elevation_fallback(gdf)

    gdf["range_factor"] = gdf["terrain"].map(RANGE_FACTOR)

    out = os.path.join(DATA_DIR, "border_segments_terrain.geojson")
    gdf.to_file(out, driver="GeoJSON")
    print(f"\nTerrain distribution:")
    print(gdf["terrain"].value_counts().to_string())
    print(f"\nSaved: {out}")


if __name__ == "__main__":
    main()
