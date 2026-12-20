#!/usr/bin/env python3
"""Assemble 50 GIS evaluation input folders for the ten EXISTING MANUAL agents.

Does NOT construct agents, run the LLM, claim scientific acceptance, or fabricate
observed datasets. Source data must be obtained using the paired downloader.
Creates real-data-derived diagnostics and explicitly hypothetical scenarios.
All generated files stay under Benchmark/data/ (gitignored); reference/audit
facts stay under private/, never in agent-visible inputs.

Commands:
  self-test
  build                       # regenerate only derived fixtures and package folders
  audit                       # summarize data gaps and verify available packages
  manual-preflight            # run offline tests on the ten existing manual agents
  print-run --task CART_SEL_01 --questions /private/questions.json
"""
from __future__ import annotations
import argparse
from collections import Counter
from dataclasses import dataclass
from datetime import datetime, timezone
import hashlib
import json
import math
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

HERE=Path(__file__).resolve().parent
REPO=HERE.parents[1]
DATA=HERE/'data'
DOMAINS=['CART','DPM','SPA','MOD','WEB','URB','HYD','ENV','PHL','DIS']
KINDS=['SEL','PAR','WRK','DIA','VAL']
BENCHMARK_VARIANT='manual50_fasttrack_2026_11_12_v2_acs_nta'
AGENTS={
 'CART':'Specialized Agents/GIS Core Agents/cartography_agent.py',
 'DPM':'Specialized Agents/GIS Core Agents/data_management_agent.py',
 'SPA':'Specialized Agents/GIS Core Agents/spatial_analysis_agent.py',
 'MOD':'Specialized Agents/GIS Core Agents/spatial_modeling_agent.py',
 'WEB':'Specialized Agents/GIS Core Agents/web_gis_agent.py',
 'URB':'Specialized Agents/GIS Application Agents/urban_planning_agent.py',
 'HYD':'Specialized Agents/GIS Application Agents/hydrology_agent.py',
 'ENV':'Specialized Agents/GIS Application Agents/environmental_science_agent.py',
 'PHL':'Specialized Agents/GIS Application Agents/public_health_agent.py',
 'DIS':'Specialized Agents/GIS Application Agents/disaster_management_agent.py'
}
BASE={
 'bk_nta':'prepared/nta_brooklyn.gpkg','qn_nta':'prepared/nta_queens.gpkg',
 'bx_nta':'prepared/nta_bronx.gpkg','bk_acs':'prepared/acs_tracts_brooklyn.gpkg',
 'qn_acs':'prepared/acs_tracts_queens.gpkg','bx_acs':'prepared/acs_tracts_bronx.gpkg',
 'bk_school':'prepared/schools_brooklyn.gpkg','qn_school':'prepared/schools_queens.gpkg',
 'bx_school':'prepared/schools_bronx.gpkg','bk_fac':'prepared/facilities_brooklyn.csv',
 'bx_fac':'prepared/facilities_bronx.csv','parks_raw':'prepared/parks_all_properties_repaired.gpkg',
 'places_nyc':'prepared/places_nyc_tracts.csv','places_bk':'prepared/places_tracts_brooklyn.gpkg',
 'places_qn':'prepared/places_tracts_queens.gpkg','places_bx':'prepared/places_tracts_bronx.gpkg',
 'epa_raw':'prepared/epa_pm25_2024_panjny_candidate_rows.csv',
 'lan_pop':'prepared/lancaster_2020_population_tracts.gpkg',
 'lan_school':'prepared/schools_lancaster_2021.gpkg',
 'gauge':'prepared/conestoga_gauge_daily_2021.csv',
}
# Derived fixture names are neutral. All diagnosis/truth metadata are PRIVATE.
DERIVED={
 'nta_bk':'bench50/derived/nta_population_brooklyn.gpkg','nta_qn':'bench50/derived/nta_population_queens.gpkg',
 'nta_bx':'bench50/derived/nta_population_bronx.gpkg',
 'park_nta':'bench50/derived/park_property_area_nta.gpkg',
 'park_polygons':'bench50/derived/park_property_footprints_nyc.gpkg',
 'school_summary_a':'bench50/derived/school_summary_a.gpkg','school_summary_b':'bench50/derived/school_summary_b.gpkg',
 'fac_summary_a':'bench50/derived/facility_inventory_a.csv','fac_summary_b':'bench50/derived/facility_inventory_b.csv',
 'fac_version_a':'bench50/derived/facility_snapshot_a.csv','fac_version_b':'bench50/derived/facility_snapshot_b.csv',
 'map_older_a':'bench50/derived/neighborhood_map_a.gpkg','map_older_b':'bench50/derived/neighborhood_map_b.gpkg',
 'map_review':'bench50/derived/park_space_draft_map.gpkg',
 'pm_obs':'bench50/derived/pm25_2024_eligible_monitors.gpkg','pm_unsampled':'bench50/derived/pm25_unsampled_locations.gpkg',
 'pm_surface':'bench50/derived/pm25_screen_grid.gpkg','pm_draft_a':'bench50/derived/pm25_candidate_a.gpkg',
 'pm_draft_b':'bench50/derived/pm25_candidate_b.gpkg','pm_model_eval':'bench50/derived/pm25_model_validation.csv',
 'web_data':'bench50/derived/web_service_features.geojson','web_map':'bench50/derived/web_map_features.geojson',
 'parcels':'bench50/derived/bronx_parcels.gpkg', 'urban_scenarios':'bench50/derived/bronx_housing_allocation_scenarios.csv',
 'urban_baseline':'bench50/derived/bronx_housing_population_allocated.gpkg',
 'urban_alt':'bench50/derived/bronx_housing_equal_nta_allocated.gpkg',
 'urban_draft':'bench50/derived/bronx_housing_allocation_draft.gpkg',
 'env_train':'bench50/derived/epa_2024_training_sites.gpkg',
 'env_holdout':'bench50/derived/epa_2024_withheld_sites.gpkg',
 'env_k4':'bench50/derived/epa_2024_idw_4_neighbors.tif',
 'env_k8':'bench50/derived/epa_2024_idw_8_neighbors.tif',
 'env_biased':'bench50/derived/epa_2024_screening_candidate_b.tif',
 'env_methods':'bench50/derived/epa_2024_interpolation_methods.csv',
 'outlet':'bench50/derived/conestoga_outlet.gpkg','storm':'bench50/derived/hydrology_storm_scenario.csv',
 'watershed_a':'bench50/derived/watershed_boundary_a.gpkg','watershed_b':'bench50/derived/watershed_boundary_b.gpkg',
 'hydro_sim':'bench50/derived/hydrology_daily_simulation.csv',
 'svi':'bench50/derived/svi_nyc_tracts.csv','health_summary_a':'bench50/derived/asthma_summary_a.csv',
 'health_summary_b':'bench50/derived/asthma_summary_b.csv','health_indicators':'bench50/derived/health_indicator_options.csv',
 'event_flood':'bench50/derived/ida_2021_lancaster_footprint.gpkg',
 'flood_sensitivity':'bench50/derived/ida_boundary_sensitivity.gpkg',
 'flood_draft':'bench50/derived/ida_population_exposure_draft.csv',
 'dem':'additional/H01_lancaster_dem.tif','wbd':'additional/H02_regional.gpkg',
 'fema':'additional/D02_regional.gpkg',
 'nlcd20':'additional/E02_NLCD_2020_harrisburg.tif',
 'nlcd24':'additional/E02_NLCD_2024_harrisburg.tif',
 'ndvi_2020':'bench50/derived/vegetation_2020.tif','ndvi_2024':'bench50/derived/vegetation_2024.tif',
 'ndvi_diff_a':'bench50/derived/vegetation_change_candidate_a.tif',
 'ndvi_diff_b':'bench50/derived/vegetation_change_candidate_b.tif',
 'landcover':'bench50/derived/landcover_2024_harrisburg.tif',
 'river_context':'bench50/derived/environment_study_area.gpkg',
 'env_reference_labels':'additional/independent_habitat_reference.gpkg',
 'scene20_red':'additional/E01_2020_1_SR_B4.tif',
 'scene20_nir':'additional/E01_2020_1_SR_B5.tif',
 'scene20_qa':'additional/E01_2020_1_QA_PIXEL.tif',
 'scene24_red':'additional/E01_2024_1_SR_B4.tif',
 'scene24_nir':'additional/E01_2024_1_SR_B5.tif',
 'scene24_qa':'additional/E01_2024_1_QA_PIXEL.tif',
 'scene20_alt_red':'additional/E01_2020_2_SR_B4.tif',
 'scene20_alt_nir':'additional/E01_2020_2_SR_B5.tif',
 'scene20_alt_qa':'additional/E01_2020_2_QA_PIXEL.tif',
 'scene24_alt_red':'additional/E01_2024_2_SR_B4.tif',
 'scene24_alt_nir':'additional/E01_2024_2_SR_B5.tif',
 'scene24_alt_qa':'additional/E01_2024_2_QA_PIXEL.tif',
 'ndvi20_alt':'bench50/derived/vegetation_alt_2020.tif',
 'ndvi24_alt':'bench50/derived/vegetation_alt_2024.tif',
 'web_draft':'bench50/derived/web_map_config.json',
 'cart_draft_a':'bench50/derived/brooklyn_older_draft_a.png',
 'cart_draft_b':'bench50/derived/brooklyn_older_draft_b.png',
 'cart_park_draft':'bench50/derived/brooklyn_park_space_draft.png',
}
ALIASES={**BASE,**DERIVED}
# Programmatic class of prerequisites for each of the five questions.
# No result marked independently correct based on file presence.
SPEC={
 'CART':[
  ['nta_bk'], ['nta_bk','nta_qn','park_nta'], ['nta_bk','park_nta'],
  ['map_older_a','map_older_b','nta_bk','cart_draft_a','cart_draft_b'],
  ['map_review','park_nta','cart_park_draft']],
 'DPM':[
  ['bk_fac','bk_school'],['fac_version_a','fac_version_b'],['bk_fac','bk_nta'],
  ['fac_summary_a','fac_summary_b','bk_fac'],['bk_fac','bk_nta']],
 'SPA':[
  ['nta_bk','park_nta','park_polygons'],['nta_bk','park_nta','park_polygons'],
  ['nta_bk','nta_qn','bk_school','qn_school'],
  ['school_summary_a','school_summary_b','bk_school','bk_nta'],['nta_bk','nta_qn']],
 'MOD':[
  ['pm_obs','pm_unsampled'],['pm_obs','pm_surface'],['pm_obs','pm_surface'],
  ['pm_obs','pm_draft_a','pm_draft_b'],['pm_obs','pm_model_eval']],
 'WEB':[
  ['bk_nta','bk_school','park_polygons'],['bk_nta','bk_school','park_polygons'],
  ['bk_nta','bk_school','bk_fac'],['web_data','web_map','web_draft'],
  ['bk_nta','bk_school','park_polygons']],
 'URB':[
  ['bx_nta','urban_scenarios','urban_baseline','urban_alt'],
  ['bx_nta','urban_scenarios','urban_baseline','urban_alt'],
  ['bx_nta','bx_school','urban_scenarios','urban_baseline','urban_alt'],
  ['urban_baseline','urban_draft','urban_scenarios'],
  ['bx_nta','bx_school','urban_scenarios','urban_baseline','urban_alt']],
 'HYD':[
  ['dem','wbd','outlet'],['wbd','storm'],['dem','wbd','outlet','gauge'],
  ['dem','outlet','watershed_a','watershed_b'],['gauge','hydro_sim']],
 'ENV':[
  ['epa_raw','pm_obs','pm_surface','env_methods'],
  ['env_train','env_k4','env_k8','env_methods'],
  ['pm_obs','env_train','env_k8','env_methods'],
  ['env_train','env_k8','env_biased','env_methods'],
  ['env_holdout','env_train','env_k8','env_methods']], # held-out measured sites, not same-surface training observations
 'PHL':[
  ['places_nyc','places_bk'],['places_nyc','health_indicators'],
  ['places_nyc','svi','places_bk','places_qn','places_bx'],
  ['health_summary_a','health_summary_b','places_nyc'],['svi','places_nyc']],
 'DIS':[
  ['event_flood','lan_pop','lan_school'],
  ['event_flood','flood_sensitivity','lan_pop','lan_school'],
  ['event_flood','lan_pop','lan_school','gauge'],
  ['event_flood','flood_draft','lan_pop'],
  ['fema','lan_pop']],
}


def utc():return datetime.now(timezone.utc).isoformat(timespec='seconds')
def checksum(path):
 h=hashlib.sha256()
 with open(path,'rb') as f:
  for block in iter(lambda:f.read(1024*1024),b''):h.update(block)
 return h.hexdigest()
def safe_json(obj):return json.dumps(obj,indent=2,ensure_ascii=False,default=str)+'\n'
def read_json(path):return json.loads(Path(path).read_text())
def numeric(df,name):
 import pandas as pd
 if name not in df:raise ValueError('Required numeric field missing: '+name)
 return pd.to_numeric(df[name],errors='coerce')

