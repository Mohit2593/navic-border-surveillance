"""
Stage 4: Visualize coverage gaps and deployment map.

Produces:
  output/coverage_heatmap.png  — border segments coloured by terrain + gap status
  output/tradeoff_chart.png    — bar chart comparing drone types
"""

import os
import json
import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.lines import Line2D

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
OUT_DIR = os.path.join(os.path.dirname(__file__), "output")

TERRAIN_COLORS = {
    "flat":     "#4CAF50",
    "hilly":    "#FF9800",
    "mountain": "#F44336",
    "riverine": "#2196F3",
}


def plot_coverage_map(segments_gdf, uncovered_ids, drone_name):
    """
    Plot border segments coloured by terrain, with uncovered segments highlighted.

    @param segments_gdf GeoDataFrame of terrain-classified segments
    @param uncovered_ids set of segment ids not covered by this drone
    @param drone_name label for the plot title
    """
    fig, ax = plt.subplots(1, 1, figsize=(14, 10))

    for _, row in segments_gdf.iterrows():
        color = TERRAIN_COLORS.get(row.terrain, "#999")
        lw = 1.5
        if row.id in uncovered_ids:
            color = "#000000"
            lw = 3.0
        xs, ys = row.geometry.xy
        ax.plot(xs, ys, color=color, linewidth=lw)

    # Legend
    legend_elements = [
        Line2D([0], [0], color=c, linewidth=2, label=t.capitalize())
        for t, c in TERRAIN_COLORS.items()
    ] + [Line2D([0], [0], color="#000000", linewidth=3, label="Gap (uncovered)")]
    ax.legend(handles=legend_elements, loc="lower left", fontsize=9)

    covered_pct = round(100 * (len(segments_gdf) - len(uncovered_ids)) / len(segments_gdf), 1)
    ax.set_title(
        f"India Border Drone Coverage — {drone_name}\n"
        f"{covered_pct}% covered | {len(uncovered_ids)} gap segments (black)",
        fontsize=12, fontweight="bold"
    )
    ax.set_xlabel("Longitude")
    ax.set_ylabel("Latitude")
    ax.set_facecolor("#f0f4f8")
    fig.tight_layout()

    out = os.path.join(OUT_DIR, f"coverage_map_{drone_name}.png")
    fig.savefig(out, dpi=150)
    plt.close(fig)
    print(f"  Saved: {out}")


def plot_tradeoff_chart(summary):
    """
    Bar chart: bases needed vs coverage % for each drone type.

    @param summary list of result dicts from stage3
    """
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))

    names = [r["drone"].replace("_", "\n") for r in summary]
    bases = [r["bases"] for r in summary]
    coverage = [r["coverage_pct"] for r in summary]
    colors = ["#1976D2", "#388E3C", "#D32F2F"]

    ax1.bar(names, bases, color=colors)
    ax1.set_title("Bases Required for Full Coverage", fontweight="bold")
    ax1.set_ylabel("Number of Bases")
    for i, v in enumerate(bases):
        ax1.text(i, v + 5, str(v), ha="center", fontsize=10, fontweight="bold")

    ax2.bar(names, coverage, color=colors)
    ax2.set_title("Coverage Achieved (% of border)", fontweight="bold")
    ax2.set_ylabel("Coverage %")
    ax2.set_ylim(0, 105)
    for i, v in enumerate(coverage):
        ax2.text(i, v + 0.5, f"{v}%", ha="center", fontsize=10, fontweight="bold")

    fig.suptitle("Drone Type Tradeoff — India Land Border Surveillance", fontsize=13, fontweight="bold")
    fig.tight_layout()

    out = os.path.join(OUT_DIR, "tradeoff_chart.png")
    fig.savefig(out, dpi=150)
    plt.close(fig)
    print(f"  Saved: {out}")


def main():
    segments_gdf = gpd.read_file(os.path.join(DATA_DIR, "border_segments_terrain.geojson"))
    summary_path = os.path.join(OUT_DIR, "coverage_summary.json")

    with open(summary_path) as f:
        summary = json.load(f)

    print("Generating visualizations...")
    for result in summary:
        uncovered = set(result["uncovered_segment_ids"])
        plot_coverage_map(segments_gdf, uncovered, result["drone"])

    plot_tradeoff_chart(summary)
    print("Done.")


if __name__ == "__main__":
    main()
