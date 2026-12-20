import os, textwrap, pathlib
ws=pathlib.Path(os.environ['AGENT_WORKSPACE'])
script='''#!/usr/bin/env python3
"""Find Centre County, PA high-poverty tract components and write deliverables.

Inputs are read-only files in AGENT_DATA_DIR. Results are written to
AGENT_WORKSPACE. Adjacency means a shared polygon boundary of >1 cm
(rook contiguity; point-only/corner contacts do not connect components).
"""
from pathlib import Path
import os
import numpy as np
import pandas as pd
import geopandas as gpd

DATA = Path(os.environ.get("AGENT_DATA_DIR", "../input"))
OUT = Path(os.environ.get("AGENT_WORKSPACE", "."))
OUT.mkdir(parents=True, exist_ok=True)
ACS_FILE = DATA / "acs_pa.csv"
TRACT_FILE = DATA / "tracts_pa.gpkg"
TARGET_PREFIX = "42027"  # Pennsylvania (42), Centre County (027)

acs = pd.read_csv(ACS_FILE, dtype={"GEOID": str})
tracts = gpd.read_file(TRACT_FILE)
acs["GEOID"] = acs["GEOID"].astype(str).str.zfill(11)
tracts["GEOID"] = tracts["GEOID"].astype(str).str.zfill(11)
county = acs.loc[acs["GEOID"].str.startswith(TARGET_PREFIX)].copy()
if county.empty:
    raise ValueError("No Centre County records found")
if county["GEOID"].duplicated().any() or tracts["GEOID"].duplicated().any():
    raise ValueError("GEOID must be unique in each input")

county["poverty_rate"] = county["below_poverty_est"] / county["poverty_universe_est"]
valid = county["poverty_universe_est"].gt(0) & county["poverty_rate"].notna()
if not valid.all():
    raise ValueError("Missing/zero poverty universe prevents percentile calculation")
threshold = county["poverty_rate"].quantile(0.75, interpolation="linear")
county["qualifies"] = county["poverty_rate"] >= threshold

joined = county.merge(tracts[["GEOID", "geometry"]], on="GEOID", how="left", validate="one_to_one")
if joined["geometry"].isna().any():
    missing = joined.loc[joined["geometry"].isna(), "GEOID"].tolist()
    raise ValueError(f"Missing tract geometry: {missing}")
high = gpd.GeoDataFrame(joined.loc[joined["qualifies"]].copy(), geometry="geometry", crs=tracts.crs)
if high.crs is None:
    raise ValueError("Tract geometry has no CRS")
# EPSG:5070 is an equal-area/conterminous-US projection, used here for a
# consistent metric test of shared boundary length.
high = high.to_crs("EPSG:5070").reset_index(drop=True)

# Build rook-contiguity graph. Using shared boundary length excludes a
# corner-only (zero-length) touch.
adjacency = [set() for _ in range(len(high))]
for i in range(len(high)):
    for j in range(i + 1, len(high)):
        if high.geometry.iloc[i].boundary.intersection(high.geometry.iloc[j].boundary).length > 0.01:
            adjacency[i].add(j)
            adjacency[j].add(i)

components = []
unseen = set(range(len(high)))
while unseen:
    seed = min(unseen)
    unseen.remove(seed)
    stack, members = [seed], {seed}
    while stack:
        i = stack.pop()
        for j in adjacency[i] & unseen:
            unseen.remove(j)
            members.add(j)
            stack.append(j)
    components.append(sorted(members))
components.sort(key=lambda members: (-high.iloc[members]["total_population_est"].sum(),
                                    min(high.iloc[members]["GEOID"])))

rows = []
for rank, members in enumerate(components, start=1):
    group = high.iloc[members]
    group_id = f"G{rank:02d}"
    group_pop = group["total_population_est"].sum()
    group_below = group["below_poverty_est"].sum()
    for _, row in group.iterrows():
        rows.append({
            "group_id": group_id,
            "group_rank_by_population": rank,
            "recommended_for_field_review": rank == 1,
            "GEOID": row["GEOID"],
            "tract_name": row["NAME"],
            "poverty_rate": row["poverty_rate"],
            "poverty_rate_threshold_q75": threshold,
            "total_population_est": row["total_population_est"],
            "poverty_universe_est": row["poverty_universe_est"],
            "below_poverty_est": row["below_poverty_est"],
            "group_tract_count": len(group),
            "group_covered_population_est": group_pop,
            "group_below_poverty_est": group_below,
        })
result = pd.DataFrame(rows).sort_values(["group_rank_by_population", "GEOID"])
result.to_csv(OUT / "results.csv", index=False, float_format="%.8f")

# Compact deterministic validation and summary for operator review.
print(f"Centre County tracts={len(county)}; q75={threshold:.8%}; qualifying={len(high)}")
for rank, members in enumerate(components, start=1):
    group = high.iloc[members]
    print(f"G{rank:02d}: tracts={len(group)}, population={group['total_population_est'].sum():.0f}, "
          f"GEOIDs={','.join(sorted(group['GEOID']))}")
'''
(ws/'analysis.py').write_text(script)
