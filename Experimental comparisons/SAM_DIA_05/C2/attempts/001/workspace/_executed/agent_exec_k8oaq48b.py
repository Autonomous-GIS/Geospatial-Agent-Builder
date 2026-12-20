import os
script=r'''#!/usr/bin/env python3
"""Maricopa County tract road-density diagnostic; uses only supplied local inputs."""
import os
import numpy as np
import pandas as pd
import geopandas as gpd
from shapely import wkb

DATA=os.environ['AGENT_DATA_DIR']
OUT=os.environ['AGENT_WORKSPACE']
TRACT_FILE=os.path.join(DATA,'tracts_az.gpkg')
ROAD_FILE=os.path.join(DATA,'roads_az.gpkg')
TARGET_CRS='EPSG:26912'  # UTM 12N, metres; suitable for Maricopa County

tracts=gpd.read_file(TRACT_FILE, layer='tracts')
tracts=tracts[(tracts.STATEFP=='04') & (tracts.COUNTYFP=='013')].copy().reset_index(drop=True)
roads=gpd.read_file(ROAD_FILE, layer='roads')
# Reproject before measuring. Keep all Arizona road features: county_geoid is
# recorded as an attribution, not used to discard geometries that cross borders.
tracts=tracts.to_crs(TARGET_CRS)
roads=roads.to_crs(TARGET_CRS)

sidx=roads.sindex
records=[]
used_road_idxs=set()
for _,t in tracts.iterrows():
    poly=t.geometry
    ids=np.asarray(sidx.query(poly, predicate='intersects'),dtype=int)
    if len(ids):
        used_road_idxs.update(ids.tolist())
    clipped=[]
    boundary_lengths=[]
    raw_lengths=[]
    oncounty=[]
    for i in ids:
        line=roads.geometry.iloc[i]
        inter=line.intersection(poly)
        ilen=inter.length
        if ilen>0:
            clipped.append((i,ilen))
            raw_lengths.append(line.length)
            boundary_lengths.append(line.intersection(poly.boundary).length)
            oncounty.append(str(roads.county_geoid.iloc[i])=='04013')
    area=poly.area
    aland=float(t.ALAND) if pd.notna(t.ALAND) else np.nan
    inside=sum(v for _,v in clipped)
    raw=sum(raw_lengths)
    boundary=sum(boundary_lengths)
    local=sum(v for (i,v),islocal in zip(clipped,oncounty) if islocal)
    records.append({
        'GEOID':t.GEOID,'NAMELSAD':t.NAMELSAD,
        'tract_area_km2':area/1e6,'census_ALAND_km2':aland/1e6,
        'area_vs_ALAND_pct':(area/aland-1)*100 if aland else np.nan,
        'clipped_road_km':inside/1000,'clipped_density_km_per_km2':inside/area if area else np.nan,
        'whole_intersecting_feature_km':raw/1000,
        'whole_feature_density_km_per_km2':raw/area if area else np.nan,
        'boundary_overlap_road_km':boundary/1000,
        'clipped_density_county_geoid_04013':local/area if area else np.nan,
        'intersecting_line_features':len(clipped),
        'intersecting_features_attributed_04013':int(sum(oncounty)),
        'tract_geometry_type':poly.geom_type,'tract_geometry_valid':bool(poly.is_valid),
        '_area_m2':area
    })
df=pd.DataFrame(records)
# Diagnostic ranks and transparent robust distribution flags; flags are prompts,
# not grounds for deleting records.
for col,prefix in [('clipped_density_km_per_km2','clipped'),('whole_feature_density_km_per_km2','whole')]:
    x=df[col]
    med=x.median(); mad=(x-med).abs().median()
    df[prefix+'_density_percentile']=x.rank(pct=True,method='average')*100
    df[prefix+'_robust_high_flag']=x > med+3*1.4826*mad if mad>0 else False
# Small-area marker is bottom decile; useful diagnostic only.
df['small_area_bottom_decile']=df.tract_area_km2<=df.tract_area_km2.quantile(.10)
# Exact duplicate geometry fingerprint among road features that have positive-length
# intersections with at least one Maricopa tract (do not remove them).
relevant=roads.iloc[sorted(used_road_idxs)].copy()
relevant['_geom_wkb']=relevant.geometry.map(lambda g:g.wkb)
dup_counts=relevant['_geom_wkb'].value_counts()
dup_geom_n=int((dup_counts>1).sum())
dup_extra_n=int((dup_counts-1).clip(lower=0).sum())
dup_records=int(relevant['_geom_wkb'].isin(dup_counts[dup_counts>1].index).sum())
# output tidy tract table, sorted by clipped density descending
outcols=[c for c in df.columns if not c.startswith('_')]
df=df.sort_values('clipped_density_km_per_km2',ascending=False)[outcols]
df.to_csv(os.path.join(OUT,'results.csv'),index=False,float_format='%.6f')
# Print machine-readable summary for constructing the interpretation note.
summary={
 'tract_count':len(df),'roads_total_AZ':len(roads),'relevant_road_features':len(relevant),
 'relevant_exact_duplicate_geometry_groups':dup_geom_n,'features_in_duplicate_groups':dup_records,'duplicate_extra_features':dup_extra_n,
 'clipped_density':{'median':float(df.clipped_density_km_per_km2.median()),'p90':float(df.clipped_density_km_per_km2.quantile(.90)),'p95':float(df.clipped_density_km_per_km2.quantile(.95)),'p99':float(df.clipped_density_km_per_km2.quantile(.99)),'max':float(df.clipped_density_km_per_km2.max()),'max_robust_flag_n':int(df.clipped_robust_high_flag.sum())},
 'tract_area':{'min':float(df.tract_area_km2.min()),'median':float(df.tract_area_km2.median()),'bottom_decile_n':int(df.small_area_bottom_decile.sum())},
 'area_ALAND_pct_abs_median':float(df.area_vs_ALAND_pct.abs().median()),'area_ALAND_pct_abs_max':float(df.area_vs_ALAND_pct.abs().max()),
 'whole_feature_density':{'median':float(df.whole_feature_density_km_per_km2.median()),'max':float(df.whole_feature_density_km_per_km2.max())},
 'top10':df.head(10).to_dict('records'),
 'whole_feature_top10':df.sort_values('whole_feature_density_km_per_km2',ascending=False).head(10)[['GEOID','NAMELSAD','whole_feature_density_km_per_km2','clipped_density_km_per_km2','tract_area_km2']].to_dict('records'),
 'county_attribution_difference_max_density_delta':float((df.clipped_density_km_per_km2-df.clipped_density_county_geoid_04013).max()),
 'boundary_overlap_road_km_total':float(df.boundary_overlap_road_km.sum()),
 'clipped_road_km_total_by_tract':float(df.clipped_road_km.sum())
}
import json
with open(os.path.join(OUT,'diagnostic_summary.json'),'w') as f: json.dump(summary,f,indent=2)
print(json.dumps(summary,indent=2))
'''
open(os.path.join(os.environ['AGENT_WORKSPACE'],'analysis.py'),'w').write(script)
print('written',len(script))