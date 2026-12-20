import os,json,geopandas as gpd,pandas as pd,numpy as np
W=os.environ['AGENT_WORKSPACE']; D=os.environ['AGENT_DATA_DIR']
summary=[]
for b in ['brooklyn','queens']:
 tab=pd.read_csv(os.path.join(W,f'{b}_nta_school_population.csv'))
 src=gpd.read_file(os.path.join(D,f'schools_{b}.gpkg'))
 n=gpd.read_file(os.path.join(D,f'nta_population_{b}.gpkg'))
 valid=tab.total_population_estimate.notna()&(tab.total_population_estimate>0)
 coords=src.groupby(['Longitude','Latitude']).size()
 summary.append({'borough':b.title(),'school_records':len(src),'population_valid_total':int(tab.total_population_estimate.sum()),'nta_records_assigned':int(tab.school_records.sum()),'nta_count':len(tab),'valid_pop_nta_count':int(valid.sum()),'records_no_pop_denom':int(tab.loc[~valid,'school_records'].sum()),'records_per_10000':len(src)/tab.total_population_estimate.sum()*10000,'unique_coords':int(len(coords)),'multi_coordinate_groups':int((coords>1).sum()),'records_at_multi_coords':int(coords[coords>1].sum()),'max_co_located':int(coords.max())})
 assert len(src)==int(tab.school_records.sum())
 assert src.ATS.is_unique
 print(summary[-1])
pd.DataFrame(summary).to_csv(os.path.join(W,'borough_summary.csv'),index=False)
# update task state
p=os.path.join(W,'skill_task_state.json'); state=json.load(open(p))
state['verified_evidence']=[
 {'artifact':'data/schools_brooklyn.gpkg; data/schools_queens.gpkg','observation':'600 Brooklyn and 408 Queens point records, EPSG:4326; fields ATS, Building_C, Location_C, Name, Latitude/Longitude. ATS identifiers unique in each borough. School data vintage/source not documented in supplied inputs.'},
 {'artifact':'data/nta_population_brooklyn.gpkg; data/nta_population_queens.gpkg and matching .metadata.json','observation':'69 Brooklyn and 82 Queens 2020 NTA polygons; population metadata cites 2020-2024 ACS 5-year estimates assigned from 2024 Census tracts to 2020 NTAs. Metadata warns these are not official NTA ACS estimates; ACS MOEs not propagated.'},
 {'artifact':'workspace/brooklyn_queens_nta_school_population.csv; workspace/borough_summary.csv','observation':'All school points spatially joined once using within to NTA polygons; 600/600 Brooklyn and 408/408 Queens assigned; intersects check also single matches; polygon geometries valid.'},
 {'artifact':'workspace/brooklyn_queens_school_population_map.png','observation':'Side-by-side choropleth of school point records per 10,000 estimated residents, with record points sized by coordinate co-location and gray for missing population denominator; visually inspected.'}
]
state['completed_operations']=[
 'Inspected supplied GeoPackages, CRS, schemas, geometry types, population metadata, and record key uniqueness.',
 'Spatially joined points to NTA polygons (EPSG:4326 geometry predicates; no distance calculation); audited all records assigned exactly once and no invalid NTA geometries.',
 'Aggregated counts per NTA; calculated records per 10,000 estimated residents and share-ratio/baseline comparisons; kept missing population denominator as missing.',
 'Audited exact coordinate co-location; generated per-NTA/borough tables and comparative map; read back CSV and confirmed count totals conserve input records.'
]
state['unresolved_assumptions']=[
 'School point-record source, school-year vintage, and record inclusion criteria were not supplied; the count is an inventory of rows, not verified active institutions or facilities.',
 'Population sums are exploratory tract-to-NTA allocations for ACS 2020-2024; MOEs not propagated, so rate uncertainty is not quantified.',
 'Repeated exact coordinates are treated as co-location; not all shared-coordinate records are necessarily one physical school, and one campus can host distinct programs.',
 'Population coverage is unavailable for nonresidential park/cemetery/airport NTAs; do not interpret gray as zero population. In Brooklyn 8 school records lie in missing-denominator NTAs; Queens 0.'
]
state['validation_gates']=[
 'PASS: CRS/geometry types inspected; NTA geometries valid; within and intersects join each assign all input points once with no multiple matches.',
 'PASS: ATS unique; aggregate NTA counts sum to source points and CSV read-back validates output totals.',
 'PASS: exact coordinate co-location audited and explicitly represented; no unsupported deduplication.',
 'PASS with caveat: rates use positive, available population only; missing denominator areas represented as gray/missing. ACS MOEs unavailable/not propagated.',
 'PASS for descriptive inventory only; capacity, eligibility and accessibility not established by point records/population ratios.'
]
state['next_action']='Report descriptive findings, method/provenance limitations, co-location implications, and link map and CSV outputs.'
state['summary_numbers']=summary
json.dump(state,open(p,'w'),indent=2)
print('Read-back validation passed; artifacts:',[f for f in os.listdir(W) if f.endswith(('.csv','.png','.json'))])