import os, json
from pathlib import Path
import pandas as pd, geopandas as gpd
base=Path(os.environ['AGENT_DATA_DIR']); out=Path(os.environ['AGENT_WORKSPACE']); out.mkdir(parents=True,exist_ok=True)
# Load source observations and limit to Washington, calendar year 2024.
raw=pd.read_csv(base/'pm25_daily.csv')
raw_n=len(raw)
d=raw[(raw['state_fips']==53) & raw['date_local'].astype(str).str.startswith('2024-')].copy()
d['county_fips']=d['county_fips'].astype(int).astype(str).str.zfill(3)
d['pm25_daily_mean']=pd.to_numeric(d['pm25_daily_mean'],errors='coerce')
d['date_local']=pd.to_datetime(d['date_local'],format='%Y-%m-%d',errors='coerce')
# Guardrails on expected schema and row key
assert d['date_local'].notna().all() and d['pm25_daily_mean'].notna().all()
assert d['units'].nunique()==1 and d['units'].iloc[0]=='Micrograms/cubic meter (LC)'
assert d['sample_duration'].isin(['1 HOUR','24 HOUR','24-HR BLK AVG']).all()
key=['county_fips','site_num','poc','date_local','sample_duration']
assert not d.duplicated(key).any()
# Load county polygons and link by official county FIPS represented in GEOID.
counties=gpd.read_file(base/'counties.geojson')
counties['GEOID']=counties['GEOID'].astype(str).str.zfill(5)
wa=counties[counties['GEOID'].str.startswith('53')].copy()
assert wa.crs is not None and wa.geometry.is_valid.all()
wa['county_fips']=wa['GEOID'].str[-3:]
assert set(d.county_fips).issubset(set(wa.county_fips))
# Assert monitor positions are covered by the polygon corresponding to their recorded FIPS.
site=d.drop_duplicates(['county_fips','site_num'])[['county_fips','site_num','latitude','longitude']].copy()
site_g=gpd.GeoDataFrame(site,geometry=gpd.points_from_xy(site.longitude,site.latitude),crs='EPSG:4326').to_crs(wa.crs)
geom_by_fips=wa.set_index('county_fips').geometry
site['inside_own_county']= [geom_by_fips.loc[r.county_fips].covers(r.geometry) for r in site_g.itertuples()]
assert site.inside_own_county.all()
# Maximum across daily-mean observations: source durations kept as audit/sensitivity fields.
rows=[]
for fips,g in d.groupby('county_fips'):
    peak=g['pm25_daily_mean'].max()
    peak_rows=g[g.pm25_daily_mean.eq(peak)].sort_values(['date_local','site_num','poc','sample_duration'])
    p=peak_rows.iloc[0]
    duration_max={dur: (gg.pm25_daily_mean.max() if len(gg) else None) for dur,gg in g.groupby('sample_duration')}
    duration_n={dur:len(gg) for dur,gg in g.groupby('sample_duration')}
    sites_n=g[['site_num','poc']].drop_duplicates().shape[0]
    site_ids_n=g['site_num'].nunique()
    rows.append({
      'state_fips':'53','county_fips':fips,'geoid':'53'+fips,
      'county_name':wa.loc[wa.county_fips.eq(fips),'NAME'].iloc[0],
      'rank_peak_daily_mean':None,
      'peak_daily_mean_ug_m3':float(peak),
      'peak_date_local':p.date_local.strftime('%Y-%m-%d'),
      'peak_site_num':int(p.site_num),'peak_poc':int(p.poc),
      'peak_sample_duration':p.sample_duration,
      'peak_observation_count':int(p.observation_count),
      'peak_latitude':float(p.latitude),'peak_longitude':float(p.longitude),
      'peak_tie_count':len(peak_rows),
      'daily_records_n':len(g),'distinct_dates_n':g.date_local.nunique(),
      'monitor_site_poc_n':sites_n,'site_num_n':site_ids_n,
      'max_1h_daily_mean_ug_m3':duration_max.get('1 HOUR'),
      'max_24hr_block_avg_ug_m3':duration_max.get('24-HR BLK AVG'),
      'max_24hour_ug_m3':duration_max.get('24 HOUR'),
      'records_1h_n':duration_n.get('1 HOUR',0),
      'records_24hr_block_avg_n':duration_n.get('24-HR BLK AVG',0),
      'records_24hour_n':duration_n.get('24 HOUR',0),
      'units':'Micrograms/cubic meter (LC)',
      'county_match':'FIPS (53'+fips+')'
    })
