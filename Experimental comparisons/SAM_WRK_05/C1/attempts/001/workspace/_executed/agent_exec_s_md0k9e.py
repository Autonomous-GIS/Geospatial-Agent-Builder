import pathlib,os
ws=pathlib.Path(os.environ['AGENT_WORKSPACE'])
script=r'''#!/usr/bin/env python3
"""Reproducible county-relative poverty / OPEN-hospital proximity screen.
Inputs are read-only files in AGENT_DATA_DIR; outputs are written to AGENT_WORKSPACE.
Distances are straight-line distances from tract representative points, not travel times.
"""
from pathlib import Path
import os
import numpy as np
import pandas as pd
import geopandas as gpd
import networkx as nx

DATA = Path(os.environ['AGENT_DATA_DIR'])
OUT = Path(os.environ['AGENT_WORKSPACE'])
OUT.mkdir(parents=True, exist_ok=True)
TRACT_FILE, ACS_FILE, HOSP_FILE = DATA/'tracts_az.gpkg', DATA/'acs_az.csv', DATA/'hospitals.csv'
GEO_CRS = 'EPSG:4326'
METRIC_CRS = 'EPSG:26912'  # UTM 12N; suitable for Pinal County and distances in metres
COUNTY_FIPS = '021'
STATE_FIPS = '04'
ROOK_MIN_SHARED_M = 1.0

# Read and subset to Pinal County. Preserve GEOIDs as strings for exact Census key joins.
tracts = gpd.read_file(TRACT_FILE)
tracts = tracts[(tracts.STATEFP.astype(str).str.zfill(2) == STATE_FIPS) &
                (tracts.COUNTYFP.astype(str).str.zfill(3) == COUNTY_FIPS)].copy()
tracts['GEOID'] = tracts.GEOID.astype(str).str.zfill(11)
acs = pd.read_csv(ACS_FILE)
acs = acs[(acs.state == 4) & (acs.county == 21)].copy()
acs['GEOID'] = acs.GEOID.astype('int64').astype(str).str.zfill(11)
assert len(tracts) == 95, f'Expected 95 Pinal tracts; found {len(tracts)}'
assert not tracts.GEOID.duplicated().any() and not acs.GEOID.duplicated().any()
tracts = tracts.merge(acs[['GEOID','total_population_est','poverty_universe_est','below_poverty_est']],
                      on='GEOID', how='left', validate='one_to_one', indicator=True)
assert (tracts['_merge'] == 'both').all(), 'Unmatched tract/ACS join'
tracts.drop(columns='_merge', inplace=True)
for c in ['total_population_est','poverty_universe_est','below_poverty_est']:
    tracts[c] = pd.to_numeric(tracts[c], errors='coerce')
tracts['poverty_rate'] = tracts.below_poverty_est / tracts.poverty_universe_est.where(tracts.poverty_universe_est > 0)

# Include all recorded AZ OPEN hospitals, not only those in Pinal, to avoid edge truncation.
hospitals = pd.read_csv(HOSP_FILE)
hospitals = hospitals[(hospitals.state == 'AZ') & (hospitals.status == 'OPEN') &
                      hospitals.latitude.notna() & hospitals.longitude.notna()].copy()
assert len(hospitals) == 135, f'Expected 135 AZ OPEN points; found {len(hospitals)}'
hosp_gdf = gpd.GeoDataFrame(hospitals,
    geometry=gpd.points_from_xy(hospitals.longitude, hospitals.latitude), crs=GEO_CRS).to_crs(METRIC_CRS)
metric = tracts.to_crs(METRIC_CRS)
# Interior representative points prevent centroids falling outside irregular tract polygons.
rep = metric.geometry.representative_point()
hxy = np.column_stack((hosp_gdf.geometry.x.to_numpy(), hosp_gdf.geometry.y.to_numpy()))
rxy = np.column_stack((rep.x.to_numpy(), rep.y.to_numpy()))
# Small inventory: exact Euclidean minimum over all recorded AZ OPEN facilities.
dmat = np.sqrt(((rxy[:,None,:] - hxy[None,:,:])**2).sum(axis=2))
nearest_idx = dmat.argmin(axis=1)
tracts['nearest_open_km'] = dmat[np.arange(len(tracts)), nearest_idx] / 1000.0
nearest = hospitals.iloc[nearest_idx].reset_index(drop=True)
tracts['nearest_hospital_id'] = nearest.hospital_id.to_numpy()
tracts['nearest_hospital_type'] = nearest.type.fillna('').to_numpy()
tracts['rep_lon'] = rep.x.to_numpy()
tracts['rep_lat'] = rep.y.to_numpy()

# Quantiles are county distributions (linear pandas quantile); >= includes ties.
cutoffs = {}
for q in (0.70, 0.75, 0.80):
    cutoffs[q] = (float(tracts.poverty_rate.quantile(q)), float(tracts.nearest_open_km.quantile(q)))
    tracts[f'high_poverty_p{int(q*100)}'] = tracts.poverty_rate >= cutoffs[q][0]
    tracts[f'low_proximity_p{int(q*100)}'] = tracts.nearest_open_km >= cutoffs[q][1]
    tracts[f'screen_p{int(q*100)}'] = tracts[f'high_poverty_p{int(q*100)}'] & tracts[f'low_proximity_p{int(q*100)}']

# Build geometric adjacency once. Queen includes any point/line touch; rook requires >1m shared edge.
polys = list(metric.geometry)
queen_pairs, rook_pairs = [], []
for i in range(len(polys)):
    for j in range(i+1, len(polys)):
        if polys[i].touches(polys[j]):
            queen_pairs.append((i,j))
            shared_m = polys[i].boundary.intersection(polys[j].boundary).length
            if shared_m > ROOK_MIN_SHARED_M:
                rook_pairs.append((i,j))

def components(mask, rule='rook'):
    """Return deterministic component membership; isolated selected tracts retained."""
    ids = list(np.flatnonzero(mask.to_numpy()))
    graph = nx.Graph(); graph.add_nodes_from(ids)
    for i,j in (rook_pairs if rule == 'rook' else queen_pairs):
        if mask.iloc[i] and mask.iloc[j]: graph.add_edge(i,j)
    comps = [sorted(c, key=lambda i: tracts.iloc[i].GEOID) for c in nx.connected_components(graph)]
    return sorted(comps, key=lambda c: (-len(c), min(tracts.iloc[i].GEOID for i in c)))

base_comps = components(tracts.screen_p75, 'rook')
# Robustness membership by alternate paired thresholds; attach each component's full tract list.
def component_map(q, rule='rook'):
    col=f'screen_p{int(q*100)}'; comps=components(tracts[col], rule)
    mp={}
    for k,comp in enumerate(comps,1):
        label='|'.join(tracts.iloc[comp].GEOID.tolist())
        for i in comp: mp[i]=(k,label,len(comp),float(tracts.iloc[comp].total_population_est.sum()))
    return mp, comps
map70, comps70=component_map(.70)
map80, comps80=component_map(.80)
queen75=components(tracts.screen_p75, 'queen')

# Deterministic component IDs; include singleton components as clusters.
tracts['cluster_id'] = ''
tracts['cluster_size'] = 0
tracts['cluster_population_est'] = np.nan
summaries=[]
for n,comp in enumerate(base_comps,1):
    cid=f'C{n:02d}'
    rows=tracts.iloc[comp]
    tracts.loc[rows.index,'cluster_id']=cid
    tracts.loc[rows.index,'cluster_size']=len(comp)
    pop=float(rows.total_population_est.sum())
    tracts.loc[rows.index,'cluster_population_est']=pop
    i70={map70[i][1] for i in comp if i in map70}
    i80={map80[i][1] for i in comp if i in map80}
    summaries.append({
      'cluster_id':cid,'n_tracts':len(comp),'tract_geoids':'|'.join(rows.GEOID.tolist()),
      'tract_names':'|'.join(rows.NAMELSAD.tolist()),
      'population_est':int(rows.total_population_est.sum()),
      'poverty_universe_est':int(rows.poverty_universe_est.sum()),
      'below_poverty_est':int(rows.below_poverty_est.sum()),
      'group_poverty_rate':float(rows.below_poverty_est.sum()/rows.poverty_universe_est.sum()),
      'mean_tract_poverty_rate':float(rows.poverty_rate.mean()),
      'median_nearest_open_km':float(rows.nearest_open_km.median()),
      'min_nearest_open_km':float(rows.nearest_open_km.min()),
      'max_nearest_open_km':float(rows.nearest_open_km.max()),
      'rep_point_centroid_lon':float(rows.rep_lon.mean()),'rep_point_centroid_lat':float(rows.rep_lat.mean()),
      'p70_component_geoid_sets':' ; '.join(sorted(i70)),
      'p80_component_geoid_sets':' ; '.join(sorted(i80)),
      'all_base_members_selected_p70':bool(all(i in map70 for i in comp)),
      'all_base_members_selected_p80':bool(all(i in map80 for i in comp)),
      'queen_component_count_for_members':len({frozenset(c) for c in queen75 if set(c).intersection(comp)}),
    })

# Selected tract layer only, with key indicators; coordinates are geographic in output.
selected = tracts[tracts.screen_p75].copy()
selected = selected.drop(columns=['total_population_est','poverty_universe_est','below_poverty_est'], errors='ignore')
selected.to_file(OUT/'clusters.gpkg', layer='clusters', driver='GPKG', index=False)
pd.DataFrame(summaries).to_csv(OUT/'cluster_summary.csv', index=False)

# Machine-readable run facts for easy independent validation.
print('Pinal tracts:',len(tracts),'selected p75:',int(tracts.screen_p75.sum()),'components:',len(base_comps))
print('cutoffs:',{f'p{int(q*100)}':{'poverty_rate':round(v[0],6),'nearest_km':round(v[1],3)} for q,v in cutoffs.items()})
print('adjacency pairs: queen=',len(queen_pairs),'rook=',len(rook_pairs), 'corner/short-only=',len(queen_pairs)-len(rook_pairs))
print(pd.DataFrame(summaries)[['cluster_id','n_tracts','tract_geoids','population_est','below_poverty_est','median_nearest_open_km','p70_component_geoid_sets','p80_component_geoid_sets']].to_string(index=False))
print('Sensitivity selected/components:',{f'p{int(q*100)}':(int(tracts[f'screen_p{int(q*100)}'].sum()),len(components(tracts[f'screen_p{int(q*100)}'],'rook'))) for q in (.70,.75,.80)},
      'queen75_components=',len(queen75))
'''
(ws/'analysis.py').write_text(script)
print('saved',ws/'analysis.py')