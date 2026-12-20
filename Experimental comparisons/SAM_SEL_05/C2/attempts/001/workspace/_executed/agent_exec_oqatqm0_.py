import os,pathlib,json,pandas as pd
W=pathlib.Path(os.environ['AGENT_WORKSPACE'])
note='''# Decision note: King County PM2.5 and developed land (2024)

**Decision:** These inputs do not show a consistent tendency for higher recorded PM2.5 at sites with more developed surroundings. The comparison is exploratory, not county-wide or causal.

I compared the four King County monitors at the **site level**. The primary context measure is the share of valid 30 m land-cover cell centers classified developed (codes 21–24) within a 1 km circle around each monitor, measured in the raster’s equal-area EPSG:5070 projection. The circle is not clipped at the county boundary. Class 0 is treated as NoData. This is a defensible local-context scale, but not a direct measure of emissions or personal exposure. The raster has no descriptive/year metadata in the supplied file, so its temporal match to 2024 is unverified.

For a consistent daily support, I used only 24-HR BLK AVG records, averaging daily values within each site (µg/m³); 1-hour records and the separately labelled 24 HOUR samples were excluded. Site means ranged from **4.15 to 6.88 µg/m³**. At 1 km, developed shares ranged from **83.3% to 100%** and the four-site Pearson correlation was **−0.21** (descriptive n=4): the highest-PM site (6.88) was 99.7% developed, while the lowest-PM site (4.15) was 99.1% developed. Thus, near-saturated urban cover does not distinguish concentration well. Scale sensitivity is substantial: r was −0.29 at 500 m, −0.42 at 2 km, but +0.31 at 5 km. On the 295 dates observed at all four sites, the 1 km r remained weakly negative (−0.23).

**Limits:** The four monitors are clustered in urban western King County (nearest separation about 2.4 km; farthest about 11.3 km), not a representative county sample; there is no monitored rural/eastern comparison. Placement may reflect monitoring objectives and local sources. Counts differ (335–356 of 366 days/site); common-date results are a useful check, not a fix for selection or temporal/spatial dependence. Daily records do not increase the geographic sample beyond four sites, and overlapping larger-radius contexts are not independent. Land cover is a spatial covariate, not source attribution. Results cannot establish causation or characterize unmonitored areas.

`results.csv` provides site-by-radius values and support; `analysis.py` reproduces the calculation from the supplied inputs.
'''
(W/'decision_note.md').write_text(note)
state={
 'objective':'Assess whether recorded 2024 PM2.5 varies with developed land around King County, WA monitoring sites; provide results.csv, decision_note.md (<=400 words), analysis.py.',
 'definitions':{'population':'King County monitoring site-days in 2024 with sample_duration 24-HR BLK AVG; inference at four monitoring sites, not daily rows','outcome':'mean recorded pm25_daily_mean per site, µg/m³ (LC)','exposure':'fraction of valid 30 m raster cell centers in site-centered circles coded developed (21,22,23,24), radii 500,1000,2000,5000 m; raster zero treated as NoData'},
 'method':'Chunk-filter PM file to FIPS 53/033 and 2024, retain a consistent daily block-average duration, average site-day values by site; calculate circular raster summaries in EPSG:5070 and descriptive site-level Pearson/Spearman correlations by radius; shared-date sensitivity.',
 'inputs':[{'path':'input/pm25_daily.csv','provenance':'user-supplied','filter':'2024, WA FIPS 53, King County 033, 24-HR BLK AVG; 1,392 rows from 4 sites, unique site-day','units':'Micrograms/cubic meter (LC)'},{'path':'input/landcover_wa.tif','provenance':'user-supplied','verified':'EPSG:5070, 30 m, uint8, 0 NoData; raster descriptive/year metadata unavailable'},{'path':'input/counties.geojson','provenance':'user-supplied','verified':'King County feature GEOID 53033; all selected site points covered'}],
 'artifacts':['results.csv','decision_note.md','analysis.py'],
 'completed':['Checked data schema, selected-record duration, site/day coverage and duplicate site-days.','Verified selected coordinates within King County.','Calculated site-level means, coverage, developed shares at four radii, correlations, and common-date sensitivity.','Reran analysis.py and verified it generated 16 site-radius result rows.'],
 'assumptions':['Raster codes 21-24 interpreted as standard NLCD-style developed classes; supplied raster has no metadata to verify source/year.','Circular neighborhoods use pixel-center inclusion, exclude code 0, and are not county-clipped.','Four monitor locations are the comparison units; no causal interpretation.'],
 'validation':{'selected_rows':1392,'sites':4,'unique_site_day':True,'site_day_counts':{'30':353,'57':356,'69':348,'80':335},'shared_dates':295,'outputs_present':True,'decision_note_words':len(note.split()),'correlations_pearson_by_radius':{'500m':-0.287697,'1000m':-0.205199,'2000m':-0.424848,'5000m':0.309368}},
 'unresolved':['Temporal provenance of land-cover raster unavailable.','Monitor placement is sparse and clustered; unmonitored areas have unknown PM2.5.'],
 'next_action':'Deliver workspace artifacts; interpretation remains exploratory/conditional.'}
(W/'skill_task_state.json').write_text(json.dumps(state,indent=2))
print('words',len(note.split()))
print('files',[(p.name,p.stat().st_size) for p in [W/'results.csv',W/'decision_note.md',W/'analysis.py',W/'skill_task_state.json']])
print('csv cols',pd.read_csv(W/'results.csv').columns.tolist())
print('missing',pd.read_csv(W/'results.csv').isna().sum().to_dict())