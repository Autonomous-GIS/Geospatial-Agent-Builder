#!/usr/bin/env python3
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
    clipped=[]
    boundary_lengths=[]
    raw_lengths=[]
    oncounty=[]
    geom_keys=[]
    for i in ids:
        line=roads.geometry.iloc[i]
        inter=line.intersection(poly)
        ilen=inter.length
        if ilen>0:
            used_road_idxs.add(int(i))
            clipped.append((i,ilen))
            raw_lengths.append(line.length)
            boundary_lengths.append(line.intersection(poly.boundary).length)
            oncounty.append(str(roads.county_geoid.iloc[i])=='04013')
            geom_keys.append(line.wkb)
    area=poly.area
    aland=float(t.ALAND) if pd.notna(t.ALAND) else np.nan
    inside=sum(v for _,v in clipped)
    raw=sum(raw_lengths)
    boundary=sum(boundary_lengths)
    local=sum(v for (i,v),islocal in zip(clipped,oncounty) if islocal)
    unique_by_geom={}
    for key,(_,v) in zip(geom_keys,clipped): unique_by_geom.setdefault(key,v)
    unique_geom_length=sum(unique_by_geom.values())
    records.append({
        'GEOID':t.GEOID,'NAMELSAD':t.NAMELSAD,
        'tract_area_km2':area/1e6,'census_ALAND_km2':aland/1e6,
        'area_vs_ALAND_pct':(area/aland-1)*100 if aland else np.nan,
        'clipped_road_km':inside/1000,'clipped_density_km_per_km2':inside*1000/area if area else np.nan,
        'whole_intersecting_feature_km':raw/1000,
        'whole_feature_density_km_per_km2':raw*1000/area if area else np.nan,
        'boundary_overlap_road_km':boundary/1000,
        'clipped_density_county_geoid_04013':local*1000/area if area else np.nan,
        'exact_duplicate_excess_road_km':(inside-unique_geom_length)/1000,
        'density_after_exact_geometry_dedup_sensitivity':unique_geom_length*1000/area if area else np.nan,
        'half_boundary_allocated_density_sensitivity':(inside-boundary/2)*1000/area if area else np.nan,
        'intersecting_line_features':len(clipped),
        'intersecting_features_attributed_04013':int(sum(oncounty)),
        'tract_geometry_type':poly.geom_type,'tract_geometry_valid':bool(poly.is_valid),
        '_area_m2':area
    })
df=pd.DataFrame(records)
# Projection sensitivity against CONUS Albers equal-area. Recompute intersections
# from identically sourced features so both length and polygon area use the alternate CRS.
alt_tracts=tracts.to_crs('EPSG:5070').reset_index(drop=True)
alt_roads=roads.to_crs('EPSG:5070')
alt_sidx=alt_roads.sindex
alt_density=[]
for _,t_alt in alt_tracts.iterrows():
    ii=alt_sidx.query(t_alt.geometry,predicate='intersects')
    length=sum(alt_roads.geometry.iloc[i].intersection(t_alt.geometry).length for i in ii)
    alt_density.append({'GEOID':t_alt.GEOID,'density_EPSG5070_sensitivity':length*1000/t_alt.geometry.area if t_alt.geometry.area else np.nan})
df=df.merge(pd.DataFrame(alt_density),on='GEOID',how='left',validate='one_to_one')
df['EPSG5070_density_change_pct']=(df.density_EPSG5070_sensitivity/df.clipped_density_km_per_km2-1)*100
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
# Partition/conservation check: dissolve tracts and measure the same road features
# once over the tract union. Any sum-of-tracts excess is boundary-aligned linework
# allocated to both adjacent closed polygons (assuming nonoverlapping tract interiors).
tract_union=tracts.geometry.union_all()
union_ids=np.asarray(sidx.query(tract_union,predicate='intersects'),dtype=int)
union_covered_m=sum(roads.geometry.iloc[i].intersection(tract_union).length for i in union_ids)
tract_sum_m=float(df.clipped_road_km.sum()*1000)
boundary_allocation_excess_m=tract_sum_m-union_covered_m
# output tidy tract table, sorted by clipped density descending
outcols=[c for c in df.columns if not c.startswith('_')]
df=df.sort_values('clipped_density_km_per_km2',ascending=False)[outcols]
df.to_csv(os.path.join(OUT,'results.csv'),index=False,float_format='%.6f')
# Print machine-readable summary for constructing the interpretation note.
summary={
 'tract_count':len(df),'roads_total_AZ':len(roads),'relevant_road_features':len(relevant),
 'relevant_exact_duplicate_geometry_groups':dup_geom_n,'features_in_duplicate_groups':dup_records,'duplicate_extra_features':dup_extra_n,
 'projection_sensitivity':{'max_abs_change_pct':float(df.EPSG5070_density_change_pct.abs().max()),'median_abs_change_pct':float(df.EPSG5070_density_change_pct.abs().median()),'epsg5070_top5':df.nlargest(5,'density_EPSG5070_sensitivity')[['GEOID','density_EPSG5070_sensitivity']].to_dict('records')},
 'clipped_density':{'median':float(df.clipped_density_km_per_km2.median()),'p90':float(df.clipped_density_km_per_km2.quantile(.90)),'p95':float(df.clipped_density_km_per_km2.quantile(.95)),'p99':float(df.clipped_density_km_per_km2.quantile(.99)),'max':float(df.clipped_density_km_per_km2.max()),'max_robust_flag_n':int(df.clipped_robust_high_flag.sum())},
 'tract_area':{'min':float(df.tract_area_km2.min()),'median':float(df.tract_area_km2.median()),'bottom_decile_n':int(df.small_area_bottom_decile.sum())},
 'area_ALAND_pct_abs_median':float(df.area_vs_ALAND_pct.abs().median()),'area_ALAND_pct_abs_max':float(df.area_vs_ALAND_pct.abs().max()),
 'whole_feature_density':{'median':float(df.whole_feature_density_km_per_km2.median()),'max':float(df.whole_feature_density_km_per_km2.max())},
 'top10':df.head(10).to_dict('records'),
 'whole_feature_top10':df.sort_values('whole_feature_density_km_per_km2',ascending=False).head(10)[['GEOID','NAMELSAD','whole_feature_density_km_per_km2','clipped_density_km_per_km2','tract_area_km2']].to_dict('records'),
 'county_attribution_difference_max_density_delta':float((df.clipped_density_km_per_km2-df.clipped_density_county_geoid_04013).max()),
 'exact_duplicate_excess_km_total':float(df.exact_duplicate_excess_road_km.sum()),
 'largest_exact_duplicate_density_impact':float((df.clipped_density_km_per_km2-df.density_after_exact_geometry_dedup_sensitivity).max()),
 'top10_dedup_sensitivity':df.head(10)[['GEOID','clipped_density_km_per_km2','density_after_exact_geometry_dedup_sensitivity','exact_duplicate_excess_road_km','half_boundary_allocated_density_sensitivity']].to_dict('records'),
 'boundary_overlap_road_km_total':float(df.boundary_overlap_road_km.sum()),
 'clipped_road_km_total_by_tract':float(df.clipped_road_km.sum()),
 'road_km_in_dissolved_tract_union':union_covered_m/1000,
 'tract_sum_excess_vs_union_km':boundary_allocation_excess_m/1000,
 'tract_sum_excess_vs_union_pct':boundary_allocation_excess_m/tract_sum_m*100 if tract_sum_m else None
}
import json
with open(os.path.join(OUT,'diagnostic_summary.json'),'w') as f: json.dump(summary,f,indent=2)
print(json.dumps(summary,indent=2))
