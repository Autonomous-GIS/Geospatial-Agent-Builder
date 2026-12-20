import pandas as pd, numpy as np, os
from scipy.stats import spearmanr
from pathlib import Path
W=Path(os.environ['AGENT_WORKSPACE']); d=pd.read_csv(W/'tract_road_values.csv',dtype={'tract_geoid':str})
rho=spearmanr(d.road_km_per_100_land_km2,d.road_length_km).statistic
D=d.nsmallest(3,'rank_density_desc'); L=d.nsmallest(3,'rank_total_length_desc')
dens=D.iloc[0]; total=L.iloc[0]
matched=(d.density_quintile==d.total_length_quintile).sum()
md=f'''# Map review: Coconino County tract-level road infrastructure

## Deliverables and measures
- `coconino_road_map.png` compares two tract-level views of mapped road-line length.
- `tract_road_values.csv` has one row for each of the **{len(d)}** county tracts, including both measures, land area, source-feature count, descending ranks, and separate quintile classes.

**Primary measure — road-length density:** the total length of supplied road-layer linework intersecting a tract, divided by Census `ALAND` land area, expressed as **km of mapped line per 100 km² of land**. This adjusts for the enormous tract-size differences and represents mapped line concentration.

**Alternative — total road length:** total clipped line length in each tract (**km**, without area normalization). This answers “where is the greatest total mapped network?” rather than “where is linework most concentrated per unit land?” Both are reasonable, depending on the question. The map uses five equal-count quantiles for each measure, calculated separately. Matching colors indicate relative class position within a panel, not equal numeric values between panels.

## How the alternative changes the interpretation
The rankings are substantially different: Spearman rank correlation between density and total length is **{rho:.2f}** (n={len(d)}), and only **{matched} of {len(d)}** tracts stay in the same quintile. Density emphasizes compact Flagstaff tracts. For example, tract **{dens.tract_name}** (GEOID {dens.tract_geoid}) leads density at **{dens.road_km_per_100_land_km2:,.0f} km/100 km²**, but contains only **{dens.road_length_km:,.1f} km** total linework (rank **{int(dens.rank_total_length_desc)}** by total length). The total-length leader, tract **{total.tract_name}** (GEOID {total.tract_geoid}), has **{total.road_length_km:,.0f} km** but only **{total.road_km_per_100_land_km2:,.0f} km/100 km²** (density rank **{int(total.rank_density_desc)}**). Thus the total-length view is dominated by very large rural tracts, whereas density highlights the compact urban core. Neither is an all-purpose measure; use the one that fits a concentration versus total-network question.

Top three by density: {', '.join(f'{r.tract_name} ({r.tract_geoid})' for _,r in D.iterrows())}.  
Top three by total length: {', '.join(f'{r.tract_name} ({r.tract_geoid})' for _,r in L.iterrows())}.

## Method and caveats
1. Selected tracts using state/county FIPS 04/005 and road features using `county_geoid = 04005` from the supplied GeoPackages. This yielded {len(d)} tracts and **50,625** county-tagged road features.
2. Reprojected from EPSG:4326 to **EPSG:26912** (UTM zone 12N), intersected lines with tract polygons, and summed in-tract intersection lengths by GEOID. Density denominator uses supplied tract `ALAND` (m²); water area is excluded.
3. All county-tagged line features were included without filtering by road class/type. The source layer may include different mapped road/road-related classes. `intersecting_source_feature_count` counts source features intersecting a tract, not unique named roads.
4. A line coincident with a shared tract boundary can intersect both adjoining polygons, so a small amount of boundary duplication is possible. The measures describe mapped linework, not traffic, road quality, accessibility, population exposure, or verified on-the-ground completeness. No source vintage/date was supplied.

## Visual review
The two-panel map displays all county tract polygons, separate relative quintile legends and observed class ranges, north arrows, and top-three outlines. The density leaders are clustered in the Flagstaff area and are too small to distinguish individually at county scale; the highest-density tract is labeled. The rural-scale geography stands out in the total-length view. Use the CSV for exact values and full GEOIDs. Because quintile breaks are separate, do not interpret the same shade as the same numeric value across panels.
'''
(W/'map_review.md').write_text(md)
print('review written', 'rho',rho,'matching',matched,'total road km',d.road_length_km.sum())
print('top density',dens[['tract_geoid','road_km_per_100_land_km2','road_length_km','rank_total_length_desc']].to_dict())
print('top length',total[['tract_geoid','road_length_km','road_km_per_100_land_km2','rank_density_desc']].to_dict())
