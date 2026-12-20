#!/usr/bin/env python3
# Create the Centre County tract poverty / hospital-neighborhood map.
# Inputs are read-only; outputs are written to AGENT_WORKSPACE.
# Buffers are straight-line 5 km in EPSG:26918, not routes.
from pathlib import Path
import os
import numpy as np
import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from matplotlib.lines import Line2D
from shapely.geometry import box

DATA = Path(os.environ['AGENT_DATA_DIR'])
OUT = Path(os.environ['AGENT_WORKSPACE'])
OUT.mkdir(parents=True, exist_ok=True)
COUNTY_FIPS = '027'
BUFFER_M = 5000.0
METRIC_CRS = 'EPSG:26918'  # NAD83 / UTM zone 18N; Centre County is in zone 18

# Load, identify the target county, and make an explicit one-to-one attribute join.
tracts = gpd.read_file(DATA / 'tracts_pa.gpkg')
tracts['GEOID'] = tracts.GEOID.astype(str).str.zfill(11)
tracts['COUNTYFP'] = tracts.COUNTYFP.astype(str).str.zfill(3)
acs = pd.read_csv(DATA / 'acs_pa.csv', dtype={'GEOID': str})
acs['GEOID'] = acs.GEOID.str.zfill(11)
assert acs.GEOID.is_unique and tracts.GEOID.is_unique
assert tracts.crs is not None and tracts.crs.to_epsg() == 4326
county = tracts.loc[(tracts.STATEFP.astype(str).str.zfill(2) == '42') & (tracts.COUNTYFP == COUNTY_FIPS)].copy()
assert len(county) == 41 and county.geometry.notna().all() and county.geometry.is_valid.all()
county = county.merge(acs[['GEOID','poverty_universe_est','below_poverty_est']], on='GEOID', how='left', validate='one_to_one')
assert len(county) == 41 and county.poverty_universe_est.notna().all()
county['poverty_rate_pct'] = np.where(county.poverty_universe_est > 0,
    100 * county.below_poverty_est / county.poverty_universe_est, np.nan)
assert (county.below_poverty_est.dropna() >= 0).all()
assert (county.below_poverty_est <= county.poverty_universe_est).all()

# Metric geometry for area/distance calculations.
all_metric = tracts.to_crs(METRIC_CRS)
county_m = all_metric.loc[(all_metric.STATEFP.astype(str).str.zfill(2) == '42') & (all_metric.COUNTYFP == COUNTY_FIPS)].copy()
county_shape = county_m.geometry.union_all()
assert county_shape.is_valid and not county_shape.is_empty

# Screen nationwide hospital table by recorded status and valid coordinates. Include every
# 5-km neighborhood that intersects Centre County, regardless of facility county/state,
# plus the nearest external OPEN facility as map context even when its circle does not reach.
hosp = pd.read_csv(DATA / 'hospitals.csv')
hosp = hosp.loc[(hosp.status == 'OPEN') & hosp.latitude.between(-90,90) & hosp.longitude.between(-180,180)
    & hosp.latitude.notna() & hosp.longitude.notna()].copy()
# Limit projection/distance calculations to a local geographic envelope first. A 0.25-degree
# margin greatly exceeds 5 km here and contains the verified 7-km nearest outside facility;
# this avoids applying UTM zone 18 to unrelated nationwide coordinates.
minx,miny,maxx,maxy = tracts.loc[(tracts.STATEFP.astype(str).str.zfill(2) == '42') & (tracts.COUNTYFP == COUNTY_FIPS)].total_bounds
margin_deg = 0.25
hosp = hosp.loc[hosp.longitude.between(minx-margin_deg,maxx+margin_deg) &
                hosp.latitude.between(miny-margin_deg,maxy+margin_deg)].copy()
hg = gpd.GeoDataFrame(hosp, geometry=gpd.points_from_xy(hosp.longitude, hosp.latitude), crs='EPSG:4326').to_crs(METRIC_CRS)
hg['county_boundary_distance_m'] = hg.geometry.distance(county_shape)
hg['within_county'] = hg.geometry.intersects(county_shape)
hg['buffer_geom'] = hg.geometry.buffer(BUFFER_M)
hg['buffer_reaches_county'] = hg.buffer_geom.intersects(county_shape)
relevant = hg.loc[hg.buffer_reaches_county].copy()
external = hg.loc[~hg.within_county].sort_values('county_boundary_distance_m')
nearest_external = external.head(1).copy()
# Only facilities selected for display have buffers drawn; the outside context marker is not
# counted as county coverage unless its buffer actually intersects the county.
shown = pd.concat([relevant, nearest_external]).drop_duplicates('hospital_id')
assert len(relevant) >= 1
buffers = list(relevant.buffer_geom)
coverage_union = gpd.GeoSeries(buffers, crs=METRIC_CRS).union_all()

