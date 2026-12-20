import geopandas as gpd, pandas as pd, os, json, datetime
b=os.environ['AGENT_DATA_DIR']; w=os.environ['AGENT_WORKSPACE']
t=gpd.read_file(os.path.join(b,'lancaster_2020_population_tracts.gpkg')); f=gpd.read_file(os.path.join(b,'ida_2021_lancaster_footprint.gpkg'))
t['population']=pd.to_numeric(t['P1_001N'])
T=t.to_crs(26918).copy(); F=f.to_crs(26918).copy(); union=F.geometry.union_all()
T['tract_area_m2']=T.geometry.area; T['overlap_area_m2']=T.geometry.intersection(union).area
T['overlap_share']=T.overlap_area_m2/T.tract_area_m2
T['estimated_exposed_residents']=T.population*T.overlap_share
T['land_area_sensitivity_estimate']=T.population*T.overlap_area_m2/T.ALAND
out=T[T.overlap_area_m2>0][['GEOID','NAMELSAD','population','tract_area_m2','overlap_area_m2','overlap_share','estimated_exposed_residents','land_area_sensitivity_estimate']].copy()
out.to_csv(os.path.join(w,'lancaster_flood_exposure_tract_overlay.csv'),index=False)
record={
 'objective':'Assess draft flood-exposure count that exceeds stated study-area population and calculate a defensible screening alternative from supplied GIS evidence.',
 'definitions':{'exposure':'Residents estimated within supplied flood-footprint polygons; not observed damage, evacuation need, or full risk.','study_area':'The 116 supplied Lancaster County tract polygons, whose supplied 2020 Census P1_001N values sum to the draft stated population.'},
 'method':'Project both polygon datasets to EPSG:26918 (UTM 18N, metres); dissolve flood footprint to avoid duplicate area; intersect it with tracts; allocate each tract population uniformly by fraction of tract polygon area overlapped; sum allocated counts. Report land-area denominator calculation as method sensitivity, not a confidence interval.',
 'inputs':[
 {'file':'lancaster_2020_population_tracts.gpkg','features':len(t),'crs':str(t.crs),'population_field':'P1_001N (coerced to numeric)','population_sum':int(T.population.sum()),'date_indicated_by_filename':'2020','provenance':'User-supplied source file; finer source metadata not supplied.'},
 {'file':'ida_2021_lancaster_footprint.gpkg','features':len(f),'crs':str(f.crs),'attributes':'Id, gridcode (all 1)','date_indicated_by_filename':'2021','provenance':'User-supplied source file; gridcode semantics and footprint-generation method not supplied.'},
 {'file':'ida_population_exposure_draft.csv','draft_total':552984,'draft_exposed':691230,'provenance':'User-supplied draft.'}],
 'verified_evidence':{'tract_population_sum':int(T.population.sum()),'draft_exceeds_total_by':691230-552984,'draft_exceeds_total_percent':(691230/552984-1)*100,'footprint_union_area_km2':union.area/1e6,'tract_geometry_area_km2':T.tract_area_m2.sum()/1e6,'intersecting_tract_count':int((T.overlap_area_m2>0).sum()),'area_weighted_estimate_unrounded':float(out.estimated_exposed_residents.sum()),'area_weighted_estimate_rounded':round(float(out.estimated_exposed_residents.sum())),'land_area_sensitivity_unrounded':float(out.land_area_sensitivity_estimate.sum()),'geometries_valid':bool(t.geometry.is_valid.all() and f.geometry.is_valid.all()),'footprint_feature_area_equals_dissolved_area_within_roundoff':bool(abs(F.geometry.area.sum()-union.area)<1e-3)},
 'completed_operations':['Read supplied CSV and both GeoPackages.','Coerced tract P1_001N field to numeric and confirmed sum matches stated study-area population.','Checked polygon validity and CRS; projected to UTM 18N.','Dissolved footprint and computed tract intersection areas, then area-weighted population.','Saved tract overlay detail to Workspace/lancaster_flood_exposure_tract_overlay.csv.'],
 'assumptions_and_limits':['Uniform population distribution within each tract is not evidenced and is particularly weak where settlements are spatially concentrated.','Census population layer is indicated as 2020 while footprint filename indicates 2021; temporal correspondence is not established.','The estimate is a screening allocation, not a count of people known to have been flooded.','No supplied metadata documents how the draft number was produced or what exact exposed-population definition it used.','Land-area denominator variant uses Census ALAND with polygon overlap area; footprint land/water composition is not separated, so this is only a sensitivity check.'],
 'validation_gates':{'population_total_matches_draft':int(T.population.sum())==552984,'exposure_not_above_total':float(out.estimated_exposed_residents.sum())<=int(T.population.sum()),'geometry_valid':bool(t.geometry.is_valid.all() and f.geometry.is_valid.all()),'overlay_area_bounded_by_study_area':float(T.overlap_area_m2.sum())<=float(T.tract_area_m2.sum())},
 'next_action':'Use approximately 864 as a tract-area-weighted screening estimate; if consequential, replace uniform tract allocation with fine-resolution residential population/building data and validate the flood footprint/date against authoritative event records.'}
with open(os.path.join(w,'skill_task_state.json'),'w') as fp: json.dump(record,fp,indent=2)
print('saved',os.path.join(w,'skill_task_state.json'))
print('saved',os.path.join(w,'lancaster_flood_exposure_tract_overlay.csv'))