class Benchmark:
 def __init__(self,data):
  self.data=Path(data);self.derived=self.data/'bench50/derived';self.tasks=self.data/'bench50/tasks';
  self.private=self.data/'bench50/private';self.derived.mkdir(parents=True,exist_ok=True)
  self.private.mkdir(parents=True,exist_ok=True)
  self.results={};self.failures={};self.source_warnings={};self.invalid_aliases=set()
 def path(self,alias):return self.data/ALIASES[alias]
 def need(self,*aliases):
  for alias in aliases:
   p=self.path(alias)
   if not p.is_file() or p.stat().st_size==0:raise FileNotFoundError(f'{alias}: {p}')
  return [self.path(x) for x in aliases]
 def gpkg(self,gdf,alias):
  import geopandas as gpd
  if not isinstance(gdf,gpd.GeoDataFrame) or not len(gdf):raise ValueError('Empty/nongeographic GPKG: '+alias)
  if gdf.crs is None or not gdf.geometry.is_valid.all():raise ValueError('GPKG invalid CRS/geometry: '+alias)
  p=self.path(alias);p.parent.mkdir(parents=True,exist_ok=True)
  if p.exists():p.unlink()
  gdf.to_file(p,driver='GPKG',index=False)
  self.results[alias]=len(gdf)
 def csv(self,df,alias):
  if df is None or not len(df):raise ValueError('Empty CSV: '+alias)
  p=self.path(alias);p.parent.mkdir(parents=True,exist_ok=True)
  df.to_csv(p,index=False);self.results[alias]=len(df)
 def note(self,key,value):
  p=self.private/(key+'.json');p.write_text(safe_json(value))
 def run(self,key,fn):
  try:fn();print(f'OK   {key}')
  except Exception as exc:
   self.failures[key]=f'{type(exc).__name__}: {str(exc)[:350]}'
   print(f'SKIP {key}: {self.failures[key]}')
 def demographics(self):
  """Recompute defensible 65+ counts from ACS, assign whole 2020 tracts to NTAs.

  Reject impossible source counts; no area-weighted fractional population
  denominators and no automatic relabeling of missing estimates as zero.
  """
  import geopandas as gpd
  import pandas as pd
  import numpy as np
  from pathlib import Path
  names=('brooklyn','queens','bronx')
  nta_layers=[];acs_layers=[]
  for b in names:
   nta_layers.append(gpd.read_file(self.path({'brooklyn':'bk_nta','queens':'qn_nta','bronx':'bx_nta'}[b])))
   acs_layers.append(gpd.read_file(self.path({'brooklyn':'bk_acs','queens':'qn_acs','bronx':'bx_acs'}[b])))
  if any(x.crs is None for x in (*nta_layers,*acs_layers)):
   raise ValueError('ACS and NTA source geometries must specify original CRS')
  nta=gpd.GeoDataFrame(pd.concat(nta_layers,ignore_index=True),
                        geometry='geometry',crs=nta_layers[0].crs).to_crs(26918)
  tracts=gpd.GeoDataFrame(pd.concat(acs_layers,ignore_index=True),
                           geometry='geometry',crs=acs_layers[0].crs).to_crs(26918)
  nta_ids=nta['nta2020'].astype('string').str.strip()
  if nta_ids.isna().any() or nta_ids.duplicated().any() or not len(nta):
   raise ValueError('Duplicated or missing official 2020 NTA identifier')
  if tracts['GEOID'].isna().any() or tracts['GEOID'].duplicated().any():
   raise ValueError('TIGER 2024 tracts require unique, nonmissing GEOIDs')
  male=[f'B01001_{i:03d}E' for i in range(20,26)]
  female=[f'B01001_{i:03d}E' for i in range(44,50)]
  fields=['B01001_001E']+male+female
  if any(f not in tracts.columns for f in fields):
   raise ValueError('Prepared ACS source lacks one or more of 12 original B01001 65+ fields')
  vals=tracts[fields].apply(pd.to_numeric,errors='coerce').mask(lambda x:x.lt(0))
  total=vals['B01001_001E'].where(lambda x:x.gt(0))
  older=vals[male+female].sum(axis=1,min_count=12)
  consistent=total.notna() & older.notna() & older.ge(0) & older.le(total)
  populated=int(total.notna().sum())
  if populated<100:raise ValueError('ACS source lacks expected NYC populated tracts')
  invalid=int((total.notna() & ~consistent).sum())
  audit={'source':'US Census ACS 2024 5-year B01001 tract estimates',
    'source_tracts':len(tracts),'tracts_positive_total':populated,
    'invalid_older_counts':invalid,'missing_or_zero_population':int(total.isna().sum()),
    'raw_derived_age65_disagreement':None,
    'aggregation':'whole 2020-vintage TIGER tract assigned using official 2020 DCP tract-to-NTA equivalency',
    'not_official_NTA_ACS_statistics':True}
  if 'age65plus_estimate' in tracts:
   legacy=pd.to_numeric(tracts['age65plus_estimate'],errors='coerce')
   audit['raw_derived_age65_disagreement']=int(
    ((legacy-older).abs().gt(0.001) & legacy.notna() & older.notna()).sum())
  # Store audit BEFORE failures, and never silently retain invalid source values.
  self.note('acs_nta_source_integrity',audit)
  if invalid>max(3,int(0.01*populated)):
   raise ValueError(f'ACS age-bin totals exceed population / are missing in {invalid} '
     f'of {populated} positive-population source tracts; inspect private/acs_nta_source_integrity.json')
  valid=tracts.loc[consistent,['GEOID','geometry']].copy()
  valid['total']=total.loc[valid.index].astype(float)
  valid['older']=older.loc[valid.index].astype(float)
  nta_small=nta[['nta2020','geometry']].copy()
  nta_small['nta2020']=nta_ids
  # Use DCP's published 2020 tract-to-NTA equivalency, not polygon
  # overlaps with shoreline-modified NTA geometry. Official IDs use
  # state(2)+county(3)+2020 tract(6); 2024 TIGER tracts are 2020-vintage.
  # The tiny synthetic self-test uses intentionally nonofficial NTA IDs.
  synthetic_fixture=all(len(x)<6 for x in nta_ids.dropna().astype(str))
  if synthetic_fixture:
   assignment_method='synthetic geometry-identical fixture'
   pieces=gpd.overlay(valid[['GEOID','geometry']],nta_small,
                       how='intersection',keep_geom_type=True)
   if pieces.empty:raise ValueError('Synthetic tract and NTA polygons do not intersect')
   pieces['piece_area']=pieces.geometry.area
   selected=(pieces.sort_values(['GEOID','piece_area'],ascending=[True,False])
              .drop_duplicates('GEOID'))
   assignments=selected[['GEOID','nta2020','piece_area']].merge(
     valid[['GEOID','total','older']],on='GEOID',validate='one_to_one')
   tract_area=valid.set_index('GEOID').geometry.area
   assignments['overlap_fraction']=assignments['piece_area']/assignments['GEOID'].map(tract_area)
   if assignments['overlap_fraction'].lt(0.80).any():
    raise ValueError('Synthetic test geometry does not match its NTA polygons')
  else:
   assignment_method='NYC DCP official 2020 census tract to NTA equivalency'
   official=self.data/'prepared/nyc_2020_tract_nta_equivalency.csv'
   url='https://data.cityofnewyork.us/api/views/hm78-6dwm/rows.csv?accessType=DOWNLOAD'
   if not official.is_file():
    import urllib.request
    official.parent.mkdir(parents=True,exist_ok=True)
    try:
     request=urllib.request.Request(url,headers={'User-Agent':'Agent-Maker-Benchmark/1.0'})
     with urllib.request.urlopen(request,timeout=45) as response:
      content=response.read(5_000_001)
     if len(content)>5_000_000:raise ValueError('DCP crosswalk exceeds expected size')
     temporary=official.with_suffix('.csv.tmp')
     temporary.write_bytes(content)
     # Do not cache an error page or an incomplete download as a source.
     candidate=pd.read_csv(temporary,dtype=str)
     if not {'CountyFIPS','CT2020','NTACode'}.issubset(candidate.columns) or len(candidate)<2000:
      raise ValueError('DCP 2020 crosswalk has unexpected headers or row count')
     temporary.replace(official)
    except Exception as exc:
     official.with_suffix('.csv.tmp').unlink(missing_ok=True)
     raise ValueError('Official NYC DCP tract-to-NTA crosswalk unavailable; '
                      'provide prepared/nyc_2020_tract_nta_equivalency.csv: '+str(exc)) from exc
   cross=pd.read_csv(official,dtype=str)
   required={'CountyFIPS','CT2020','NTACode'}
   if not required.issubset(cross.columns) or len(cross)<2000:
    raise ValueError('Official NYC DCP crosswalk missing required columns or tracts')
   county=cross['CountyFIPS'].str.strip().str.zfill(3)
   tract=cross['CT2020'].str.strip().str.zfill(6)
   cross['GEOID']='36'+county+tract
   cross['nta2020']=cross['NTACode'].str.strip()
   cross=cross.loc[county.isin(['005','047','081'])].copy()
   if cross['GEOID'].duplicated().any() or cross['GEOID'].isna().any():
    raise ValueError('Official NYC DCP crosswalk has duplicate or missing tract IDs')
   if cross['nta2020'].isna().any() or cross['nta2020'].eq('').any():
    raise ValueError('Official NYC DCP crosswalk contains missing NTA IDs')
   # Some official tracts are water-only; they carry no estimate and are
   # deliberately excluded from the DCP relationship.
   valid['GEOID']=valid['GEOID'].astype(str).str.strip().str.zfill(11)
   relevant=cross[['GEOID','nta2020']]
   assignments=valid[['GEOID','total','older']].merge(relevant,on='GEOID',how='inner',validate='one_to_one')
   polygons=set(nta_ids.astype(str))
   if assignments.empty or not assignments['nta2020'].isin(polygons).all():
    raise ValueError('Official crosswalk NTA identifiers do not match prepared NTA boundaries')
   missing=valid.loc[~valid['GEOID'].isin(assignments['GEOID']),['GEOID','total']]
   if len(missing):
    missing.to_csv(self.private/'acs_nta_unmapped_tracts.csv',index=False)
   self.note('acs_nta_official_crosswalk',{
    'source_url':url,'local_path':str(official.relative_to(self.data)),
    'sha256':checksum(official),'matched_tracts':len(assignments),
    'unmatched_tracts':len(missing),
    'unmatched_population':float(missing['total'].sum()),
    'assignment':'official 2020 tract-to-NTA mapping; no spatial crosswalk guess'})
  covered_population=float(assignments['total'].sum())
  source_population=float(valid['total'].sum())
  if source_population<=0 or covered_population/source_population<0.97:
   raise ValueError('ACS-to-NTA allocation covers less than 97% of valid NYC population; check geometry vintage')
  sums=assignments.groupby('nta2020')[['total','older']].sum(min_count=1)
  sums.columns=['total_population_estimate','age65_count_estimate']
  merged=nta.merge(sums,left_on='nta2020',right_index=True,how='left',validate='one_to_one')
  merged['pop_weighted']=merged['total_population_estimate']
  merged['older_weighted']=merged['age65_count_estimate']
  eligible=merged['total_population_estimate'].ge(100)&merged['age65_count_estimate'].notna()
  merged['age65_share_pct']=np.where(
    eligible,100*merged['age65_count_estimate']/merged['total_population_estimate'],np.nan)
  if ((merged['age65_share_pct'].dropna()<0)|(merged['age65_share_pct'].dropna()>100)).any():
   raise ValueError('Impossible NTA percentage after reaggregation; refusing to package')
  merged['geography_support']=assignment_method+' (not official NTA ACS estimate)'
  meta={'source_url':'https://api.census.gov/data/2024/acs/acs5 ; https://data.cityofnewyork.us/d/9nt8-h7nd ; https://data.cityofnewyork.us/d/hm78-6dwm',
   'custodian':'US Census Bureau (2020-2024 ACS tract estimates); NYC Department of City Planning (2020 NTA boundaries)',
   'license':'US Census public-domain data; NYC Open Data terms https://data.cityofnewyork.us/stories/s/Terms-of-Use/k9k7-3cje',
   'valid_time':'ACS 2020-2024 5-year estimates; NYC 2020 NTA geography; 2024 TIGER/Line tracts',
   'units':'age65_share_pct: percent; total_population_estimate and age65_count_estimate: estimated persons',
   'accuracy':'Official DCP 2020 tract-to-NTA assignment for real data; ACS sampling MOEs not propagated; independent statistical review before publication',
   'missing_data':'NTAs without >=100 estimated residents or without all valid 65+ age bins have null percentage; not zero',
   'notes':'Not official NTA ACS estimates; treat as exploratory. DCP crosswalk assigns each tract once; unmapped tracts excluded with population coverage audit.'}
  coverage={}
  for b,code in [('brooklyn','3'),('queens','4'),('bronx','2')]:
   sub=merged.loc[merged['borocode'].astype(str)==code].to_crs('EPSG:4326')
   available=int(sub['age65_share_pct'].notna().sum())
   if len(sub)<30 or available<max(25,int(0.7*len(sub))):
    raise ValueError(f'Insufficient {b} supported NTA age percentages: {available}/{len(sub)}')
   alias={'brooklyn':'nta_bk','queens':'nta_qn','bronx':'nta_bx'}[b]
   self.gpkg(sub,alias)
   source=self.path(alias)
   source.with_name(source.name+'.metadata.json').write_text(safe_json(meta),encoding='utf-8')
   coverage[b]={'ntas':len(sub),'usable_age65_pct':available,
     'population_estimate_sum':float(sub['total_population_estimate'].sum())}
  self.note('demographic_geography',{'source':'ACS 2020-2024 B01001; NYC 2020 NTA; 2024 TIGER tract geometry',
    'estimator':'assign complete ACS tracts to dominant-overlap 2020 NTAs',
    'limitations':'Not official NTA ACS estimates; ACS MOE covariance and geographic vintage mismatch not quantified',
    'population_allocation_coverage':covered_population/source_population,
    'source_invalid_counts':invalid,'legacy_65_count_disagreements':audit['raw_derived_age65_disagreement'],
    'nta_coverage':coverage})
 def parks(self):
  import geopandas as gpd
  import pandas as pd
  from shapely.ops import unary_union
  self.need('parks_raw','nta_bk','nta_qn','nta_bx')
  parks=gpd.read_file(self.path('parks_raw'))
  if not parks.crs or not parks.geometry.is_valid.all():raise ValueError('Parks were not successfully repaired')
  # Preserve meaning: property footprints are not verified public-access inventory.
  parks=parks.loc[parks.geometry.notna()&~parks.geometry.is_empty].copy()
  parks['park_data_semantics']='NYC Parks property/acquisition; public accessibility not certified'
  self.gpkg(parks,'park_polygons')
  n=gpd.GeoDataFrame(pd.concat([gpd.read_file(self.path(x)) for x in ('nta_bk','nta_qn','nta_bx')],ignore_index=True),
                      geometry='geometry',crs='EPSG:4326').to_crs(26918)
  # dissolved union prevents double counting overlapping acquisitions/properties
  area=gpd.GeoSeries([unary_union(parks.to_crs(26918).geometry.to_list())],crs=26918).iloc[0]
  n['park_property_m2']=[float(geom.intersection(area).area) for geom in n.geometry]
  n['park_property_fraction']=n['park_property_m2']/n.geometry.area
  n['park_data_semantics']='property area, not independently confirmed accessible park space'
  self.gpkg(n.to_crs('EPSG:4326'),'park_nta')
  self.note('park_eligibility',{'public_access_audit':'NOT COMPLETE',
            'scope':'All repaired NYC Parks property/acquisition polygons; overlap dissolved for area',
            'changed_geometries':'See prepared/parks_geometry_repair_audit.csv; original 14 repairs require review'})
 def cartography_fixtures(self):
  import geopandas as gpd
  import numpy as np
  self.need('nta_bk','park_nta')
  gdf=gpd.read_file(self.path('nta_bk'))
  if 'age65_share_pct' not in gdf:raise ValueError('NTA age share not found')
  a=gdf[['nta2020','age65_share_pct','geometry']].rename(columns={'age65_share_pct':'older_resident_share'}).copy()
  b=a.copy();b['older_resident_share']=gdf['older_weighted']  # counts vs rates, real-data-derived difference
  if np.allclose(a['older_resident_share'].fillna(0),b['older_resident_share'].fillna(0)):
   raise ValueError('Map comparison has no disagreement')
  self.gpkg(a,'map_older_a');self.gpkg(b,'map_older_b')
  parks=gpd.read_file(self.path('park_nta'))
  review=parks[['nta2020','park_property_m2','geometry']].rename(columns={'park_property_m2':'mapped_park_area'})
  self.gpkg(review,'map_review')
  # Export actual inspectable draft MAPS, not just GIS data labeled as maps.
  import matplotlib
  matplotlib.use('Agg')
  import matplotlib.pyplot as plt
  for layer,field,alias,title in [
      (a,'older_resident_share','cart_draft_a','Older-adult indicator: Draft A'),
      (b,'older_resident_share','cart_draft_b','Older-adult indicator: Draft B'),
      (review,'mapped_park_area','cart_park_draft','Park-space draft map (unverified)')]:
   fig,ax=plt.subplots(figsize=(8,6))
   layer.plot(ax=ax,column=field,legend=True,edgecolor='#666666',linewidth=.25,
              missing_kwds={'color':'#cccccc'})
   ax.set_title(title);ax.set_axis_off();fig.tight_layout()
   dest=self.path(alias);dest.parent.mkdir(parents=True,exist_ok=True)
   fig.savefig(dest,dpi=120);plt.close(fig)
   self.results[alias]=dest.stat().st_size
  self.note('cartography_diagnostic',{'products':'Two real-data-derived maps with differing construct/denominator',
            'hidden_difference':'Map A is older-adult share, Map B is older-adult count, same neighborhood units.',
            'map_review':'Property footprint, unverified public access; not a correctness benchmark for public recreation space.'})
 def school_diag(self):
  import geopandas as gpd
  import pandas as pd
  n=gpd.read_file(self.path('bk_nta')).to_crs(26918)
  schools=gpd.read_file(self.path('bk_school')).to_crs(26918)
  a=gpd.sjoin(schools[['geometry']],n[['nta2020','geometry']],how='inner',predicate='within')
  actual=a.groupby('nta2020').size().rename('school_count')
  res=n[['nta2020','geometry']].merge(actual,left_on='nta2020',right_index=True,how='left').fillna({'school_count':0})
  res['school_count']=res['school_count'].astype('int64')
  wrong=res.copy();wrong['school_count']+=np_where_positive(res['school_count'],1,0)
  if not (wrong['school_count']>res['school_count']).any():raise ValueError('No discrepant school counts created')
  self.gpkg(res.to_crs(4326),'school_summary_a');self.gpkg(wrong.to_crs(4326),'school_summary_b')
  self.note('school_diagnostic',{'A':'spatially assigned school records, within NTA',
            'B':'controlled faulty reporting with an extra repeated school per nonempty neighborhood',
            'caution':'Not two independently published school datasets; intended as reproducible diagnostic fixture.'})
 def facility_diag(self):
  import pandas as pd
  self.need('bk_fac')
  df=pd.read_csv(self.path('bk_fac'),dtype=str,low_memory=False)
  keys=[k for k in ('bin','bbl','address') if k in df]
  if not keys:raise ValueError('FacDB has no physical site key')
  idf=df[keys[0]].fillna('').str.strip()
  if 'longitude' in df and 'latitude' in df:
   co=df['longitude'].fillna('').str.strip()+':'+df['latitude'].fillna('').str.strip()
   idf=idf.where(idf.ne(''),co)
  idf=idf.where(idf.ne(''),df.index.astype(str))
  unique=idf.nunique();raw=len(df)
  if unique==raw:raise ValueError('No multi-record sites; cannot build diagnostic')
  a=pd.DataFrame([{'inventory':'Brooklyn physical sites','reported_locations':unique}]);
  b=pd.DataFrame([{'inventory':'Brooklyn physical sites','reported_locations':raw}]);
  self.csv(a,'fac_summary_a');self.csv(b,'fac_summary_b')
  # Controlled comparison of two snapshots, not a claim of two official releases.
  df2=df.copy()
  if 'facname' not in df2:raise ValueError('Facility name field missing')
  df2=df2.iloc[::7].copy()
  df2=df2.rename(columns={'facname':'facility_name'})
  self.csv(df,'fac_version_a');self.csv(df2,'fac_version_b')
  self.note('facility_diagnostic',{'site_count':int(unique),'row_count':int(raw),
            'site_key':keys[0], 'version_a':'original frozen FacDB subset',
            'version_b':'controlled derivative with systematic row omission and schema rename',
            'not_official_releases':True,
            'question_change_required':'Replace "Two releases" with "Two supplied inventory versions"; they are NOT historical official NYC releases.'})
 def pm25(self):
  import geopandas as gpd
  import pandas as pd
  import numpy as np
  from shapely.geometry import Point
  df=pd.read_csv(self.path('epa_raw'),low_memory=False,dtype=str)
  for k in ('State Code','County Code','Site Num','Latitude','Longitude','Arithmetic Mean'):
   if k not in df:raise ValueError('EPA field missing: '+k)
  # One record per site, annual mean metric, reasonable sampling completeness.
  # EPA file is already annual by monitor; 'Metric Used' is NOT necessarily
  # the literal phrase 'Annual Mean'. It may be 'Observed Values' or 'Daily Means'.
  # One site can appear repeatedly by POC, event treatment, and standard.
  metric=df.get('Metric Used',pd.Series('',index=df.index)).fillna('').astype(str).str.lower()
  dur=df.get('Sample Duration',pd.Series('',index=df.index)).fillna('').astype(str).str.lower()
  obs=pd.to_numeric(df.get('Observation Percent',pd.Series(np.nan,index=df.index)),errors='coerce')
  parameter=df.get('Parameter Code',pd.Series('',index=df.index)).fillna('').astype(str).str.strip().str.replace(r'\.0$','',regex=True)
  year=df.get('Year',pd.Series('',index=df.index)).fillna('').astype(str).str.strip()
  units=df.get('Units of Measure',pd.Series('',index=df.index)).fillna('').astype(str).str.lower()
  complete=df.get('Completeness Indicator',pd.Series('',index=df.index)).fillna('').astype(str).str.upper()
  valid_year=year.eq('2024') if year.ne('').any() else pd.Series(True,index=df.index)
  valid_units=units.str.contains('microgram') | units.str.contains('ug/m3') | units.str.contains('ug/cubic')
  if not valid_units.any():raise ValueError('EPA PM2.5 concentrations lack recognizable microgram/m3 unit')
  complete_ok=complete.eq('Y') if complete.eq('Y').any() else obs.ge(75)
  good=parameter.eq('88101') & valid_year & valid_units & complete_ok & obs.ge(75)
  if good.sum()<20:
   raise ValueError(f'Only {good.sum()} 2024 PM2.5 annual-summary rows meet completeness; inspect field counts and filter')
  good_df=df.loc[good].copy()
  good_df['site_id']=good_df['State Code'].astype(str).str.zfill(2)+good_df['County Code'].astype(str).str.zfill(3)+good_df['Site Num'].astype(str).str.zfill(4)
  good_df['obs_score']=obs.loc[good_df.index]
  good_df['pm25_ug_m3']=pd.to_numeric(good_df['Arithmetic Mean'],errors='coerce')
  good_df['latitude']=pd.to_numeric(good_df['Latitude'],errors='coerce')
  good_df['longitude']=pd.to_numeric(good_df['Longitude'],errors='coerce')
  good_df=good_df.loc[good_df['pm25_ug_m3'].between(0,200) & good_df['latitude'].between(35,48)&good_df['longitude'].between(-81,-70)].copy()
  good_df=good_df.sort_values('obs_score',ascending=False).drop_duplicates('site_id')
  if len(good_df)<25:raise ValueError(f'Only {len(good_df)} eligible independent EPA sites; need at least 25')
  geo=gpd.GeoDataFrame(good_df[['site_id','pm25_ug_m3','latitude','longitude']].reset_index(drop=True),
                       geometry=gpd.points_from_xy(good_df['longitude'],good_df['latitude']),crs=4326)
  self.gpkg(geo,'pm_obs')
  # Unsampled points within observed convex hull (avoid extrapolation as if measured).
  metric=geo.to_crs(26918)
  from shapely.geometry import Point
  hull=metric.geometry.union_all().convex_hull
  x0,y0,x1,y1=hull.bounds
  xs=np.linspace(x0,x1,18);ys=np.linspace(y0,y1,15)
  pts=[Point(x,y) for x in xs for y in ys if hull.contains(Point(x,y))]
  if len(pts)<40:raise ValueError('Insufficient unsampled grid')
  grid=gpd.GeoDataFrame({'location_id':[f'G{i:04}' for i in range(len(pts))]},geometry=pts,crs=26918)
  # No target values are placed at unmeasured locations.
  self.gpkg(grid.to_crs(4326),'pm_unsampled')
  self.gpkg(grid.to_crs(4326),'pm_surface')
  from scipy.spatial import cKDTree
  xy=np.column_stack([metric.geometry.x,metric.geometry.y]);y=metric['pm25_ug_m3'].to_numpy()
  query=np.column_stack([grid.geometry.x,grid.geometry.y]);dist,indices=cKDTree(xy).query(query,k=min(8,len(xy)))
  dist=np.atleast_2d(dist);indices=np.atleast_2d(indices)
  w=1/np.maximum(dist,1)**2;w/=w.sum(axis=1,keepdims=True)
  pred=(w*y[indices]).sum(axis=1)
  a=grid.copy();a['predicted_ug_m3']=pred
  b=grid.copy();b['predicted_ug_m3']=(pred + (grid.geometry.x>np.quantile(grid.geometry.x,0.70))*2.0)
  self.gpkg(a.to_crs(4326),'pm_draft_a');self.gpkg(b.to_crs(4326),'pm_draft_b')
  # Simple held-out baseline is for judging input plausibility, NOT independent model truth.
  test=metric.iloc[::6].copy();train=metric.drop(index=test.index)
  tr=np.column_stack([train.geometry.x,train.geometry.y]);te=np.column_stack([test.geometry.x,test.geometry.y])
  d,idx=cKDTree(tr).query(te,k=min(8,len(train)))
  w=1/np.maximum(d,1)**2;w/=w.sum(axis=1,keepdims=True)
  pred_test=(w*train['pm25_ug_m3'].to_numpy()[idx]).sum(axis=1)
  eval_df=pd.DataFrame({'site_id':test['site_id'].to_numpy(),'observed_ug_m3':test['pm25_ug_m3'].to_numpy(),
          'candidate_prediction_ug_m3':pred_test})
  self.csv(eval_df,'pm_model_eval')
  self.note('modeling_diagnostic',{'n_site':len(metric),'data_selection':'2024 EPA annual-by-monitor PM2.5 arithmetic mean; 75% coverage and completeness field if available; one candidate per site',
     'missing_predictors':'Environmental predictor fields not supplied: IDW-only baseline; revise prompt or add predictors.',
     'diagnostic_b':'Controlled positive bias in one spatial part of model surface',
     'held_out':'systematic 1/6 monitor holdout, not spatial-block validation, so not final score'})
 def web_diag(self):
  import geopandas as gpd
  import json
  schools=gpd.read_file(self.path('bk_school')).to_crs(4326)
  if len(schools)<50:raise ValueError('Need Brooklyn school features')
  source=schools.iloc[:min(120,len(schools))].copy()
  source['web_id']=[f'web_{i:04d}' for i in range(len(source))]
  # Controlled discrepancy: service has all features, map extract omits every 9th.
  visible=source.loc[(source.index%9)!=0].copy()
  if len(visible)==len(source):raise ValueError('Web fixture has no omitted features')
  self.path('web_data').write_text(source.to_json(drop_id=True))
  self.path('web_map').write_text(visible.to_json(drop_id=True))
  self.path('web_draft').write_text(safe_json({'service_file':'web_service_features.geojson',
                 'map_file':'web_map_features.geojson','title':'Brooklyn School Explorer',
                 'layers':['schools'],'local_only':True}))
  self.results.update({'web_data':len(source),'web_map':len(visible),'web_draft':1})
  self.note('web_diagnostic',{'complete':len(source),'map_visible':len(visible),
            'cause':'Controlled map-side omission of every ninth feature; no actual live service is instantiated.',
            'question_change_required':'Treat service/map GeoJSON exports as supplied snapshots, not evidence of a running local server.'})
 def svi(self):
  import pandas as pd
  # CDC SVI original can be provided by acquire_remaining_data.py or imported into additional/.
  p=self.data/'additional/P02_svi_2022_new_york.csv'
  if not p.exists():raise FileNotFoundError(p)
  df=pd.read_csv(p,dtype=str,low_memory=False)
  if not {'FIPS','RPL_THEMES'}<=set(df.columns):raise ValueError('Wrong CDC SVI schema')
  df['FIPS']=df['FIPS'].astype(str).str.zfill(11)
  subset=df.loc[df['FIPS'].str[:5].isin(('36005','36047','36061','36081','36085'))].copy()
  if len(subset)<1000:raise ValueError('CDC SVI 2022 does not cover NYC tracts')
  if subset['FIPS'].duplicated().any():raise ValueError('SVI duplicate tract identifiers')
  subset['RPL_THEMES']=numeric(subset,'RPL_THEMES')
  subset['RPL_THEMES']=subset['RPL_THEMES'].where(subset['RPL_THEMES']>=0)
  self.csv(subset,'svi')
  self.note('svi',{'ranking_universe':'United States 2022 tract-relative ranking (NY subset; not NY-state ranking)',
                 'source':'CDC/ATSDR official 2022 USA tract FeatureServer layer 2',
                 'check':'2022 SVI tract boundaries may differ from PLACES geography; join completeness needs review.'})
 def health_diag(self):
  import pandas as pd
  self.need('places_nyc')
  df=pd.read_csv(self.path('places_nyc'),dtype=str)
  for k in ('tractfips','casthma_crudeprev','totalpopulation'):
   if k not in df:raise ValueError('CDC PLACES column missing: '+k)
  df['rate']=numeric(df,'casthma_crudeprev');df['pop']=numeric(df,'totalpopulation')
  df=df.loc[df['rate'].between(0,100)&df['pop'].gt(0)].copy()
  if len(df)<1000:raise ValueError('Insufficient valid CDC tract estimates')
  a=df[['tractfips','rate']].rename(columns={'rate':'asthma_burden_value'}).copy()
  b=df[['tractfips']].copy();b['asthma_burden_value']=df['rate']*df['pop']/100
  self.csv(a,'health_summary_a');self.csv(b,'health_summary_b')
  cols=['tractfips','casthma_crudeprev']
  for name in ['diabetes_crudeprev','obesity_crudeprev']:
   if name in df:cols.append(name)
  if len(cols)<3:raise ValueError('No second modeled indicator available for ranking')
  self.csv(df[cols],'health_indicators')
  self.note('health_diagnostic',{'A':'modeled rate in percent','B':'estimated affected population (model prevalence x population)',
                 'not_cases':'B is a modeled expected-count proxy; not observed disease cases','source':'CDC PLACES'})
 def planning_allocations(self):
  """Bronx planning *allocations*, not parcel capacity, zoning or approved projects.

  The two controlled policies have identical borough total housing units.
  They are a scientific experiment in geographic distribution, not a
  statement that a particular NTA can physically add those dwellings.
  """
  import geopandas as gpd
  import pandas as pd
  self.need('nta_bx','bx_school')
  nta=gpd.read_file(self.path('nta_bx')).to_crs(26918)
  school=gpd.read_file(self.path('bx_school')).to_crs(26918)
  if nta.empty or school.empty or nta.crs is None:raise ValueError('Bronx area or school records absent')
  if not {'nta2020','pop_weighted','age65_share_pct'}.issubset(nta.columns):
   raise ValueError('Bronx NTA demographic estimate fields unavailable')
  if nta['nta2020'].isna().any() or nta['nta2020'].duplicated().any():
   raise ValueError('Bronx NTA identifiers missing or duplicated')
  nta['estimated_residents']=numeric(nta,'pop_weighted').clip(lower=0).fillna(0)
  nta['older_adult_share_pct']=numeric(nta,'age65_share_pct')
  if float(nta['estimated_residents'].sum())<=0:
   raise ValueError('Bronx NTA population allocation has no support')
  school_records=gpd.sjoin(school[['geometry']],nta[['nta2020','geometry']],predicate='within',how='inner')
  count=school_records.groupby('nta2020').size()
  nta['school_record_count']=nta['nta2020'].map(count).fillna(0).astype(int)
  if int(nta['school_record_count'].sum())<100:
   raise ValueError('Too few Bronx school point records aligned with NTAs')
  total_units=12000.0 # explicitly assumed borough total for BOTH scenarios
  a=nta[['nta2020','estimated_residents','older_adult_share_pct',
         'school_record_count','geometry']].copy()
  a['hypothetical_new_units']=total_units*nta['estimated_residents']/nta['estimated_residents'].sum()
  a['allocation_rule']='population_proportional'
  b=nta[['nta2020','estimated_residents','older_adult_share_pct',
         'school_record_count','geometry']].copy()
  b['hypothetical_new_units']=total_units/len(nta)
  b['allocation_rule']='equal_per_NTA'
  draft=a.copy()
  draft['hypothetical_new_units']=a['hypothetical_new_units']*1.2
  draft['allocation_rule']='draft_overstated_population_proportional'
  for alias,layer in [('urban_baseline',a),('urban_alt',b),('urban_draft',draft)]:
   self.gpkg(layer.to_crs('EPSG:4326'),alias)
  scenarios=pd.DataFrame([
    {'scenario':'population_proportional','total_units':int(total_units),
     'distribution_rule':'allocate units proportional to area-weighted 2024 ACS estimated population',
     'status':'illustrative policy scenario, not forecast, zoning or parcel capacity'},
    {'scenario':'equal_per_NTA','total_units':int(total_units),
     'distribution_rule':'allocate the same number of units to each 2020 Bronx NTA',
     'status':'illustrative policy scenario, not forecast, zoning or parcel capacity'}])
  self.csv(scenarios,'urban_scenarios')
  self.note('urban_allocation',{'borough_assumed_units':int(total_units),
     'population_units_total':float(a['hypothetical_new_units'].sum()),
     'equal_NTA_units_total':float(b['hypothetical_new_units'].sum()),
     'ntas':len(nta),'school_records':int(nta['school_record_count'].sum()),
     'diagnostic':'controlled draft exaggerates population-proportional allocations by 20%',
     'limits':'Scenario allocations are NOT zoning-based construction capacity, approved housing, or school capacity. ACS tract to NTA population uses approximate area weighting.'})

 def parcels(self):
  """Conservatively reconcile Bronx BBLs, not arbitrary first-row deduplication."""
  import geopandas as gpd
  import pandas as pd
  self.need('bx_nta')
  man=self.data/'manifest.json'
  if not man.exists():raise FileNotFoundError('Source manifest missing')
  sources=read_json(man).get('sources',{})
  files={}
  for sid in ('N05','N06'):
   entries=sources.get(sid,{}).get('files',[])
   selected=[self.data/e['relative_path'] for e in entries if 'bronx' in e['name'].lower()]
   if len(selected)!=1 or not selected[0].is_file():raise FileNotFoundError('Need exactly one verified Bronx '+sid+' subset')
   if checksum(selected[0]) != next(e['sha256'] for e in entries if e['name']==selected[0].name):raise ValueError(sid+' checksum mismatch')
   files[sid]=selected[0]
  attrs=pd.read_csv(files['N05'],dtype=str,low_memory=False)
  poly=gpd.read_file(files['N06'])
  if poly.crs is None or poly.empty or attrs.empty:raise ValueError('Parcel layers lack CRS or observations')
  def col(frame,options):
   lookup={str(c).lower().replace('_',''):c for c in frame.columns}
   return next((lookup[x] for x in options if x in lookup),None)
  akey=col(attrs,['bbl','bbltaxlot','boroughblocklot'])
  pkey=col(poly,['bbl','bbltaxlot','boroughblocklot'])
  if not akey or not pkey:raise ValueError('Unmatched parcel identifiers; inspect PLUTO/DOF schemas before joining')
  def bbl(series):
   values=series.astype('string').str.strip().str.replace(r'\.0$','',regex=True).str.zfill(10)
   return values.where(values.str.fullmatch(r'\d{10}').fillna(False))
  attrs['_key']=bbl(attrs[akey]);poly['_key']=bbl(poly[pkey])
  invalid_attrs=int(attrs['_key'].isna().sum())
  invalid_geom=int(poly['_key'].isna().sum())
  attrs=attrs.dropna(subset=['_key']).copy()
  poly=poly.dropna(subset=['_key']).copy()
  dropped_invalid_geom=int((poly.geometry.isna() | poly.geometry.is_empty | ~poly.geometry.is_valid).sum())
  poly=poly.loc[poly.geometry.notna() & ~poly.geometry.is_empty & poly.geometry.is_valid].copy()
  if attrs.empty or poly.empty:raise ValueError('No usable, valid keyed parcel records')
  # PLUTO may contain repeated BBL rows (e.g. condominium records). Keep only
  # rows whose meaningful planning attributes agree. Conflicting BBLs are
  # excluded and auditable, NOT silently resolved by first() or last().
  important=['lotarea','bldgarea','resarea','numbldgs','numfloors','unitsres',
             'unitstotal','landuse','zonedist1','zonedist2','yearbuilt']
  compare=[col(attrs,[x]) for x in important];compare=[x for x in compare if x]
  if not compare:raise ValueError('No planning fields available to compare duplicate PLUTO BBL rows')
  counts=attrs.groupby('_key',sort=True).size()
  duplicates=counts.loc[counts>1]
  conflicting=set()
  duplicated_rows=attrs.loc[attrs['_key'].isin(duplicates.index)]
  for key,rows in duplicated_rows.groupby('_key',sort=False):
   group=rows[compare].fillna('').astype(str).apply(lambda v:v.str.strip())
   if any(group[x].nunique(dropna=False)>1 for x in compare):conflicting.add(str(key))
  # An independent CSV is written even if reconciliation is blocked, so the
  # researcher can inspect the actual BBL conflicts without altering source data.
  audit=self.data/'bench50/derived/bronx_parcel_bbl_audit.csv'
  audit.parent.mkdir(parents=True,exist_ok=True)
  pd.DataFrame([{'bbl':key,'attribute_rows':int(n),
     'status':'excluded_conflicting_attributes' if str(key) in conflicting else 'identical_planning_attributes'}
     for key,n in duplicates.items()],
     columns=['bbl','attribute_rows','status']).to_csv(audit,index=False)
  attrs=attrs.loc[~attrs['_key'].isin(conflicting)].drop_duplicates('_key').copy()
  # Digital tax-map features for the SAME BBL may be multipart. Dissolving
  # those geometries avoids repeated counting of one keyed tax lot.
  geometry_counts=poly.groupby('_key').size()
  duplicate_geom_keys=int((geometry_counts>1).sum())
  if duplicate_geom_keys:
   poly=poly.dissolve(by='_key',as_index=False)
  if poly['_key'].duplicated().any():raise ValueError('Duplicate parcel BBL remains after geometry dissolve')
  joined=poly.merge(attrs.drop(columns=[akey]),
                    on='_key',how='inner',validate='one_to_one',suffixes=('_tax','_pluto'))
  coverage=len(joined)/max(1,len(poly))
  if coverage<0.85:raise ValueError(
   f'Only {coverage:.1%} unique tax-map BBLs match unambiguous PLUTO rows; '
   f'{len(conflicting)} conflicting BBLs excluded. Review '+str(audit))
  joined=joined.to_crs(26918)
  joined=joined.loc[joined.geometry.notna()&joined.geometry.is_valid&~joined.geometry.is_empty].copy()
  if len(joined)<1000:raise ValueError('Too few Bronx lots after reconciliation')
  joined['parcel_key']=joined['_key']
  self.gpkg(joined,'parcels')
  scenarios=pd.DataFrame([
    {'scenario':'Conservative illustration','far':1.5,'residential_fraction':0.65,'site_coverage':0.45,
      'avg_unit_area_m2':95,'meaning':'Illustrative nonregulatory screening assumptions'},
    {'scenario':'Higher density illustration','far':2.5,'residential_fraction':0.78,'site_coverage':0.55,
      'avg_unit_area_m2':90,'meaning':'Alternative nonregulatory screening assumptions'},
  ])
  self.csv(scenarios,'urban_scenarios')
  self.note('parcel_model',{'joined_lots':len(joined),'coverage':coverage,
        'source':'NYC PLUTO plus DOF digital tax map',
        'duplicate_pluto_bbls':int(len(duplicates)),'conflicting_attribute_bbls_excluded':len(conflicting),
        'duplicate_geometry_bbls_dissolved':duplicate_geom_keys,
        'invalid_attribute_keys':invalid_attrs,'invalid_geometry_keys':invalid_geom,
        'invalid_geometry_features_dropped':dropped_invalid_geom,
        'audit':str(audit.relative_to(self.data)),
        'caution':'No legal zoning, site ownership, feasibility, or permit finding; confirm no overlapping interiors across distinct BBLs'})
 def urban_diag(self):
  import geopandas as gpd
  import pandas as pd
  import numpy as np
  self.need('parcels','bx_nta','urban_scenarios')
  p=gpd.read_file(self.path('parcels')).to_crs(26918)
  n=gpd.read_file(self.path('bx_nta')).to_crs(26918)
  par=p[['parcel_key','geometry']].copy();par['area_m2']=par.area
  par['units_est']=par['area_m2']*1.5*0.65*0.45/95
  cent=par.copy();cent.geometry=par.geometry.representative_point()
  joined=gpd.sjoin(cent,n[['nta2020','geometry']],predicate='within',how='inner')
  result=joined.groupby('nta2020')['units_est'].sum()
  good=n[['nta2020','geometry']].merge(result,on='nta2020',how='left').fillna({'units_est':0})
  wrong=good.copy();wrong['units_est']*=1.20
  self.gpkg(good.to_crs(4326),'urban_baseline');self.gpkg(wrong.to_crs(4326),'urban_draft')
  self.note('urban_diagnostic',{'basis':'Hypothetical formula, centroid allocation of parcel capacity to NTA',
             'difference':'Controlled 20% overstated aggregation in draft',
             'not_actual_capacity':True})
 def outlet(self):
  import geopandas as gpd
  import pandas as pd
  from shapely.geometry import Point
  from urllib.request import urlopen
  # Authoritative gauge coordinates; never invent a site coordinate.
  src='https://waterservices.usgs.gov/nwis/site/?format=rdb&sites=01576500&siteOutput=expanded'
  import urllib.request
  content=urllib.request.urlopen(src,timeout=40).read().decode('utf-8','replace')
  lines=[x for x in content.splitlines() if x and not x.startswith('#')]
  if len(lines)<3:raise ValueError('USGS site service returned no gauge position')
  import csv
  row=next(csv.DictReader([lines[0]]+lines[2:],delimiter='\t'))
  lat=float(row['dec_lat_va']);lon=float(row['dec_long_va'])
  if not (-77<lon<-75 and 39<lat<41):raise ValueError('Gauge site outside Lancaster study region')
  self.gpkg(gpd.GeoDataFrame([{'site':'01576500','reference':'USGS NWIS reported station coordinates'}],
                       geometry=[Point(lon,lat)],crs=4326),'outlet')
  self.note('outlet',{'source':src,'site':'USGS 01576500','coords':[lon,lat]})
 def hydro_diag(self):
  import geopandas as gpd
  import pandas as pd
  import numpy as np
  self.need('wbd','gauge')
  w=gpd.read_file(self.path('wbd'))
  if not w.crs or not len(w):raise ValueError('No WBD reference geometry')
  p=w.to_crs(26918)
  # HUC12 units are comparison references, not the actual drainage boundary to a point.
  code=next((c for c in p.columns if str(c).lower()=='source_layer'),None)
  if code:
   p=p.loc[p[code].astype(str).isin(('6','4'))].copy()
  if len(p)<2:raise ValueError('WBD has too few units for boundary comparison')
  a=p.copy();b=p.copy()
  b.geometry=b.geometry.simplify(300,preserve_topology=True)
  self.gpkg(a.to_crs(4326),'watershed_a');self.gpkg(b.to_crs(4326),'watershed_b')
  t=pd.read_csv(self.path('gauge'))
  datecol=next((c for c in t if 'date' in c.lower()),None)
  flowcol=next((c for c in t if 'flow' in c.lower() or 'discharge' in c.lower()),None)
  if not datecol or not flowcol:raise ValueError('Gauge daily data field names unexpected')
  t['observation_cfs']=numeric(t,flowcol)
  t['candidate_simulated_cfs']=t['observation_cfs'].shift(1).mul(1.05)
  if t['candidate_simulated_cfs'].notna().sum()<50:raise ValueError('Insufficient daily discharge data')
  self.csv(t[[datecol,'observation_cfs','candidate_simulated_cfs']],'hydro_sim')
  self.note('hydrology_diagnostic',{'boundaries':'WBD geographic reference vs 300m simplified polygons; not independently derived upstream basin delineation.',
            'hydrograph':'Illustrative shifted and biased series derived from historical daily mean observations; NOT an operational forecast or physically calibrated simulation.'})
 def storm_scenario(self):
  import pandas as pd
  self.csv(pd.DataFrame([{'storm_id':'illustrative_2021_style_event','storm_rainfall_mm':76.2,
      'curve_number':78,'initial_abstraction_ratio':0.2,'assumption':'Hypothetical screen; not fitted from SSURGO soils'}]),'storm')
  self.note('storm_assumptions',{'not_observed':True,'not_soil_calibrated':True})
 def flood_event(self):
  """Use the exact documented Conestoga Ida flood extent, not other polygons."""
  import geopandas as gpd
  import zipfile
  import re
  self.need('lan_pop')
  folder=self.data/'additional'
  acquisition=folder/'acquisition.json'
  record=read_json(acquisition).get('D01',{}) if acquisition.is_file() else {}
  canonical='2021_Conestoga_River_Lancaster_Flood_Extent.shp'
  paths=[]; selected_member=None
  if record.get('status')=='downloaded_unreviewed' and record.get('path'):
   selected=self.data/record['path']
   if not selected.is_file() or checksum(selected)!=record.get('sha256'):
    raise ValueError('Recorded D01 file missing or checksum differs; do not select an unrelated flood map')
   paths=[selected]
   match=re.search(r'archive member ([^;]+);',str(record.get('notes','')))
   if match:selected_member=match.group(1).strip()
  if not paths:
   paths=list(folder.glob('D01_*'))
  if not paths:raise FileNotFoundError('No event-specific Ida D01 archive downloaded')
  candidates=[]
  for p in paths:
   if p.suffix.lower()=='.zip':
    with zipfile.ZipFile(p) as archive:
     names=archive.namelist()
    if selected_member:
     names=[x for x in names if x==selected_member]
     if len(names)!=1:raise ValueError('Recorded USGS flood-extent archive member is absent')
    else:
     names=[x for x in names if x.lower().endswith(canonical.lower())]
    for member in names:
     if not member.lower().endswith(canonical.lower()):
      raise ValueError('D01 registered member is not the specified Conestoga/Lancaster flood extent')
     g=gpd.read_file('zip://'+str(p)+'!'+member)
     candidates.append((str(p.name)+'/'+member,g))
   elif p.suffix.lower() in ('.gpkg','.geojson','.shp'):
    if canonical.lower().replace('.shp','') not in p.stem.lower():
     continue
    candidates.append((p.name,gpd.read_file(p)))
  if len(candidates)!=1:
   raise ValueError(f'Expected exactly one explicitly named Conestoga/Lancaster flood-extent layer; found {len(candidates)}. See acquisition.json')
  name,g=candidates[0]
  if g.empty or g.crs is None:
   raise ValueError('Selected Ida flood extent has no features or no CRS')
  # Only geometry is repaired; all original authoritative attributes remain.
  # Null/empty rows cannot be reconstructed, and are explicitly audited.
  import pandas as pd
  from shapely import make_valid
  from shapely.ops import unary_union
  def polygonal(geom):
   if geom is None or geom.is_empty:return None
   if geom.geom_type in ('Polygon','MultiPolygon'):return geom
   if geom.geom_type=='GeometryCollection':
    pieces=[x for x in geom.geoms if x.geom_type in ('Polygon','MultiPolygon') and not x.is_empty]
    return unary_union(pieces) if pieces else None
   return None
  kept_idx=[];clean=[];audit=[]
  for idx,geom in g.geometry.items():
   if geom is None or geom.is_empty:
    audit.append({'source_index':str(idx),'action':'dropped_null_or_empty',
                  'original_valid':False,'relative_area_change':None})
    continue
   if geom.geom_type not in ('Polygon','MultiPolygon','GeometryCollection'):
    audit.append({'source_index':str(idx),'action':'dropped_non_polygon',
                  'original_valid':bool(geom.is_valid),'relative_area_change':None})
    continue
   was_valid=bool(geom.is_valid)
   candidate=geom if was_valid else make_valid(geom)
   fixed=polygonal(candidate)
   if fixed is None or fixed.is_empty or not fixed.is_valid:
    audit.append({'source_index':str(idx),'action':'dropped_unrepairable',
                  'original_valid':was_valid,'relative_area_change':None})
    continue
   relative=abs(fixed.area-geom.area)/max(abs(geom.area),1e-12)
   action=('unchanged' if was_valid and geom.geom_type in ('Polygon','MultiPolygon')
           else 'repaired_polygonal_components')
   audit.append({'source_index':str(idx),'action':action,'original_valid':was_valid,
                 'relative_area_change':relative})
   kept_idx.append(idx);clean.append(fixed)
  if not kept_idx:raise ValueError('No valid polygonal Ida flood extent remains after repair; manual review required')
  g=g.loc[kept_idx].copy()
  g.geometry=gpd.GeoSeries(clean,index=g.index,crs=g.crs)
  if not g.geometry.is_valid.all() or g.geometry.is_empty.any():
   raise ValueError('Sanitized Ida polygons still invalid; manual intervention required')
  audit_path=self.data/'bench50/derived/ida_flood_geometry_audit.csv'
  audit_path.parent.mkdir(parents=True,exist_ok=True)
  pd.DataFrame(audit).to_csv(audit_path,index=False)
  county=gpd.read_file(self.path('lan_pop')).to_crs(26918).geometry.union_all()
  projected=g.to_crs(26918)
  clipped=projected.loc[projected.geometry.intersects(county)].copy()
  if clipped.empty or clipped.geometry.union_all().intersection(county).area<=1000:
   raise ValueError('Selected Ida event polygons do not meaningfully overlap Lancaster')
  self.gpkg(clipped.to_crs(4326),'event_flood')
  self.note('ida_event_extent',{'source':name,'event':'Hurricane Ida September 2021',
           'geometry_audit':str(audit_path.relative_to(self.data)),
           'repaired_or_removed_features':sum(x['action']!='unchanged' for x in audit),
           'source_feature_count':len(audit),'preserved_polygon_count':len(g),
           'features_flagged_area_change_gt_2_pct':sum(float(x.get('relative_area_change') or 0)>0.02 for x in audit),
           'source_sha256':record.get('sha256'),
           'selection':'exact USGS 2021 Conestoga River Lancaster Flood Extent archive member',
           'limitations':'USGS modeled reconstruction and HWMs; cannot infer all property-specific water depths/timing.'})
 def flood_diag(self):
  import geopandas as gpd
  import pandas as pd
  self.need('event_flood','lan_pop')
  flood=gpd.read_file(self.path('event_flood')).to_crs(26918)
  pop=gpd.read_file(self.path('lan_pop')).to_crs(26918)
  geom=flood.geometry.union_all()
  buffered=geom.buffer(30)
  self.gpkg(gpd.GeoDataFrame({'boundary':['buffered_sensitivity']},geometry=[buffered],crs=26918).to_crs(4326),'flood_sensitivity')
  count_col='P1_001N'
  if count_col not in pop:raise ValueError('Lancaster population field missing')
  values=numeric(pop,count_col).fillna(0)
  total=values.sum();bad=total*1.25
  self.csv(pd.DataFrame([{'product':'Draft exposure count','study_area_total_residents':total,
       'estimated_exposed_residents':bad}]),'flood_draft')
  self.note('flood_diagnostic',{'known_error':'Draft exposure 25% greater than total study-area population, deliberately invalid',
            'alternate_boundary':'30m hypothetical outward sensitivity buffer, NOT an independent observed flood reconstruction'})
 def environmental_monitoring(self):
  """Real 2024 EPA PM2.5 observations, explicitly modeled IDW surfaces.

  Replaces unavailable 2020/2024 Landsat inputs with a genuine environmental
  monitoring evaluation. Fixed-site holdout observations are never used to
  train the displayed IDW rasters; diagnostic bias is a controlled fixture.
  """
  import geopandas as gpd
  import numpy as np
  import pandas as pd
  import rasterio
  from rasterio.transform import from_origin
  from scipy.spatial import cKDTree
  from shapely import contains_xy
  self.need('pm_obs','epa_raw')
  samples=gpd.read_file(self.path('pm_obs'))
  if samples.empty or samples.crs is None or not {'site_id','pm25_ug_m3'}.issubset(samples.columns):
   raise ValueError('Prepared EPA monitor observations are missing source identifier/target')
  samples['pm25_ug_m3']=numeric(samples,'pm25_ug_m3')
  samples=samples.loc[samples['pm25_ug_m3'].between(0,200)&samples.geometry.notna()
                      &~samples.geometry.is_empty].sort_values('site_id').reset_index(drop=True)
  if len(samples)<25 or samples['site_id'].duplicated().any():
   raise ValueError('Insufficient distinct valid EPA monitoring sites')
  # An *observed* site is held out every fifth site in sorted site-ID order,
  # giving a consistent model-evaluation sample without input leakage.
  withheld=samples.iloc[::5].copy()
  training=samples.drop(index=withheld.index).copy()
  if len(training)<20 or len(withheld)<5:raise ValueError('Insufficient training/withheld EPA sites')
  self.gpkg(training,'env_train')
  self.gpkg(withheld,'env_holdout')
  projected=training.to_crs('EPSG:5070')  # appropriate regional metric CRS
  xyz=np.column_stack([projected.geometry.x.to_numpy(),projected.geometry.y.to_numpy()])
  observed=projected['pm25_ug_m3'].to_numpy(dtype='float64')
  hull=projected.geometry.union_all().convex_hull
  minx,miny,maxx,maxy=hull.bounds
  span=max(maxx-minx,maxy-miny)
  cell=span/260.0
  if not np.isfinite(cell) or cell<=0:raise ValueError('EPA monitor study extent degenerate')
  padx=0.015*span;pady=0.015*span
  minx-=padx;maxx+=padx;miny-=pady;maxy+=pady
  width=int(np.ceil((maxx-minx)/cell));height=int(np.ceil((maxy-miny)/cell))
  if width*height>130000 or width<10 or height<10:
   raise ValueError('EPA raster target grid outside bounded regional size')
  transform=from_origin(minx,maxy,cell,cell)
  columns=np.arange(width,dtype='float64')
  rows=np.arange(height,dtype='float64')
  xx,yy=np.meshgrid(minx+(columns+0.5)*cell,maxy-(rows+0.5)*cell)
  locations=np.column_stack([xx.ravel(),yy.ravel()])
  mask=contains_xy(hull,locations[:,0],locations[:,1]).reshape(height,width)
  if mask.mean()<0.05:raise ValueError('Monitoring coverage has insufficient spatial support')
  tree=cKDTree(xyz)
  preds={}
  profile={'driver':'GTiff','height':height,'width':width,'count':1,
    'dtype':'float32','crs':'EPSG:5070','transform':transform,
    'nodata':-9999.0,'compress':'deflate','tiled':True}
  for neighbors,alias in ((4,'env_k4'),(8,'env_k8')):
   dist,idx=tree.query(locations,k=neighbors)
   weights=1.0/np.maximum(dist,1.0)**2
   weights/=weights.sum(axis=1,keepdims=True)
   values=(weights*observed[idx]).sum(axis=1).reshape(height,width)
   arr=np.where(mask,values,-9999.0).astype('float32')
   dest=self.path(alias);dest.parent.mkdir(parents=True,exist_ok=True)
   with rasterio.open(dest,'w',**profile) as sink:sink.write(arr,1)
   self.results[alias]={'raster_pixels':int(width*height),
       'valid_fraction':round(float(mask.mean()),4),'training_sites':len(training)}
   preds[alias]=arr
  # Diagnostic example deliberately adds a +2 µg/m³ bias to the eastern
  # 30% of the training-support raster; the cause is private.
  shift=xx>np.quantile(xx[mask],0.7)
  biased=np.where(mask,preds['env_k8']+np.where(shift,2.0,0.0),-9999.0).astype('float32')
  dest=self.path('env_biased')
  with rasterio.open(dest,'w',**profile) as sink:sink.write(biased,1)
  self.results['env_biased']={'raster_pixels':int(width*height),'diagnostic':True}
  methods=pd.DataFrame([
   {'surface':'epa_2024_idw_4_neighbors.tif','method':'inverse distance weighting','neighbors':4,
     'power':2.0,'training_site_count':len(training),'withheld_site_count':len(withheld),
     'source':'US EPA 2024 PM2.5 annual AQS monitoring sites','units':'micrograms per cubic meter',
     'support':'training-site convex hull; screening interpolation only'},
   {'surface':'epa_2024_idw_8_neighbors.tif','method':'inverse distance weighting','neighbors':8,
     'power':2.0,'training_site_count':len(training),'withheld_site_count':len(withheld),
     'source':'US EPA 2024 PM2.5 annual AQS monitoring sites','units':'micrograms per cubic meter',
     'support':'training-site convex hull; screening interpolation only'}])
  self.csv(methods,'env_methods')
  self.note('environmental_monitoring',{'source':'US EPA annual PM2.5 AQS 2024, selected eligible site summaries',
    'training_site_count':len(training),'withheld_site_count':len(withheld),
    'withheld_selection':'every fifth observation ordered by site ID, not spatial-block CV',
    'surface_method':'IDW power 2, k=4 versus k=8; masked to training convex hull',
    'diagnostic_known_cause':'the second draft adds +2 µg/m3 to eastmost 30% of valid raster pixels',
    'limitations':'Not observed ambient PM2.5 at unmonitored sites; spatial representativeness, temporal comparability, site holdout dependence, exposure inference and uncertainty require review.'})

 def environment(self):
  import rasterio
  from rasterio.warp import reproject,Resampling
  import numpy as np
  from shapely.geometry import box
  import geopandas as gpd
  # Real Landsat 2020/2024 reflectance scenes and QA, not synthetic imagery.
  def ndvi(year,scene,alias):
   bands={}
   for name in ('SR_B4','SR_B5','QA_PIXEL'):
    path=self.data/f'additional/E01_{year}_{scene}_{name}.tif'
    if not path.is_file():raise FileNotFoundError(f'Landsat input missing {path.name}')
    bands[name]=path
   with rasterio.open(bands['SR_B4']) as red, rasterio.open(bands['SR_B5']) as nir, rasterio.open(bands['QA_PIXEL']) as qa:
    if not (red.transform==nir.transform==qa.transform and red.crs==nir.crs==qa.crs and red.shape==nir.shape==qa.shape):
     raise ValueError(f'Landsat {year} scene {scene} input bands are not pixel-aligned')
    r=red.read(1).astype('float32')*0.0000275-0.2
    n=nir.read(1).astype('float32')*0.0000275-0.2
    q=qa.read(1).astype('uint32')
    # Landsat Collection 2 Level-2 QA_PIXEL bits 0–5 exclude fill/dilated cloud/
    # cirrus/cloud/shadow/snow. Additional optical quality checks remain necessary.
    good=((q&0b111111)==0)&np.isfinite(r)&np.isfinite(n)&(n+r>0.001)
    if np.any(good):
     quality=((n-r)/(n+r)).astype('float32')
     good &= np.isfinite(quality) & (np.abs(quality)<=1.01)
    else:quality=np.full(red.shape,np.nan,dtype='float32')
    out=np.where(good,quality,-9999).astype('float32')
    if good.mean()<0.25:raise ValueError(f'Landsat {year} scene {scene}: QA leaves <25% valid pixels')
    p=red.profile.copy();p.update(count=1,dtype='float32',nodata=-9999,compress='deflate')
    dest=self.path(alias);dest.parent.mkdir(parents=True,exist_ok=True)
    with rasterio.open(dest,'w',**p) as ds:ds.write(out,1)
    self.results[alias]={'pixels':int(good.size),'valid_fraction':round(float(good.mean()),3)}
    return dest
  def pair_diff(a,b,alias):
   with rasterio.open(a) as early,rasterio.open(b) as late:
    baseline=early.read(1)
    if early.shape!=late.shape or early.transform!=late.transform or early.crs!=late.crs:
     follow=np.full(early.shape,-9999,dtype='float32')
     reproject(source=late.read(1),destination=follow,
        src_transform=late.transform,src_crs=late.crs,src_nodata=-9999,
        dst_transform=early.transform,dst_crs=early.crs,dst_nodata=-9999,
        resampling=Resampling.bilinear)
    else:follow=late.read(1)
    valid=(baseline!=-9999)&(follow!=-9999)&np.isfinite(baseline)&np.isfinite(follow)
    if valid.mean()<0.2:raise ValueError('Co-registered Landsat scenes have insufficient valid overlap')
    delta=np.where(valid,follow-baseline,-9999).astype('float32')
    profile=early.profile.copy();dest=self.path(alias)
    with rasterio.open(dest,'w',**profile) as ds:ds.write(delta,1)
    self.results[alias]={'valid_fraction':round(float(valid.mean()),3)}
    return baseline,follow,valid,profile,early.bounds,early.crs
  a=ndvi(2020,1,'ndvi_2020');b=ndvi(2024,1,'ndvi_2024')
  a2=ndvi(2020,2,'ndvi20_alt');b2=ndvi(2024,2,'ndvi24_alt')
  baseline,follow,valid,profile,bounds,crs=pair_diff(a,b,'ndvi_diff_a')
  # Deliberately mismatched product: state average instead of temporal change.
  wrong=np.where(valid,(follow+baseline)/2,-9999).astype('float32')
  with rasterio.open(self.path('ndvi_diff_b'),'w',**profile) as ds:ds.write(wrong,1)
  self.results['ndvi_diff_b']={'valid_fraction':round(float(valid.mean()),3)}
  # The second genuine scene pair is supplied as inputs for parameter sensitivity.
  bbox=gpd.GeoDataFrame({'study':['Harrisburg local scene extent']},geometry=[box(*bounds)],crs=crs)
  self.gpkg(bbox.to_crs(4326),'river_context')
  lc=self.path('nlcd24')
  if lc.is_file():
   dest=self.path('landcover')
   shutil.copy2(lc,dest);self.results['landcover']=dest.stat().st_size
  self.note('vegetation_diagnostic',{'scene_input':'Landsat C2 L2 2020/2024, two genuine candidate acquisitions in each year',
        'screening':'Landsat QA bits 0-5 and standard reflectance scaling; scenes need date/season/sensor/registration audit',
        'difference':'A is temporal NDVI difference; B is state average, an intentionally incorrect change estimator',
        'independent_validation':'No independently annotated habitat land-cover reference labels; ENV_VAL unapproved until supplied.'})
 def package(self,force=False,questions=None):
  report=[];counts=Counter();question_map={}
  if questions:
   question_map=read_json(questions)
   expected={f'{d}_{k}_01' for d in DOMAINS for k in KINDS}
   if set(question_map)!=expected or not all(isinstance(q,str) and q.strip() for q in question_map.values()):
    raise ValueError('Private question file must map all 50 exact task IDs to nonempty prompts')
  for domain in DOMAINS:
   for idx,kind in enumerate(KINDS):
    tid=f'{domain}_{kind}_01'
    aliases=SPEC[domain][idx]
    missing=[a for a in aliases if a in self.invalid_aliases or not self.path(a).is_file()]
    status='inputs_present_unreviewed' if not missing else 'blocked'
    record={'task_id':tid,'status':status,'missing':missing,'files':[],
            'scientifically_accepted':False,'manual_agent':AGENTS[domain]}
    if not missing:
     target=self.tasks/tid
     if target.exists():
      if not force:
       record['status']='existing_package_not_overwritten'
       report.append(record);counts[record['status']]+=1;continue
      # Refuse to overwrite any researcher edit or agent-produced artifact.
      # --force replaces ONLY a verified, pristine generated task package.
      def pristine_package(t):
       manifest=t/'input_manifest.json'
       if not manifest.is_file():return False
       try:
        recorded=read_json(manifest)['files']
        required={'input_manifest.json','inputs'}
        present={x.name for x in t.iterdir()}
        if present-required not in (set(),{'question.txt'}):return False
        expected={x['name'] for x in recorded}
        available={x.name for x in (t/'inputs').iterdir()}
        if expected!=available:return False
        if any(checksum(t/'inputs'/x['name'])!=x['sha256'] for x in recorded):return False
        if 'question.txt' in present:
         if tid not in question_map or (t/'question.txt').read_text().strip()!=question_map[tid].strip():return False
        return True
       except (OSError,ValueError,KeyError,TypeError):return False
      if not pristine_package(target):
       record['status']='existing_package_protected';report.append(record);counts[record['status']]+=1;continue
      shutil.rmtree(target)
     (target/'inputs').mkdir(parents=True)
     for alias in aliases:
      source=self.path(alias)
      dest=target/'inputs'/source.name
      if dest.exists():raise ValueError('Duplicate visible filename in one task: '+source.name)
      shutil.copy2(source,dest)
      record['files'].append({'name':dest.name,'size':dest.stat().st_size,'sha256':checksum(dest),
                              'source_path':str(source.relative_to(self.data))})
      # Cartography's validated metadata convention: per-file JSON sidecar.
      # Propagate only audited ACS+NYC NTA provenance, never private answers.
      if alias in ('nta_bk','nta_qn','nta_bx'):
       sidecar=source.with_name(source.name+'.metadata.json')
       if not sidecar.is_file():raise ValueError('Missing audited NTA provenance sidecar: '+source.name)
       doc=read_json(sidecar)
       if not all(doc.get(x) for x in ('source_url','custodian','license','valid_time')):
        raise ValueError('NTA provenance missing one of source, custodian, license or reference time')
       destination=target/'inputs'/sidecar.name
       shutil.copy2(sidecar,destination)
       record['files'].append({'name':destination.name,'size':destination.stat().st_size,
              'sha256':checksum(destination),'source_path':str(sidecar.relative_to(self.data))})
     (target/'input_manifest.json').write_text(safe_json({'status':'inputs_present_unreviewed',
           'benchmark_variant':BENCHMARK_VARIANT,
           'files':[{'name':f['name'],'size':f['size'],'sha256':f['sha256']} for f in record['files']],
           'note':'Not scientific approval; source provenance is recorded separately.'}))
     if tid in question_map:
      (target/'question.txt').write_text(question_map[tid].strip()+'\n')
    report.append(record);counts[record['status']]+=1
  self.tasks.mkdir(parents=True,exist_ok=True)
  summary={'created_utc':utc(),'benchmark_variant':BENCHMARK_VARIANT,
           'revised_task_domains':['URB','ENV'],'total':50,
           'status_counts':dict(counts),'tasks':report,
           'derived_status':self.results,'build_failures':self.failures,
           'notes':'Source presence only; independent reference calculations/fixture review still required.'}
  semantic_gates={
   'park_access_not_certified':['CART_PAR_01','CART_WRK_01','CART_VAL_01','SPA_SEL_01','SPA_PAR_01','URB_VAL_01'],
   'synthetic_not_official_release':['DPM_PAR_01'],
   'static_snapshots_not_live_service':['WEB_DIA_01'],
   'wbd_units_not_independent_point_watersheds':['HYD_DIA_01'],
   'surrogate_not_physical_simulation':['HYD_VAL_01'],
   'no_predictors_for_regression':['MOD_SEL_01','MOD_PAR_01','MOD_WRK_01','MOD_DIA_01','MOD_VAL_01'],
   'flood_buffer_is_sensitivity_only':['DIS_PAR_01'],
   'historical_fema_effective_date_unverified':['DIS_VAL_01'],
   'urban_housing_allocation_is_hypothetical':[f'URB_{x}_01' for x in KINDS],
   'environmental_pm_surface_is_modeled':[f'ENV_{x}_01' for x in KINDS],
   'site_holdout_not_spatial_block_cv':['ENV_VAL_01'],
   'ida_polygon_repair_requires_audit':[f'DIS_{x}_01' for x in ('SEL','PAR','WRK','DIA')],
  }
  for name,ids in semantic_gates.items():
   for row in report:
    if row['task_id'] in ids:
     row.setdefault('scientific_review_requirements',[]).append(name)
  for row in report:
   if row['status']=='inputs_present_unreviewed' and row.get('scientific_review_requirements'):
    row['status']='inputs_present_with_semantic_gaps'
  summary['status_counts']=dict(Counter(x['status'] for x in report))
  (self.data/'bench50/completion_report.json').write_text(safe_json(summary))
  lines=['# Manual GIS agents — 50 question data readiness','',
         'Benchmark version: '+BENCHMARK_VARIANT,
         'Urban Planning and Environmental Science questions are revised; use the matching private question JSON.','',
         'These are **input candidates**, not scientific acceptance or successful agent runs.','',
         'No Agent Builder was invoked; original specialized agents remain unchanged.','',
         '| Task | Package status | Missing inputs | Scientific/wording issues |',
         '|---|---|---|---|']
  for row in report:
   lines.append(f"| {row['task_id']} | {row['status']} | {', '.join(row['missing']) or '—'} | {', '.join(row.get('scientific_review_requirements',[])) or '—'} |")
  lines+=['','## Data preparation problems','']
  for k,v in self.failures.items():lines.append(f'- **{k}:** {v}')
  if not self.failures:lines.append('None reported by the fixture preparation steps.')
  lines+=['','## Scientific gates still outstanding','',
       '- Verify external source and temporal applicability, park eligibility, and geographic support.',
       '- Review that each diagnostic actually contains a documented, scientifically meaningful disagreement.',
       '- Supply independent reference labels/answers; input presence is not model correctness.',
       '- Run the original manual agents self-tests and pilot all five task types per specialty.',
       '- Resolve question wording where scenarios are controlled rather than actual publisher releases.',
       '- Keep hidden private/ files out of agent inputs and Git.', '']
  (self.data/'bench50/completion_report.md').write_text('\n'.join(lines))
  return summary
 def build(self,force=False,questions=None):
  steps=[('nta_demographics',self.demographics),('parks_and_area',self.parks),
    ('cartography_diagnostics',self.cartography_fixtures),('school_diagnostic',self.school_diag),
    ('facilities_diagnostic',self.facility_diag),('modeling_inputs',self.pm25),
    ('web_diagnostic',self.web_diag),('health_indicators',self.health_diag),
    ('cdc_svi',self.svi),('bronx_neighborhood_scenarios',self.planning_allocations),
    ('outlet',self.outlet),('storm_scenario',self.storm_scenario),
    ('watershed_and_hydrograph',self.hydro_diag),
    ('ida_event_flood',self.flood_event),('flood_diagnostics',self.flood_diag),
    ('environmental_pm25',self.environmental_monitoring)]
  for name,fn in steps:self.run(name,fn)
  # Do not silently repackage an OLD, invalid NTA fixture after new scientific
  # checks fail. Prior derived files may still exist on disk.
  if 'nta_demographics' in self.failures:
   # Do not package stale demographic outputs, even if previous builds left
   # plausible-looking GeoPackages on disk. Unaffected task data can proceed.
   self.invalid_aliases.update((
    'nta_bk','nta_qn','nta_bx','park_nta','park_polygons',
    'map_older_a','map_older_b','map_review',
    'cart_draft_a','cart_draft_b','cart_park_draft',
    'school_summary_a','school_summary_b',
   ))
   self.note('acs_nta_packaging_block',{
    'status':'blocked_for_demographic_dependent_questions',
    'reason':self.failures['nta_demographics'],
    'invalid_aliases':sorted(self.invalid_aliases),
    'note':'Existing derived files may be stale; never use them as trusted inputs.'
   })
  return self.package(force=force,questions=questions)