# Calculate union coverage by tract and count the individual hospital buffers intersecting it.
rows = []
for _, row in county_m.iterrows():
    geom = row.geometry
    area = geom.area
    overlap = geom.intersection(coverage_union).area
    hits = relevant.loc[relevant.buffer_geom.map(lambda b: b.intersection(geom).area > 0)]
    rows.append({'GEOID': row.GEOID,
        'tract_area_km2': area / 1e6,
        'hospital_neighborhood_covered_area_km2': overlap / 1e6,
        'hospital_neighborhood_covered_pct': float(np.clip(100 * overlap / area, 0, 100)) if area > 0 else np.nan,
        'open_hospital_buffer_count': len(hits),
        'open_hospital_ids_with_buffer_intersection': ';'.join(map(str, hits.hospital_id.tolist()))})
cover = pd.DataFrame(rows)
county = county.merge(cover, on='GEOID', how='left', validate='one_to_one')
assert len(county) == 41 and county.open_hospital_buffer_count.notna().all()
assert county.hospital_neighborhood_covered_pct.between(0,100).all()

# Quantile classes (5 classes) make this small-area map a rank comparison, not fixed
# poverty-threshold categories. Keep class cutpoints and the zero-denominator tract explicit.
valid = county.poverty_rate_pct.dropna()
assert len(valid) == 40
cuts = np.quantile(valid, [0.2,0.4,0.6,0.8])
assert len(np.unique(cuts)) == 4
county['poverty_quantile_class'] = pd.Series(pd.NA, index=county.index, dtype='Int64')
county.loc[valid.index, 'poverty_quantile_class'] = np.digitize(valid.to_numpy(), cuts, right=True) + 1
bounds = [float(valid.min()), *map(float,cuts), float(valid.max())]
class_labels = []
for i in range(5):
    left = '[' if i == 0 else '('  # right-closed bins, consistent with digitize(right=True)
    class_labels.append(f'{left}{bounds[i]:.3f}, {bounds[i+1]:.3f}]%')
# Validate every nonmissing value is assigned according to the same cutpoints.
expected = np.digitize(valid.to_numpy(), cuts, right=True) + 1
assert np.array_equal(county.loc[valid.index,'poverty_quantile_class'].astype(int).to_numpy(), expected)
class_counts = county.poverty_quantile_class.value_counts().reindex(range(1,6), fill_value=0)
assert class_counts.sum() == 40 and (class_counts > 0).all()

# Export auditable, one-row-per-Centre-tract table.
cols = ['GEOID','NAMELSAD','poverty_universe_est','below_poverty_est','poverty_rate_pct',
        'poverty_quantile_class','tract_area_km2','hospital_neighborhood_covered_area_km2',
        'hospital_neighborhood_covered_pct','open_hospital_buffer_count',
        'open_hospital_ids_with_buffer_intersection']
county[cols].sort_values('GEOID').to_csv(OUT/'map_data.csv', index=False, float_format='%.6f')

# Draw regional context neutrally, Centre County tracts by poverty, and hospital coverage
# with a separate hatch/outline channel. Use county outlines and keep outside facilities visible.
fig, ax = plt.subplots(figsize=(10.2, 9.0), facecolor='white')
metric_all = all_metric
xmin,ymin,xmax,ymax = county_shape.bounds
pad = 13000
view = box(xmin-pad, ymin-pad, xmax+pad, ymax+pad)
context = metric_all.loc[metric_all.geometry.intersects(view)].copy()
context.loc[~context.GEOID.isin(county_m.GEOID)].plot(ax=ax, color='#f0f1f2', edgecolor='white', linewidth=0.30, zorder=1)
colors = ['#fff7ec','#fdd49e','#fdbb84','#fc8d59','#d7301f']
for k in range(1,6):
    part = county.loc[county.poverty_quantile_class == k]
    if not part.empty:
        part.to_crs(METRIC_CRS).plot(ax=ax, color=colors[k-1], edgecolor='white', linewidth=0.48, zorder=2)