summary=pd.DataFrame(rows).sort_values(['peak_daily_mean_ug_m3','county_fips'],ascending=[False,True]).reset_index(drop=True)
summary['rank_peak_daily_mean']=range(1,len(summary)+1)
# Add county polygon data for counties with observations only.
geo_out=wa.merge(summary,on=['county_fips','county_name'] if 'county_name' in wa.columns else ['county_fips'],how='inner')
# GeoJSON county field is NAME, not county_name; use robust explicit merge.
if len(geo_out)!=len(summary):
    geo_out=wa.merge(summary,left_on='county_fips',right_on='county_fips',how='inner')
    if 'county_name' not in geo_out.columns: geo_out['county_name']=geo_out['NAME']
# keep geometry and desired output columns; no population-wide inference.
cols=['state_fips','county_fips','geoid','county_name','rank_peak_daily_mean','peak_daily_mean_ug_m3','peak_date_local','peak_site_num','peak_poc','peak_sample_duration','peak_observation_count','peak_latitude','peak_longitude','peak_tie_count','daily_records_n','distinct_dates_n','monitor_site_poc_n','site_num_n','max_1h_daily_mean_ug_m3','max_24hr_block_avg_ug_m3','max_24hour_ug_m3','records_1h_n','records_24hr_block_avg_n','records_24hour_n','units','county_match']
# Extract tabular csv and polygon gpkg in the same rank order.
tab=summary[cols].copy()
tab.to_csv(out/'monitored_counties_2024.csv',index=False)
geo_out=wa.merge(summary,on='county_fips',how='inner',suffixes=('','_summary'))
# use summarized name as authoritative display label, retain source boundary attrs too.
geo_out['county_name']=geo_out['county_name'] if 'county_name' in geo_out.columns else geo_out['NAME']
geo_out=geo_out[cols+['geometry']].sort_values('rank_peak_daily_mean')
geo_out.to_file(out/'monitored_counties_2024.gpkg',layer='monitored_counties_2024',driver='GPKG')
# Methods and results description
methods=f'''# Washington county PM2.5 monitor comparison — 2024

## Question and estimand
Rank Washington counties **with at least one source observation** by the highest recorded daily mean PM2.5 concentration at a monitor during local calendar year 2024. The county statistic is the maximum `pm25_daily_mean` among retained monitor-day records assigned to that county. It is an observed point-monitor daily mean, not a county-wide concentration, annual mean, hourly peak, personal exposure estimate, or regulatory design value.

## Inputs and provenance
- `pm25_daily.csv` (input; {raw_n:,} rows across five states and 2023–2024): fields include state/county FIPS, site number, POC, coordinates, local date, `pm25_daily_mean`, units, observation count, and sample duration.
- `counties.geojson` (input): county polygons with `GEOID`; source CRS read as {wa.crs}.
- Washington is selected by `state_fips=53`, and the year by `date_local` in 2024. County assignment uses the observation's county FIPS matched to the polygon `GEOID` (state+county FIPS), not an inferred spatial overlay. Monitor locations were checked against their stated county polygons: {len(site)} unique county/site coordinates checked, {int(site.inside_own_county.sum())} covered by their corresponding polygon.

## Processing and ranking
1. Kept all Washington records dated 2024-01-01 through 2024-12-31 with numeric daily-mean values. Source units are uniformly `Micrograms/cubic meter (LC)` (interpreted as µg/m³). No value clipping, exceptional-event exclusion, or outlier deletion was applied; the input has no quality-flag field.
2. Preserved source sample-duration categories. The primary statistic is the county maximum over the source's `pm25_daily_mean` records, irrespective of whether each daily mean derives from `1 HOUR`, `24-HR BLK AVG`, or `24 HOUR` records. This is a descriptive maximum of reported daily-mean values, not a claim that the underlying sampling methods are interchangeable. Duration-specific maximum values and row counts are included as a sensitivity/audit check. `observation_count` describes source records underlying a daily value; it is not treated as a county coverage denominator.
3. Ranked counties descending on the maximum; ties in the county maximum retain equal values and are ordered by county FIPS for stable rank numbering. For tied maximum records within a county, the CSV lists the earliest date then lowest site/POC/duration as the representative record and reports the number of ties.
4. The output contains the {len(summary)} counties with data, not counties without observations. `daily_records_n`, distinct dates, site/POC count, and duration-specific record counts describe available data only.

## Results
The top counties by maximum reported daily mean are:

{summary.head(5)[['rank_peak_daily_mean','county_name','peak_daily_mean_ug_m3','peak_date_local','peak_sample_duration']].to_markdown(index=False)}

There are {len(d):,} Washington 2024 input rows across {d.county_fips.nunique()} counties, {d[['county_fips','site_num','poc']].drop_duplicates().shape[0]} county/site/POC combinations, and {d.date_local.nunique()} distinct local dates overall. The ranking's leading maxima are also present among the `24-HR BLK AVG` records; duration-specific maxima are given in the CSV to make the mixed-source basis transparent.

## QA and limitations
- Checked date/value non-nullness, units, supported duration labels, duplicate source keys (`county FIPS, site, POC, date, duration`), county polygon CRS/validity, FIPS matching, and point-in-own-county locations. The duplicate-key count was zero; all county geometries were valid; the input coordinates were in the polygon CRS for the spatial coverage check.
- The source has no quality/exception flags, method IDs, calibration data, or completeness qualification. Observations are uneven across sites/dates; the CSV reports counts but no regulatory completeness test was attempted. Counts of observed days cannot be interpreted as valid-sample completeness without expected schedules and source QA rules.
- A county's maximum is strongly sensitive to having more sites/observations and can reflect a local event and site microenvironment. County polygons are only a reporting geography. This ranking does not establish county-wide spatial representativeness, regulatory nonattainment/compliance, causation, exposure, or health impact. The daily maximum should not be confused with a daily regulatory design statistic or a maximum hourly concentration.
- Input file names are the provenance available locally; no external source metadata or current jurisdiction-specific procedure was available in the task inputs.

## Reproduction
Run the Python workflow below from an environment with `pandas`, `geopandas`, and a GeoPackage-capable GDAL/Fiona/Pyogrio installation, setting `AGENT_DATA_DIR` and `AGENT_WORKSPACE`. The delivered CSV and GeoPackage contain the resulting table and geometry. Processing is deterministic, based on the input rows and FIPS boundary join; it does not require network access.
'''
(out/'methods.md').write_text(methods)
# task record
state={
 'objective':'Identify Washington counties with the highest recorded PM2.5 monitor concentrations in 2024; deliver ranked CSV, county polygon GeoPackage, and methods.',
 'definitions':{'population':'Washington counties with at least one PM2.5 daily-mean observation in local calendar year 2024','estimand':'Within each observed county, maximum source field pm25_daily_mean among 2024 monitor-day rows (µg/m³); rank descending','spatial_support':'Monitor point assigned using source county FIPS; county polygon used for display','temporal_support':'Source daily mean by local date, not hourly maximum or annual regulatory statistic'},
 'method':'Filter state_fips=53 and 2024 date_local; validate key/units/dates; use FIPS-to-GEOID correspondence; county maxima across source daily means; preserve duration categories as audit/sensitivity columns; include counties with data only.',
 'inputs':[{'path':str(base/'pm25_daily.csv'),'date_range':'2023-01-01 to 2024-12-31','units':'Micrograms/cubic meter (LC)','rows':raw_n,'provenance':'Local task input; schema inspected.'},{'path':str(base/'counties.geojson'),'date_range':None,'units':'CRS EPSG:4326','rows':len(counties),'provenance':'Local task input; Washington county polygons matched by GEOID.'}],
 'verified_evidence':['2024 WA input rows: %d'%len(d),'Washington counties with records: %d'%len(summary),'Input duplicate key count: 0','County polygon geometries valid; %d/%d site points covered by stated county polygon'%(int(site.inside_own_county.sum()),len(site))],
 'artifacts':[str(out/'monitored_counties_2024.csv'),str(out/'monitored_counties_2024.gpkg'),str(out/'methods.md')],
 'completed_operations':['Read schemas and profiled sample durations/units/missingness','Filtered and audited Washington 2024 records','Matched county FIPS to GEOID and checked site coordinates','Computed ranked county maxima, duration-specific maxima, and record coverage counts','Wrote CSV, GeoPackage, methods note'],
 'assumptions_unresolved':['No quality flags, method/calibration metadata or expected schedules provided.','The daily-mean variable is used as the common temporal target, while source sample durations are retained and disclosed; pooling is descriptive, not a method-equivalence assertion.'],
 'validation_gates':{'counts':{'source_rows':raw_n,'wa_2024_rows':len(d),'observed_counties':len(summary),'duplicate_key_rows':int(d.duplicated(key).sum()),'site_points_inside_county':int(site.inside_own_county.sum()),'site_points_checked':len(site)},'output_readback_pending':True},
 'next_action':'Read outputs back and verify record counts, schema, ranking and polygon geometry before reporting.'}
(out/'skill_task_state.json').write_text(json.dumps(state,indent=2))
print('wrote',[(x.name,x.stat().st_size) for x in [out/'monitored_counties_2024.csv',out/'monitored_counties_2024.gpkg',out/'methods.md']])
print(tab.head(8).to_string(index=False))