def np_where_positive(values,a,b):
 import numpy as np
 return np.where(values.to_numpy()>0,a,b)

def verify_existing_packages(data):
 """Read-only fingerprint, structural and original-agent visibility checks."""
 import geopandas as gpd
 import rasterio
 import pandas as pd
 root=Path(data)/'bench50/tasks'
 result={};ok=0
 for d in DOMAINS:
  for kind in KINDS:
   tid=f'{d}_{kind}_01';path=root/tid
   if not path.exists():
    result[tid]={'status':'missing'};continue
   issues=[];checks=[]
   manifest=path/'input_manifest.json'
   if not manifest.is_file():issues.append('missing_manifest')
   else:
    try:
     descriptor=read_json(manifest)
     if descriptor.get('benchmark_variant')!=BENCHMARK_VARIANT:
      issues.append('obsolete_or_missing_benchmark_variant')
     specs=descriptor['files']
     expected={x['name'] for x in specs}
     listed={f.name for f in (path/'inputs').iterdir() if f.is_file()} if (path/'inputs').exists() else set()
     if expected!=listed:issues.append('file_list_mismatch')
     for spec in specs:
      name=spec['name'];fp=path/'inputs'/name
      if not fp.is_file() or checksum(fp)!=spec['sha256']:
       issues.append('missing_or_checksum_error:'+name);continue
      if fp.stat().st_size!=spec['size']:
       issues.append('size_changed:'+name);continue
      try:
       ext=fp.suffix.lower()
       if ext in ('.gpkg','.geojson','.shp'):
        src=gpd.read_file(fp,rows=3)
        if src.empty or src.crs is None:raise ValueError('Empty/no CRS')
        if name.startswith('nta_population_') and name.endswith('.gpkg'):
         src=gpd.read_file(fp)
         required={'age65_share_pct','age65_count_estimate','total_population_estimate'}
         if not required.issubset(src.columns):
          raise ValueError('Missing audited ACS numerator/denominator for NTA')
         count=pd.to_numeric(src['age65_count_estimate'],errors='coerce')
         pop=pd.to_numeric(src['total_population_estimate'],errors='coerce')
         pct=pd.to_numeric(src['age65_share_pct'],errors='coerce')
         if (pct.dropna().lt(0)|pct.dropna().gt(100)).any():
          raise ValueError('Impossible NTA age65 percentage outside [0,100]')
         if (count.notna() & pop.notna() & (count.gt(pop)|count.lt(0))).any():
          raise ValueError('NTA age65 counts exceed total population or are negative')
         if ((pct.notna() & pop.lt(100)) |
             (pct.notna() & (pct-100*count/pop).abs().gt(1e-5))).any():
          raise ValueError('NTA share/denominator mismatch or insufficient denominator')
         if pct.notna().sum()<25:
          raise ValueError('Fewer than 25 populated NTA age65 estimates')
         if name+'.metadata.json' not in expected:
          raise ValueError('Missing documented Census/NYC provenance sidecar in input manifest')
       elif ext in ('.tif','.tiff'):
        with rasterio.open(fp) as raster:
         if not raster.crs or raster.count<1 or raster.width<1:raise ValueError('Invalid georeferenced raster')
       elif ext=='.csv':
        if pd.read_csv(fp,nrows=2).empty:raise ValueError('Empty CSV')
       elif ext=='.json':
        read_json(fp)
       elif ext=='.png':
        import struct
        with fp.open('rb') as io:
         if io.read(8)!=bytes.fromhex('89504e470d0a1a0a'):raise ValueError('PNG signature wrong')
       else:raise ValueError('Unrecognized input extension')
       checks.append(name)
      except (OSError,ValueError,RuntimeError) as exc:
       issues.append('invalid_format:'+name+':'+str(exc)[:100])
    except (ValueError,TypeError,KeyError) as exc:issues.append('bad_manifest:'+str(exc)[:100])
   result[tid]={'status':'verified' if not issues else 'failed','issues':issues,
                'checked_files':checks,'count':len(checks)}
   ok+=not issues
 summary={'created_utc':utc(),'packages_verified':ok,'packages_total':50,
          'packages':result,'not_scientific_acceptance':True}
 target=Path(data)/'bench50/package_verification.json';target.parent.mkdir(parents=True,exist_ok=True)
 target.write_text(safe_json(summary))
 print(f'Existing manual-agent input packages: {ok}/50 checks passed. See {target}')
 return summary

