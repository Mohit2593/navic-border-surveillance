# India Full Perimeter Drone Surveillance — Deployment Optimisation Model

A data-driven analysis of what it would take to build a sovereign, continuous drone
surveillance layer across India's entire ~28,000 km perimeter — land borders, both
coastlines, Andaman & Nicobar, and Lakshadweep.

Built on public data only. NavIC-guided. No classified sources.

---

## The Central Question

Given India's full perimeter — 7 land border neighbours, two coastlines, and island
territories stretching to the Malacca Strait — what is the minimum hybrid drone fleet
for continuous first-layer surveillance, where are the hardest problems, and where
should deployment begin?

---

## What We Built

### Data Pipeline
| Stage | Script | Output |
|-------|--------|--------|
| Border extraction | `stage1_border.py` | 2,094 land border segments (~10km each) |
| Terrain classification | `stage2_terrain.py` | Elevation + terrain class per segment (SRTM) |
| Full perimeter | `stage3_optimize.py` | 3,741 segments: land + coast + islands |
| Optimisation | `stage3_optimize.py` | Greedy set cover → minimum base locations |
| Visualisation | `stage4_visualize.py` | Density maps, tradeoff charts |

### Algorithm
Weighted greedy set cover on ~1,085 candidate base locations (5km spacing).
Each segment's effective coverage radius is terrain-adjusted:

| Terrain | Range factor | Rationale |
|---------|-------------|-----------|
| Flat | 1.0× | Full drone range |
| Hilly | 0.8× | Reduced endurance |
| Mountain | 0.5× | High altitude, 50% endurance penalty |
| Riverine | 1.0× | Flat but different sensor geometry |

---

## Drone Fleet (Hybrid Model)

| Drone | Zone | Range | Bases | 10-yr Cost |
|-------|------|-------|-------|-----------|
| ideaForge SWITCH | Land border | 15 km | 891 | ₹5,700 Cr |
| Naval Rotary UAV (proxy) | West + East Coast | 50 km | 192 | ₹9,900 Cr |
| DRDO Rustom-2 / TAPAS | Andaman + Lakshadweep | 250 km | 12 | — |
| **Hybrid fleet total** | **All zones** | — | **~1,095** | **₹7–10K Cr** |

Cost based on public procurement data and ideaForge IPO filings. All-domain
alternative: 69 DRDO Rustom-2 bases cover 100% at ₹7,245 Cr.

---

## Key Findings

**Coverage:**
- Land border: 99.9% coverage with ideaForge SWITCH at 5km base spacing
- Coastline: ~100% with naval rotary UAVs (50km range covers long stretches efficiently)
- Andaman & Nicobar: 6 Rustom-2 bases sufficient for full island chain
- Lakshadweep: 6 Rustom-2 bases

**Terrain density:** (bases needed per 80km window)
- Arunachal Pradesh mountain border: 35-40 bases — densest requirement
- Ladakh: 30-35 bases — second hardest
- Nepal/Bhutan: 15-20 — moderate
- Rajasthan flat desert: 8-10 — easiest land border
- Coastline: 3-5 — most efficient per km

**Permanent gaps:**
3 segments remain unreachable from any road-accessible base:

| Location | Elevation | Why unreachable |
|----------|-----------|-----------------|
| Uttarakhand-Tibet border (lat 30.2, lon 81.0) | 4,488m | No road within 7.5km |
| Arunachal-Myanmar (lat 29.0, lon 96.5) | 3,697m | Remote high-altitude |
| Arunachal-Myanmar (lat 28.2, lon 97.4) | 4,835m | Highest gap point |

These require either forward operating bases or HALE UAVs (>100km range).

---

## The C2 Architecture (conceptual)

The drones are the easy part. The harder problem is orchestration:

```
Level 3: National Fusion Centre
         Aggregated threat picture, strategic decisions

Level 2: 8 Regional C2 Nodes
         West (Jodhpur) · North-West (Jammu) · North (Leh)
         North-East (Guwahati) · East (Kolkata)
         Maritime West (Mumbai) · Maritime East (Chennai)
         Islands (Port Blair)

Level 1: Cluster Controllers (~110 autonomous pods)
         Each manages 10-20 drones in a 50km stretch
         Autonomous patrol, escalates anomalies upward

Level 0: Drone
         NavIC RS-guided patrol route
         Edge AI anomaly detection
         Transmit on exception, not on schedule
```

**NavIC advantage:** Restricted Service channel — sub-5m accuracy, encrypted,
military-only, 1,500km beyond India's borders. No foreign kill switch.
Hostile drones on India-Pakistan border currently use Chinese BeiDou or US GPS
(ORF Issue Brief No. 640, 2023).

---

## MVP — Where to Start

Three corridors with highest threat / lowest deployment friction:

1. **Rajasthan-Punjab land border** — flat terrain, road access, SWITCH deployable
   immediately. BSF documented 4× drone intrusion growth 2020→2022 here.

2. **Mumbai-Goa coastline** — 26/11 vector. Shore-based naval UAVs on existing
   Coast Guard infrastructure.

3. **Arunachal-Myanmar corridor** — longest planning lead time. Permanent gaps
   above 4,000m. Start now.

---

## Research Foundation

- ORF Issue Brief No. 640 (Patil & Arora, May 2023) — hostile drone data, BSF response
- The Week (May 2026) — IoT smart border for LAC
- Army Recognition (2024) — TAPAS BH-201 deployment on western/northern borders
- The Print (2021) — ideaForge ₹140 Cr Army deal for LAC

---

## Data Sources

| Data | Source | License |
|------|--------|---------|
| India boundary | GADM 4.1 | Free for non-commercial |
| Terrain elevation | CGIAR SRTM 90m | Free |
| Disputed areas | Natural Earth | Public domain |
| Road network | OpenStreetMap | ODbL |
| Drone specs | Public spec sheets / IPO filings | — |

---

## Scope Limitations

- Static model — not real-time or weather-aware
- No jamming, EW, or swarm threats modelled
- Naval rotary UAV is a proxy — India's shore-based maritime UAV fleet is nascent
- Road access constraint approximated, not computed from OSM routing
- Cost estimates from public data — actual procurement costs are classified

---

## Stack

Python 3.9 · GeoPandas · rasterio · matplotlib · shapely
No Spark — runs locally on a laptop in ~10 minutes end to end.