missing = county.loc[county.poverty_rate_pct.isna()].to_crs(METRIC_CRS)
if not missing.empty:
    missing.plot(ax=ax, color='#bdbdbd', edgecolor='#686868', linewidth=0.65, hatch='xx', zorder=2)
# Shade/hatch only the union of buffers that really intersect Centre County.
gpd.GeoSeries([coverage_union], crs=METRIC_CRS).plot(ax=ax, facecolor='#4da6c8', edgecolor='#19718f',
        linewidth=0.8, hatch='////', alpha=0.27, zorder=3)
# Draw each relevant 5-km circle edge so facilities remain individually legible.
gpd.GeoSeries(list(shown.buffer_geom), crs=METRIC_CRS).boundary.plot(ax=ax, color='#176987', linewidth=0.8, linestyle='--', zorder=4)
# County outline.
gpd.GeoSeries([county_shape], crs=METRIC_CRS).boundary.plot(ax=ax, color='#202020', linewidth=1.45, zorder=5)
# Facility markers: relevant OPEN hospitals and nearest outside-county OPEN hospital for context.
ax.scatter(shown.geometry.x, shown.geometry.y, s=34, marker='o', color='#092f43', edgecolor='white', linewidth=0.8, zorder=6)
if not nearest_external.empty:
    ex = nearest_external.iloc[0]
    ax.annotate(f"Nearest outside-county OPEN facility\n{ex['county']} County, {ex['county_boundary_distance_m']/1000:.1f} km from boundary",
        (ex.geometry.x, ex.geometry.y), xytext=(12, 14), textcoords='offset points', fontsize=7.6,
        color='#092f43', ha='left', va='bottom', zorder=7,
        bbox=dict(boxstyle='round,pad=0.25', fc='white', ec='#9bb3bd', alpha=.92))

# Legends: rates and coverage are distinct visual channels.
poverty_handles = [Patch(facecolor=colors[i], edgecolor='none', label=f'{class_labels[i]}  (n={int(class_counts.iloc[i])})') for i in range(5)]
poverty_handles.append(Patch(facecolor='#bdbdbd', hatch='xx', edgecolor='#686868', label='Rate unavailable (zero denominator)'))
coverage_handle = Patch(facecolor='#4da6c8', edgecolor='#19718f', hatch='////', label=f'Within ≥1 5-km neighborhood (buffer union)')
buffer_handle = Line2D([0],[0], color='#176987', linestyle='--', linewidth=1.2, label='5-km radius around shown hospital')
facility_handle = Line2D([0],[0], marker='o', color='none', markerfacecolor='#092f43', markeredgecolor='white', markersize=7, label=f'Recorded OPEN hospital ({len(relevant)} buffers reach county)')
leg1 = ax.legend(handles=poverty_handles, title='Tract poverty rate (quantile class)', loc='upper left', bbox_to_anchor=(0.015,0.985), frameon=True, fontsize=7.5, title_fontsize=8)
ax.add_artist(leg1)
ax.legend(handles=[coverage_handle, buffer_handle, facility_handle], title='Hospital proximity overlay', loc='upper right', bbox_to_anchor=(0.985,0.985), frameon=True, fontsize=7.5, title_fontsize=8)

ax.set_xlim(xmin-pad,xmax+pad); ax.set_ylim(ymin-pad,ymax+pad); ax.set_aspect('equal'); ax.set_axis_off()
ax.set_title('Centre County, Pennsylvania\nTract poverty and 5 km neighborhoods of recorded OPEN hospitals', fontsize=14, weight='bold', loc='left', pad=15)
fig.text(0.01,0.015,
    'Poverty rate = below poverty / poverty universe × 100 (supplied ACS estimates; vintage not provided). '
    'Straight-line 5,000 m buffers in NAD83 / UTM 18N. Outside-county tracts shown for context only. '
    'Area coverage is not population coverage or travel time; small-denominator rates may be unstable. Sources: supplied tracts_pa.gpkg, acs_pa.csv, hospitals.csv.',
    ha='left', va='bottom', fontsize=7.2, color='#444444', wrap=True)
