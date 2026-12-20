import os, json, math
from pathlib import Path
import geopandas as gpd, pandas as pd
D=Path(os.environ['AGENT_DATA_DIR']); W=Path(os.environ['AGENT_WORKSPACE'])
f0=gpd.read_file(D/'ida_2021_lancaster_footprint.gpkg'); t0=gpd.read_file(D/'lancaster_2020_population_tracts.gpkg')
f=f0.to_crs('EPSG:26918'); t=t0.to_crs('EPSG:26918')
fu=f.geometry.union_all(); tu=t.geometry.union_all()
pop=pd.to_numeric(t.P1_001N,errors='coerce')
rows=[]
for i,r in t.iterrows():
 inter=r.geometry.intersection(fu)
 ia=inter.area
 if ia>1e-6:
  fraction=ia/r.geometry.area
  rows.append({'GEOID':r.GEOID,'NAMELSAD':r.NAMELSAD,'population_2020_P1_001N':int(pop.loc[i]),'tract_area_km2':r.geometry.area/1e6,'footprint_overlap_km2':ia/1e6,'tract_area_fraction_in_footprint':fraction,'area_weighted_exposed_population':int(pop.loc[i])*fraction})
df=pd.DataFrame(rows)
totalpop=int(pop.sum()); ext=df.area_weighted_exposed_population.sum(); overlaptractpop=int(df.population_2020_P1_001N.sum())
assert t.GEOID.nunique()==len(t)==116
assert pop.notna().all() and (pop>=0).all()
assert t.geometry.is_valid.all() and f.geometry.is_valid.all()
assert abs(f.geometry.area.sum()-fu.area)<1e-5
assert abs((fu.difference(tu)).area)<1e-3
assert abs(df.footprint_overlap_km2.sum()-fu.area/1e6)<1e-8
assert ext <= overlaptractpop <= totalpop
assert totalpop==552984
assert 691230==1.25*totalpop
# Compare spatial overlay/direct per feature intersection accumulated after unioning at tract level. Independent value via GeoPandas overlay then dissolve by tract to avoid duplicates.
inter=gpd.overlay(t[['GEOID','geometry']],gpd.GeoDataFrame(geometry=[fu],crs=t.crs),how='intersection',keep_geom_type=True)
area_overlay=inter.geometry.area.sum()
assert abs(area_overlay-df.footprint_overlap_km2.sum()*1e6)<1e-3
# write outputs
csv=W/'ida_tract_area_weighted_exposure.csv'; df.to_csv(csv,index=False,float_format='%.6f')
summary={
 'estimate_residents_unrounded':float(ext),'estimate_residents_rounded_nearest_person':int(round(ext)),
 'study_area_population':totalpop,'fraction_of_study_area_population':float(ext/totalpop),
 'tracts_intersecting':len(df),'population_in_intersecting_tracts':overlaptractpop,
 'intersection_tract_population_screening_ceiling':overlaptractpop,
 'flood_footprint_union_area_km2':float(fu.area/1e6),
 'crs_analysis':'EPSG:26918 (NAD83 / UTM zone 18N)',
 'source_footprint':'ida_2021_lancaster_footprint.gpkg; 29 polygons, gridcode=1 for all features',
 'source_population':'lancaster_2020_population_tracts.gpkg; 116 Lancaster County tracts; P1_001N sum 552984',
 'method':'tract-level area-weighted areal interpolation: 2020 tract population × (tract area intersecting union of footprint / full tract geometry area); summed over tracts',
 'assumption':'uniform population distribution within each tract geometry; footprint treated as the supplied exposure footprint; no residential/building distribution or depth data supplied',
 'draft_inconsistency':{'draft':691230,'total':totalpop,'excess':691230-total,'ratio':691230/totalpop,'percent_over_total':(691230/totalpop-1)*100,'exactly_125_percent_of_total':True},
 'validation':{'tract_geoid_unique':True,'all_pop_values_numeric':True,'valid_geometries':True,'footprint_polygons_union_area_equals_sum':True,'footprint_covered_by_tract_union':True,'intersection_area_reconciles_to_footprint_union':True,'independent_overlay_area_reconciles':True},
 'tract_estimates_csv':csv.name
}
(W/'ida_exposure_assessment_summary.json').write_text(json.dumps(summary,indent=2))
# factual task state
state={'objective':'Assess the draft flood-exposure estimate that exceeds the supplied study-area population; derive a defensible alternative from supplied geographic evidence.',
'definitions':{'exposure':'residents spatially co-located with the supplied Ida footprint; screening estimate, not observed affected/damaged people','study_area':'116 Lancaster County census tracts represented in supplied tract layer','population':'2020 tract P1_001N; total 552,984'},
'method':'Reproject footprint (EPSG:4326) and tracts (EPSG:4269) to EPSG:26918; union footprint; intersect each tract; compute population × intersected-area/full-tract-area; sum.',
'required_inputs':[{'path':str(D/'ida_2021_lancaster_footprint.gpkg'),'observed':'29 valid polygon features, gridcode=1; no overlap area beyond floating precision','date_or_unit':'filename indicates 2021; area in projected m²/km²'}, {'path':str(D/'lancaster_2020_population_tracts.gpkg'),'observed':'116 unique tract polygons, all Lancaster County; P1_001N numeric total 552984','date_or_unit':'2020 tract population count'}, {'path':str(D/'ida_population_exposure_draft.csv'),'observed':'draft 691230 vs study area total 552984','date_or_unit':'residents'}],
'verified_evidence_artifacts':[str(csv),str(W/'ida_exposure_assessment_summary.json')],
'completed_operations':['validated unique tracts, population totals, geometry validity and CRS','checked footprint union and coverage against tract union','computed five tract overlaps and area-weighted exposure','validated area reconciliation independently using overlay'],
'findings':{'draft_exceeds_total_by':138246,'draft_is':1.25,'alternative_area_weighted_estimate':float(ext),'tract_overlap_population_screening_ceiling':overlaptractpop,'footprint_union_area_km2':fu.area/1e6},
'unresolved_assumptions':['Uniform within-tract population distribution; actual residential/building population distribution unavailable','No footprint semantics/depth/timing metadata beyond supplied layer filename/field values; treat as footprint only','Draft-generation method not provided; cause of its excess cannot be identified'],
'validation_gates':{'population_sum_matches_draft_denominator':totalpop==552984,'alternative_not_over_total':ext<=totalpop,'overlay_area_conserves':abs(area_overlay-df.footprint_overlap_km2.sum()*1e6)<1e-3},
'next_action':'Report the draft as internally inconsistent, provide approximately 864 (~860) area-weighted residents as a screening alternative, and distinguish verified error from unverified cause.'}
(W/'skill_task_state.json').write_text(json.dumps(state,indent=2))
print(df.to_string(index=False))
print('\nSUMMARY',json.dumps(summary,indent=2))
print('task state saved',W/'skill_task_state.json')