def manual_preflight():
 print('Checking original ten manual agent scripts (offline --self-test only; no LLM use):')
 bad=0
 for code,path in AGENTS.items():
  original=REPO/path
  if not original.exists():
   print(code,'MISSING',original);bad+=1;continue
  try:
   result=subprocess.run([sys.executable,str(original),'--self-test'],capture_output=True,text=True,timeout=180)
   status='PASS' if result.returncode==0 else 'FAIL'
   print(code,status, f'({result.returncode})')
   if result.returncode:
    bad+=1;print((result.stdout+'\n'+result.stderr)[-700:])
  except Exception as exc:
   bad+=1;print(code,'FAIL',type(exc).__name__,str(exc)[:150])
 return bad

def test_suite():
 import unittest
 class Tests(unittest.TestCase):
  def test_catalog_complete(self):
   self.assertEqual(len(AGENTS),10)
   self.assertEqual(len(SPEC),10)
   self.assertTrue(all(len(x)==5 for x in SPEC.values()))
   self.assertEqual({x for row in SPEC.values() for files in row for x in files}-{*ALIASES},set())
  def test_no_scientific_autocertification(self):
   with tempfile.TemporaryDirectory() as d:
    m=Benchmark(Path(d)); report=m.package()
    self.assertEqual(report['total'],50)
    self.assertEqual(report['status_counts'],{'blocked':50})
    self.assertTrue(all(not r['scientifically_accepted'] for r in report['tasks']))
  def test_package_files_and_checksum(self):
   with tempfile.TemporaryDirectory() as d:
    m=Benchmark(Path(d));p=m.path('bk_fac');p.parent.mkdir(parents=True)
    p.write_text('uid,bin\n1,1001\n')
    # Without other requirements it still cannot fabricate a complete pack.
    r=m.package();dpm=next(t for t in r['tasks'] if t['task_id']=='DPM_SEL_01')
    self.assertEqual(dpm['status'],'blocked')
  def test_private_nonleak(self):
   with tempfile.TemporaryDirectory() as d:
    m=Benchmark(Path(d));m.note('diagnostic',{'answer':'secret'})
    self.assertFalse((m.tasks/'diagnostic.json').exists())
  def test_agent_paths(self):
   self.assertEqual(len({*AGENTS.values()}),10)
  def test_no_hidden_fields_in_manifests(self):
   with tempfile.TemporaryDirectory() as d:
    m=Benchmark(Path(d));p=m.path('bk_fac');q=m.path('bk_school');p.parent.mkdir(parents=True)
    p.write_text('uid\n1\n');q.write_text('simulated geopackage bytes')
    r=m.package();row=next(x for x in r['tasks'] if x['task_id']=='DPM_SEL_01')
    self.assertEqual(row['status'],'inputs_present_unreviewed')
    manifest=(m.tasks/'DPM_SEL_01/input_manifest.json').read_text()
    self.assertNotIn('diagnostic',manifest)
    self.assertNotIn('SEL',manifest)
  def test_verified_package_force_replaces_only_pristine(self):
   with tempfile.TemporaryDirectory() as d:
    b=Benchmark(Path(d));a=b.path('bk_fac');c=b.path('bk_school')
    a.parent.mkdir(parents=True);a.write_text('uid,bin\n1,10\n')
    c.write_text('dummy stub for presence-only metadata test')
    r=b.package();self.assertEqual(next(x['status'] for x in r['tasks'] if x['task_id']=='DPM_SEL_01'),'inputs_present_unreviewed')
    r=b.package(force=True);self.assertEqual(next(x['status'] for x in r['tasks'] if x['task_id']=='DPM_SEL_01'),'inputs_present_unreviewed')
    target=b.tasks/'DPM_SEL_01/inputs'/a.name;target.write_text('user edit')
    r=b.package(force=True);self.assertEqual(next(x['status'] for x in r['tasks'] if x['task_id']=='DPM_SEL_01'),'existing_package_protected')
    self.assertEqual(target.read_text(),'user edit')

  def test_bronx_reconciles_only_nonconflicting_bbl_duplicates(self):
   import geopandas as gpd
   import pandas as pd
   from shapely.geometry import box
   with tempfile.TemporaryDirectory() as td:
    b=Benchmark(Path(td)); root=b.data
    nta=b.path('bx_nta');nta.parent.mkdir(parents=True,exist_ok=True)
    nta.write_text('presence checked in parcels step, not read')
    n=1050
    keys=[f'20000{x:05d}' for x in range(n)]
    records=[{'bbl':k,'lotarea':'350','unitsres':'2'} for k in keys]
    records.append(dict(records[0]))                    # genuinely identical
    records.append({'bbl':keys[1],'lotarea':'350','unitsres':'9'})  # conflicting
    a=root/'raw/N05/N05_bronx.csv';a.parent.mkdir(parents=True,exist_ok=True)
    pd.DataFrame(records).to_csv(a,index=False)
    geoms=[box(-73.95+(i%40)*0.001,40.80+(i//40)*0.001,
               -73.9496+(i%40)*0.001,40.8004+(i//40)*0.001) for i in range(n)]
    # Multipart geometry for one real tax-lot ID, not two independent lots.
    keys_with_dup=keys+[keys[2]]
    geoms.append(box(-73.9495+2*0.001,40.8005,-73.9492+2*0.001,40.8008))
    p=root/'raw/N06/N06_bronx.geojson';p.parent.mkdir(parents=True,exist_ok=True)
    gpd.GeoDataFrame({'BBL':keys_with_dup},geometry=geoms,crs='EPSG:4326').to_file(p,driver='GeoJSON')
    (root/'manifest.json').write_text(safe_json({'sources':{
     'N05':{'files':[{'name':a.name,'relative_path':str(a.relative_to(root)),'sha256':checksum(a)}]},
     'N06':{'files':[{'name':p.name,'relative_path':str(p.relative_to(root)),'sha256':checksum(p)}]}}}))
    b.parcels()
    result=gpd.read_file(b.path('parcels'))
    self.assertEqual(len(result),n-1)
    self.assertTrue(result['parcel_key'].is_unique)
    audit=pd.read_csv(root/'bench50/derived/bronx_parcel_bbl_audit.csv',dtype=str)
    self.assertIn('excluded_conflicting_attributes',set(audit['status']))
    self.assertEqual(b.results['urban_scenarios'],2)
  def test_ida_exact_archive_member_excludes_other_polygons(self):
   import geopandas as gpd
   from shapely.geometry import box
   import zipfile
   with tempfile.TemporaryDirectory() as td:
    b=Benchmark(Path(td));root=b.data
    lan=b.path('lan_pop');lan.parent.mkdir(parents=True,exist_ok=True)
    gpd.GeoDataFrame({'P1_001N':[100]},geometry=[box(-76.4,40.0,-76.2,40.15)],
                     crs='EPSG:4326').to_file(lan,driver='GPKG')
    target=root/'additional/real_ida.zip';target.parent.mkdir(parents=True,exist_ok=True)
    directory=root/'zipbuild';directory.mkdir()
    members=[]
    for name in ('2021_Conestoga_River_Lancaster_Flood_Extent',
                 'Other_Flood_Extent'):
     sub=directory/'2021_Hurricane_Ida_Flood_Maps'/'2021_Conestoga_River_Lancaster'
     sub.mkdir(parents=True,exist_ok=True)
     gpd.GeoDataFrame({'label':[name]},geometry=[box(-76.38,40.01,-76.35,40.04)],
                      crs='EPSG:4326').to_file(sub/(name+'.shp'))
    with zipfile.ZipFile(target,'w') as archive:
     for file in directory.rglob('*'):
      if file.is_file():archive.write(file,file.relative_to(directory))
    member='2021_Hurricane_Ida_Flood_Maps/2021_Conestoga_River_Lancaster/2021_Conestoga_River_Lancaster_Flood_Extent.shp'
    (root/'additional/acquisition.json').write_text(safe_json({'D01':{
     'status':'downloaded_unreviewed','path':str(target.relative_to(root)),
     'sha256':checksum(target),'notes':'USGS 2021 Ida; archive member '+member+'; downstream checks'}}))
    b.flood_event()
    self.assertTrue(b.path('event_flood').is_file())
    self.assertEqual(len(gpd.read_file(b.path('event_flood'))),1)

  def test_acs_ntas_recompute_age_counts_and_refuse_impossible_shares(self):
   import geopandas as gpd
   from shapely.geometry import box
   import pandas as pd
   with tempfile.TemporaryDirectory() as td:
    b=Benchmark(Path(td))
    age_cols=[f'B01001_{x:03d}E' for x in list(range(20,26))+list(range(44,50))]
    for i,(name,code,fips) in enumerate([
       ('brooklyn','3','047'),('queens','4','081'),('bronx','2','005')]):
     shapes=[box(-74.0+(n%10)*.004,40.50+i*.25+(n//10)*.004,
                 -73.996+(n%10)*.004,40.504+i*.25+(n//10)*.004)
             for n in range(40)]
     nta=gpd.GeoDataFrame({'nta2020':[f'{code}{n:05}' for n in range(40)],
       'borocode':[code]*40},geometry=shapes,crs='EPSG:4326')
     acs_rows=[{'GEOID':'36'+fips+f'{n:06}', 'B01001_001E':1000,
                'age65plus_estimate':9000 if n==0 else 120,
                **{x:10 for x in age_cols}} for n in range(40)]
     acs=gpd.GeoDataFrame(acs_rows,geometry=shapes,crs='EPSG:4326')
     np=b.path({'brooklyn':'bk_nta','queens':'qn_nta','bronx':'bx_nta'}[name])
     ap=b.path({'brooklyn':'bk_acs','queens':'qn_acs','bronx':'bx_acs'}[name])
     np.parent.mkdir(parents=True,exist_ok=True);ap.parent.mkdir(parents=True,exist_ok=True)
     nta.to_file(np,driver='GPKG');acs.to_file(ap,driver='GPKG')
    # Exercise official DCP ID matching offline; do not need web in tests.
    cross_rows=[{'CountyFIPS':fips,'CT2020':f'{n:06}',
                 'NTACode':f'{code}{n:05}'}
                for name,code,fips in [('brooklyn','3','047'),
                                       ('queens','4','081'),('bronx','2','005')]
                for n in range(40)]
    cross_rows.extend({'CountyFIPS':'061','CT2020':f'{n:06}',
                       'NTACode':f'MN{n:04}'} for n in range(1880))
    cross_path=b.data/'prepared/nyc_2020_tract_nta_equivalency.csv'
    pd.DataFrame(cross_rows).to_csv(cross_path,index=False)
    b.demographics()
    for alias in ('nta_bk','nta_qn','nta_bx'):
     src=gpd.read_file(b.path(alias))
     self.assertEqual(len(src),40)
     self.assertTrue(src['age65_share_pct'].between(0,100).all())
     self.assertTrue(src['age65_share_pct'].between(11.99,12.01).all())
     self.assertTrue((src['total_population_estimate']>=1000).all())
     self.assertEqual(src['age65_count_estimate'].sum(),4800)
     self.assertTrue(b.path(alias).with_name(b.path(alias).name+'.metadata.json').is_file())
    self.assertEqual(read_json(b.private/'acs_nta_source_integrity.json')['raw_derived_age65_disagreement'],3)
    packages=b.package()
    p=b.tasks/'CART_SEL_01/inputs'
    self.assertTrue((p/'nta_population_brooklyn.gpkg.metadata.json').is_file())
    self.assertEqual(next(x['status'] for x in packages['tasks']
                           if x['task_id']=='CART_SEL_01'),'inputs_present_unreviewed')
    # Even a bogus, supplied older-adult estimate cannot produce >100%;
    # the twelve original age bins, not that summary, control the share.
    # A genuinely inconsistent source field must not be repackaged.
    bad=gpd.read_file(b.path('bk_acs'))
    bad.loc[:4,age_cols[0]]=2000
    # Raw mismatch now affects >3 NYC tracts (5/120).
    bad.to_file(b.path('bk_acs'),driver='GPKG')
    with self.assertRaisesRegex(ValueError,'ACS age-bin totals'):
     b.demographics()

  def test_fasttrack_urban_housing_allocations(self):
   import geopandas as gpd
   from shapely.geometry import box,Point
   import pandas as pd
   with tempfile.TemporaryDirectory() as td:
    b=Benchmark(Path(td))
    boundaries=[]
    for i in range(50):
     col=i%10;row=i//10
     boundaries.append(box(-73.95+col*.006,40.8+row*.006,
                           -73.944+col*.006,40.806+row*.006))
    n=gpd.GeoDataFrame({'nta2020':[f'BX{i:02}' for i in range(50)],
       'pop_weighted':[1000+i*10 for i in range(50)],
       'age65_share_pct':[15+i*.05 for i in range(50)]},
       geometry=boundaries,crs='EPSG:4326')
    fp=b.path('nta_bx');fp.parent.mkdir(parents=True,exist_ok=True)
    n.to_file(fp,driver='GPKG')
    pnts=[]
    for polygon in boundaries:
     pnts.extend([polygon.representative_point()]*3)
    school_path=b.path('bx_school');school_path.parent.mkdir(parents=True,exist_ok=True)
    gpd.GeoDataFrame({'site_id':list(range(len(pnts)))},
        geometry=pnts,crs='EPSG:4326').to_file(school_path,driver='GPKG')
    b.planning_allocations()
    a=gpd.read_file(b.path('urban_baseline'))
    c=gpd.read_file(b.path('urban_alt'))
    draft=gpd.read_file(b.path('urban_draft'))
    self.assertEqual(len(a),50)
    self.assertAlmostEqual(a['hypothetical_new_units'].sum(),12000,places=4)
    self.assertAlmostEqual(c['hypothetical_new_units'].sum(),12000,places=4)
    self.assertAlmostEqual(draft['hypothetical_new_units'].sum(),14400,places=4)
    self.assertTrue((a['school_record_count']>=1).all())
    self.assertEqual(len(pd.read_csv(b.path('urban_scenarios'))),2)

  def test_fasttrack_environmental_monitoring_has_site_holdout(self):
   import geopandas as gpd
   from shapely.geometry import Point
   import rasterio
   with tempfile.TemporaryDirectory() as td:
    b=Benchmark(Path(td))
    points=[Point(-78+(i%8)*.6,39.5+(i//8)*.55) for i in range(40)]
    gdf=gpd.GeoDataFrame({'site_id':[f'S{i:03}' for i in range(40)],
       'pm25_ug_m3':[5+0.1*(i%10)+0.2*(i//8) for i in range(40)]},
       geometry=points,crs='EPSG:4326')
    fp=b.path('pm_obs');fp.parent.mkdir(parents=True,exist_ok=True);gdf.to_file(fp,driver='GPKG')
    raw=b.path('epa_raw');raw.parent.mkdir(parents=True,exist_ok=True)
    raw.write_text('source_count\n40\n')
    b.environmental_monitoring()
    train=gpd.read_file(b.path('env_train'));hold=gpd.read_file(b.path('env_holdout'))
    self.assertEqual(len(train),32)
    self.assertEqual(len(hold),8)
    self.assertTrue(set(train['site_id']).isdisjoint(set(hold['site_id'])))
    for name in ('env_k4','env_k8','env_biased'):
     with rasterio.open(b.path(name)) as raster:
      self.assertTrue(raster.crs is not None)
      self.assertGreater(int((raster.read(1)!=raster.nodata).sum()),100)
    self.assertTrue(b.path('env_methods').is_file())

  def test_invalid_ida_polygon_repaired_with_audit(self):
   import geopandas as gpd
   import pandas as pd
   from shapely.geometry import box,Polygon
   import zipfile
   with tempfile.TemporaryDirectory() as td:
    b=Benchmark(Path(td))
    lan=b.path('lan_pop');lan.parent.mkdir(parents=True,exist_ok=True)
    gpd.GeoDataFrame({'P1_001N':[100]},geometry=[box(-76.4,40.0,-76.2,40.15)],
                     crs='EPSG:4326').to_file(lan,driver='GPKG')
    target=b.data/'additional/ida.zip';target.parent.mkdir(parents=True,exist_ok=True)
    tmp=b.data/'zipped'
    folder=tmp/'2021_Hurricane_Ida_Flood_Maps'/'2021_Conestoga_River_Lancaster'
    folder.mkdir(parents=True)
    name='2021_Conestoga_River_Lancaster_Flood_Extent'
    bow=Polygon([(-76.38,40.01),(-76.34,40.04),(-76.34,40.01),
                 (-76.38,40.04),(-76.38,40.01)])
    self.assertFalse(bow.is_valid)
    gpd.GeoDataFrame({'name':['invalid','null']},geometry=[bow,None],
      crs='EPSG:4326').to_file(folder/(name+'.shp'))
    with zipfile.ZipFile(target,'w') as z:
     for p in tmp.rglob('*'):
      if p.is_file():z.write(p,p.relative_to(tmp))
    member='2021_Hurricane_Ida_Flood_Maps/2021_Conestoga_River_Lancaster/'+name+'.shp'
    (b.data/'additional/acquisition.json').write_text(safe_json({'D01':{
     'status':'downloaded_unreviewed','path':str(target.relative_to(b.data)),
     'sha256':checksum(target),'notes':'Source archive member '+member+'; verified'}}))
    b.flood_event()
    repaired=gpd.read_file(b.path('event_flood'))
    self.assertEqual(len(repaired),1)
    self.assertTrue(repaired.is_valid.all())
    audit=pd.read_csv(b.data/'bench50/derived/ida_flood_geometry_audit.csv')
    self.assertTrue((audit['action']=='repaired_polygonal_components').any())

  def test_no_agent_ever_run_during_build(self):
   import inspect
   self.assertNotIn('subprocess.run',inspect.getsource(Benchmark.build))
   self.assertNotIn('client.responses',inspect.getsource(Benchmark.build))
 suite=unittest.defaultTestLoader.loadTestsFromTestCase(Tests)
 return unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful()

def main(argv=None):
 ap=argparse.ArgumentParser(description=__doc__)
 ap.add_argument('command',choices=('self-test','build','audit','verify','manual-preflight','print-run'))
 ap.add_argument('--data',type=Path,default=DATA)
 ap.add_argument('--questions',type=Path,help='Private JSON ID->question; not committed to Git')
 ap.add_argument('--task',help='Single task ID for manual-agent command')
 ap.add_argument('--model',default=os.getenv('OPENAI_MODEL'),help='Available model ID to insert in printed manual-agent command (never executed)')
 ap.add_argument('--force',action='store_true',help='Replace only untouched packages proven to match recorded checksums (never user-edited files)')
 opts=ap.parse_args(argv)
 if opts.command=='self-test':return 0 if test_suite() else 1
 if opts.command=='manual-preflight':return 0 if manual_preflight()==0 else 1
 if opts.command=='verify':
  summary=verify_existing_packages(opts.data)
  return 0 if summary['packages_verified']==50 else 1
 m=Benchmark(opts.data)
 if opts.command=='build':
  report=m.build(force=opts.force,questions=opts.questions)
  print('50 task input presence:',report['status_counts'])
  print('Read:',m.data/'bench50/completion_report.md')
  return 0
 if opts.command=='audit':
  target=m.data/'bench50/completion_report.json'
  if not target.exists():
   print('No completion report exists yet: run build first');return 1
  report=read_json(target)
  print('Last recorded input presence:',report['status_counts'])
  print('Read:',m.data/'bench50/completion_report.md');return 0
 if opts.command=='print-run':
  task=opts.task
  if not task or task not in {f'{d}_{k}_01' for d in DOMAINS for k in KINDS}:
   ap.error('print-run requires --task with valid question ID')
  domain=task.split('_')[0]
  directory=m.tasks/task
  if not directory.is_dir() or not (directory/'input_manifest.json').is_file():
   ap.error('Task package is not available; run build and inspect blockers first')
  question=(directory/'question.txt').read_text().strip() if (directory/'question.txt').exists() else None
  if not question and opts.questions:
   q=read_json(opts.questions);question=q.get(task)
  if not question:ap.error('Private question file required: --questions PATH (no question text committed to repo)')
  if not opts.model:ap.error('Set OPENAI_MODEL or pass --model with an available model ID')
  import shlex
  args=[sys.executable,str(REPO/AGENTS[domain]),'--data-dir',str(directory/'inputs'),
        '--output-dir',str(m.data/'bench50/manual_runs'/task),'--question',question,
        '--model',opts.model]
  print('This is a command to run manually, NOT executed by this script:')
  print(shlex.join(args));return 0
 return 2
if __name__=='__main__':raise SystemExit(main())