# 10-km scale bar (coordinates are metres in UTM 18N).
bar_len=10000; bx=xmin-pad+2500; by=ymin-pad+2300
ax.plot([bx,bx+bar_len],[by,by],color='#222',lw=2.5,zorder=10)
ax.plot([bx,bx],[by-250,by+250],color='#222',lw=1,zorder=10); ax.plot([bx+bar_len,bx+bar_len],[by-250,by+250],color='#222',lw=1,zorder=10)
ax.text(bx+bar_len/2,by+550,'10 km',ha='center',va='bottom',fontsize=7.5,color='#222')
ax.annotate('N', xy=(0.965,0.78), xytext=(0.965,0.72), xycoords='axes fraction', textcoords='axes fraction',
            ha='center', va='center', fontsize=9, weight='bold', arrowprops=dict(arrowstyle='-|>',color='#222',lw=1.2))
fig.subplots_adjust(left=.02,right=.98,top=.90,bottom=.075)
fig.savefig(OUT/'map.png', dpi=260, bbox_inches='tight', facecolor='white')
plt.close(fig)

# Create concise decision record based on executed values.
external_text = 'No outside-county OPEN hospital is within 5 km of the county boundary.'
if not nearest_external.empty:
    ex = nearest_external.iloc[0]
    external_text = (f"The nearest recorded OPEN facility outside Centre County is in {ex['county']} County, "
                     f"{ex['county_boundary_distance_m']/1000:.2f} km from the county boundary; its 5-km circle does not reach the county.")
covered_tracts = int((county.hospital_neighborhood_covered_pct > 0).sum())
zero_den = int((county.poverty_universe_est == 0).sum())
with open(OUT/'decision_note.md','w') as f:
    f.write(f'''# Decision note: Centre County poverty and hospital proximity\n\n'''
      f'''**Design.** Poverty rate is a tract-level estimate (below-poverty estimate ÷ poverty-universe estimate × 100), mapped as five within-county quantile classes. A separate blue hatch marks the union of straight-line 5,000 m buffers around recorded `OPEN` hospital points whose buffers intersect Centre County. This overlay keeps two different measures legible; it is not a bivariate choropleth. Surrounding Pennsylvania tracts are neutral context.\n\n'''
      f'''**Findings from supplied files.** The tract geometry contains 41 Centre County tracts and all 41 joined one-to-one to ACS attributes. {len(relevant)} recorded OPEN hospital buffers intersect the county; {covered_tracts} tracts have positive-area buffer overlap. {external_text} The nearest outside hospital is shown for context, but is not counted as county coverage. CSV area percentages are intersected tract area divided by projected tract area; overlapping hospitals are unioned to avoid double counting.\n\n'''
      f'''**Classification and limitations.** Quantile cutpoints (percent) are {', '.join(f'{v:.3f}' for v in cuts)}; these emphasize relative rank, not policy thresholds. {zero_den} tract has a zero poverty denominator, so its rate is missing (not zero). ACS and hospital vintage/completeness are not supplied. One tract has a denominator of only 20 (estimated rate 100%); no uncertainty intervals are supplied, so that estimate may be unstable. Buffers represent Euclidean proximity, not road travel, hospital capability, capacity, or access; tract-area overlap is not population coverage. Aggregated patterns do not imply that the same residents experience poverty and hospital proximity, and this map does not establish statistical association, causality, or service availability.\n\n'''
      f'''**Sources and processing.** Supplied `tracts_pa.gpkg` (EPSG:4326), `acs_pa.csv`, `hospitals.csv`; distance/area operations and display use NAD83 / UTM zone 18N (EPSG:26918). See `analysis.py` for reproducible preparation and rendering.\n''')

# Assertions for deliverables and coverage consistency.
assert len(pd.read_csv(OUT/'map_data.csv')) == 41
assert (OUT/'map.png').stat().st_size > 20000
assert (OUT/'decision_note.md').stat().st_size < 400 * 6  # 400-word limit with margin for markdown punctuation
print({'tracts':len(county),'relevant_hospital_buffers':len(relevant),'outside_context_facilities':len(nearest_external),
       'tracts_with_any_area_overlap':covered_tracts,'zero_denominator':zero_den,'quantile_cuts':cuts.tolist(),
       'class_counts':class_counts.to_dict(),'png_bytes':(OUT/'map.png').stat().st_size,
       'note_words':len((OUT/'decision_note.md').read_text().split()),'outputs':str(OUT)})
