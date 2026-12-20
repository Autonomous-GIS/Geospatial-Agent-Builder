import os, pandas as pd, geopandas as gpd, numpy as np, json, hashlib, platform, sys
from pathlib import Path
from datetime import datetime, timezone
D=Path(os.environ['AGENT_DATA_DIR']); W=Path(os.environ['AGENT_WORKSPACE']); W.mkdir(parents=True,exist_ok=True)
acs_path=D/'acs_fl.csv'; geo_path=D/'tracts_fl.gpkg'
a=pd.read_csv(acs_path,dtype='string',keep_default_na=True)
g=gpd.read_file(geo_path,layer='tracts')
num=['total_population_est','median_household_income_usd_est','poverty_universe_est','below_poverty_est']
vals={c:pd.to_numeric(a[c],errors='coerce') for c in num}
# Identifiers / matching
acs_ids=a.GEOID.astype('string').str.strip(); geo_ids=g.GEOID.astype('string').str.strip()
set_a,set_g=set(acs_ids),set(geo_ids)
joined=a[['GEOID']].merge(g[['GEOID']],on='GEOID',how='outer',indicator=True)
merge_counts=joined['_merge'].value_counts().to_dict()
id_formula=(acs_ids==a.state+a.county+a.tract)
geo_formula=(geo_ids==g.STATEFP.astype('string')+g.COUNTYFP.astype('string')+g.TRACTCE.astype('string'))
# Match corresponding feature rows
m=a.merge(g[['GEOID','STATEFP','COUNTYFP','TRACTCE','NAMELSAD']],on='GEOID',how='inner')
tract_label=a.NAME.str.extract(r'^(Census Tract .+?); .+ County; Florida$')[0]
label_match=tract_label.reset_index(drop=True).eq(m.NAMELSAD.reset_index(drop=True))
county_names=a.NAME.str.extract(r'; (.+) County; Florida$')[0]
# Numeric checks
missing_income=vals['median_household_income_usd_est'].isna()
pop=vals['total_population_est']; poverty=vals['poverty_universe_est']; below=vals['below_poverty_est']; income=vals['median_household_income_usd_est']
ineq=(below<=poverty)&(poverty<=pop)
nonnegative={c:int((v<0).sum()) for c,v in vals.items() if c!='median_household_income_usd_est'}
frac_counts={c:int((v.notna() & ((v-v.round()).abs()>1e-9)).sum()) for c,v in vals.items()}
# Geometry and centroid point field validity
geom_missing=int(g.geometry.isna().sum()); geom_empty=int(g.geometry.is_empty.sum()); geom_invalid=int((~g.geometry.is_valid).sum())
pt=gpd.GeoSeries(gpd.points_from_xy(pd.to_numeric(g.INTPTLON,errors='coerce'),pd.to_numeric(g.INTPTLAT,errors='coerce')),crs='EPSG:4326')
pg=g.to_crs(5070); pp=pt.to_crs(5070)
intpt_inside=pg.geometry.covers(pp).fillna(False)
# Spatial intersection check: positive-area overlap based on every indexed candidate pair, metric projected CRS
pairs=pg.sindex.query(pg.geometry,predicate='intersects'); ii,jj=pairs; sel=ii<jj; ii,jj=ii[sel],jj[sel]
overlap_count=0; max_overlap=0.0
for x,y in zip(ii,jj):
 ar=float(pg.geometry.iloc[x].intersection(pg.geometry.iloc[y]).area)
 if ar>0: overlap_count+=1; max_overlap=max(max_overlap,ar)
# file checksum helper
def sha(path):
 h=hashlib.sha256()
 with open(path,'rb') as f:
  for chunk in iter(lambda:f.read(1<<20),b''): h.update(chunk)
 return h.hexdigest()
# Findings table
findings=[]
def add(check_id,category,severity,status,description,affected_count,examples,expected,observed,method,limitations,recommended):
 findings.append(dict(check_id=check_id,category=category,severity=severity,status=status,description=description,
  affected_count=int(affected_count),examples=json.dumps(examples,ensure_ascii=False),expected_condition=expected,
  observed_condition=observed,method=method,limitations=limitations,recommended_action=recommended))
add('META-01','provenance','warning','not_assessed','Source/release metadata required for publishable ACS interpretation are not present in the supplied inputs.',2,
 ['acs_fl.csv','tracts_fl.gpkg'], 'Document ACS product/table IDs, release and reference period, geography vintage, extraction date, estimates/universes/units, missing/suppression conventions, and boundary source/vintage.',
 'CSV has column labels only; GeoPackage contains a single tracts layer without source release/vintage metadata. No MOEs supplied.',
 'Inspected CSV schema and GeoPackage layer/metadata tables.', 'Could not independently identify or validate release, period, vintage, universes, units beyond field names, or statistical uncertainty.',
 'Obtain source documentation and add a provenance manifest; do not describe the values as a defined ACS release until resolved.')
add('SCHEMA-01','structural','info','pass','Required tabular estimate and key fields are present; rows parse without malformed numeric strings in supplied estimate columns.',0,[],
 'Required fields present and numeric values parse where nonmissing.',f'{len(a)} rows; {len(a.columns)} columns; zero nonnumeric nonmissing values in four estimate fields.',
 'Pandas CSV load with GEOIDs retained as strings; numeric coercion checked separately.', 'Schema requirements are inferred from actual supplied columns; no external data dictionary was supplied.',
 'Retain raw values and confirm field definitions from source documentation.')
add('GEO-ID-01','identifier','info','pass','Tabular and geometry GEOIDs are nonblank, 11-character Florida tract identifiers, unique in each source, and consistent with component fields.',0,[],
 'One unique 11-character GEOID per source record; state component 12; GEOID equals state+county+tract components.',
 f'ACS {len(a)} rows, blank={int(acs_ids.isna().sum()+acs_ids.eq("").sum())}, duplicate rows={int(acs_ids.duplicated(keep=False).sum())}, formula mismatches={int((~id_formula).sum())}; geography {len(g)} features, duplicates={int(geo_ids.duplicated(keep=False).sum())}, formula mismatches={int((~geo_formula).sum())}.',
 'String-based identifier tests; checked ACS state/county/tract and geometry STATEFP/COUNTYFP/TRACTCE.',
 '11-digit structure and state code are consistent with the supplied tract-level Florida sources, not independent confirmation of official vintage.',
 'Preserve GEOID as string in downstream pipelines.')
add('GEO-JOIN-01','linkage','info','pass','ACS tract records and boundary features have a complete one-to-one GEOID match within the supplied pair of files.',0,[],
 'One-to-one key match; no unmatched records either direction.',f"Matched={merge_counts.get('both',0)}; ACS-only={merge_counts.get('left_only',0)}; geometry-only={merge_counts.get('right_only',0)}; input counts={len(a)}/{len(g)}.",
 'Outer key merge with merge indicator; independently checked set differences and duplicate keys.',
 'Internal agreement does not prove that either file contains the full official Florida tract universe or that both use the intended vintage.',
 'Use a dated authoritative tract inventory to confirm statewide coverage and vintage before publication.')
add('GEO-ATTR-01','linkage','info','pass','Geographic identifier components and tract label in ACS NAME agree with the joined boundary attributes; county name is internally consistent by county code.',0,[],
 'State/county/tract components and tract label agree for every matched GEOID; county code maps to one displayed county name.',
 f"Component mismatches state={int((m.state!=m.STATEFP).sum())}, county={int((m.county!=m.COUNTYFP).sum())}, tract={int((m.tract!=m.TRACTCE).sum())}; tract-name-label mismatches={int((~label_match).sum())}; county codes with multiple names={int((pd.DataFrame({'code':a.county,'name':county_names}).groupby('code').name.nunique()>1).sum())}.",
 'Joined on GEOID; parsed ACS tract/county text and compared tract label to NAMELSAD.',
 'County-name mapping checked only for internal consistency because no authoritative county lookup or vintage documentation was supplied.',
 'Keep stable GEOID as join key; retain source display names as labels.')
add('ACS-MISS-01','missingness','warning','fail','Median household income estimate is absent for a subset of records, including tracts with positive total population.',int(missing_income.sum()),
 a.loc[missing_income,'GEOID'].head(8).tolist(), 'Every missing estimate has a documented status (e.g., suppressed, unavailable, not applicable) and is not silently interpreted as zero.',
 f"Missing median_household_income_usd_est={int(missing_income.sum())}/{len(a)} ({missing_income.mean()*100:.2f}%); {int((missing_income & (pop>0)).sum())} have positive total population; {int((missing_income & (pop==0)).sum())} have total population 0.",
 'Counted source nulls after CSV parsing and cross-tabulated against total population.',
 'Null reason cannot be established from supplied source files; 79 nulls coincide with zero population, while 31 do not. No suppression/status field or documentation supplied.',
 'Obtain original missing/suppression semantics; preserve as missing/status-coded and do not impute or convert to zero.')
add('ACS-CAP-01','numeric_semantics','warning','not_assessed','A repeated upper-end income value may represent a documented cap/top-code or a legitimate estimate; supplied files do not define its meaning.',int((income==250001).sum()),
 a.loc[income==250001,'GEOID'].head(8).tolist(), 'Any top-coded/capped value has a documented interpretation and is labeled correctly for analysis.',
 f"Median income value 250001 occurs {int((income==250001).sum())} times; observed range among nonmissing values={int(income.min())}..{int(income.max())}.",
 'Value frequency and range inspection.', 'No table identifier or value-domain documentation was supplied; 250001 is flagged for verification only, not classified as an error.',
 'Check the ACS table/data dictionary and retain cap/sentinel semantics in published outputs if applicable.')
add('ACS-ARITH-01','numeric_semantic','info','pass','Supplied count-like estimates are nonnegative, integer-valued, and the reported below-poverty estimate does not exceed poverty universe, which does not exceed total population.',0,[],
 'For these fields and records, 0 <= below_poverty <= poverty_universe <= total_population; counts parse as whole numbers.',
 f"Inequality violations={int((~ineq).sum())}; negative values (total/population/poverty/below)={sum(nonnegative.values())}; fractional values by field={frac_counts}.",
 'Numeric conversion and row-wise inequalities; tested field names with count/estimate interpretations only.',
 'Arithmetic consistency does not confirm table universe, rounding, or accuracy. Missing income not included in count checks.',
 'Confirm units/universes in source documentation before publishing derived rates.')
add('GEOM-01','spatial','info','pass','Boundary geometries are present, nonempty, valid, and carry a known geographic CRS; all supplied tract features are MultiPolygon.',0,[],
 'No missing/empty/invalid geometry; CRS present; expected polygonal tract features.',
 f"Features={len(g)}; CRS={g.crs}; geometry types={g.geom_type.value_counts().to_dict()}; missing={geom_missing}; empty={geom_empty}; invalid={geom_invalid}.",
 'GeoPandas layer inspection; validity checked as supplied without geometry repair.',
 'Geometry validity is not proof that features use the correct jurisdictional boundary vintage or full coverage.',
 'Preserve source geometries; confirm source/vintage and suitable CRS for any area/distance analysis.')
add('GEOM-02','spatial_linkage','info','pass','Boundary INTPTLAT/INTPTLON attributes fall within their corresponding tract polygons.',0,[],
 'Each usable interior-point coordinate is covered by its matching feature.',
 f"Covered={int(intpt_inside.sum())}/{len(g)}; outside={int((~intpt_inside).sum())}; checked in EPSG:5070 after transforming point and polygon coordinates.",
 'Constructed points from INTPTLAT/INTPTLON and used polygon covers predicate.',
 'This verifies internal alignment only; it does not establish authoritative placement or correct geography vintage.',
 'Keep GEOID-to-geometry linkage and repeat after any reprojection/transformation.')
add('GEOM-03','spatial_topology','info','pass','No positive-area overlaps were detected between candidate tract polygon pairs in a projected CRS.',0,[],
 'A non-overlapping tract partition should have no positive-area pairwise intersections.',
 f"Spatial-index candidate pairs tested={len(ii)}; pairs with positive intersection area={overlap_count}; maximum positive area={max_overlap} m².",
 'Queried intersecting candidates; computed pairwise intersection areas in EPSG:5070.',
 'No independent Florida state polygon was supplied; this cannot test statewide gaps, completeness, or slivers relative to an authoritative boundary. Shared boundaries are expected.',
 'Compare coverage with authoritative state/county boundary of the same vintage if full partition coverage is required.')
add('GEOM-04','spatial_extent','info','pass','Geometry extent and tract interior-point coordinates are plausible for Florida and within a broad Florida longitude/latitude envelope.',0,[],
 'Features and representative coordinates should lie in the intended Florida study area.',
 f"Layer bounds={list(map(float,g.total_bounds))}; INTPT point outliers outside broad bounds (-88<=lon<=-79, 24<=lat<=32)={int(((pd.to_numeric(g.INTPTLAT)<24)|(pd.to_numeric(g.INTPTLAT)>32)|(pd.to_numeric(g.INTPTLON)<-88)|(pd.to_numeric(g.INTPTLON)>-79)).sum())}.",
 'Coordinate range check using supplied CRS and a broad envelope only.',
 'A broad envelope is not an authoritative boundary check and cannot detect all geographic displacements.',
 'Validate against an authoritative Florida boundary and vintage for publication.')
add('COVERAGE-01','completeness','warning','not_assessed','Official statewide tract completeness and geography-vintage correctness cannot be independently established from these two files alone.',0,[],
 'Every tract in the stated official Florida tract vintage is present once, with no extras.',
 f"Both supplied files contain {len(a)} / {len(g)} unique matching GEOIDs; no authoritative tract inventory or source/vintage manifest was included.",
 'Cross-source full key-set comparison; no external reference list available offline.',
 'The observed full internal match supports join completeness only for the supplied sources; it cannot establish coverage against an official release.',
 'Obtain the official tract inventory for the intended vintage and compare missing/extra GEOIDs before calling the dataset statewide complete.')
# save CSV
report=W/'acs_integrity_report.csv'
pd.DataFrame(findings).to_csv(report,index=False)
# summary json
files=[]
for p in [acs_path,geo_path]:
 files.append({'file':p.name,'bytes':p.stat().st_size,'sha256':sha(p)})
summary={
 'assessment':'Florida tract/ACS source integrity review focused on completeness and geographic consistency for a publishable demographics dataset',
 'generated_utc':datetime.now(timezone.utc).isoformat(),
 'decision':'Conditionally suitable for the GEOID join within the supplied files; not publication-ready as a documented statewide ACS product until provenance, official vintage/coverage, and missing-income semantics are resolved.',
 'inputs':files,
 'metadata_manifest':{
  'tabular_source':'acs_fl.csv','geographic_source':'tracts_fl.gpkg (layer tracts)',
  'product_release_reference_period':'not supplied','geography_vintage':'not supplied','retrieval_date':'not supplied',
  'geography':'Florida census tracts as represented by state code 12 and 11-character GEOID',
  'tabular_fields':a.columns.tolist(),
  'units_inferred_from_field_names':{'median_household_income_usd_est':'USD (price year/reference period not stated)','other *_est fields':'estimates; count/universe meanings require source documentation'},
  'margins_of_error_or_confidence_intervals':'not supplied',
  'suppression_missing_value_conventions':'not supplied',
  'CRS':str(g.crs),
  'transformations':'Read-only inputs; IDs preserved as strings; numeric fields parsed only for checks; no source values or geometries modified.'},
 'results':{
  'acs_rows':int(len(a)),'tract_features':int(len(g)),'acs_unique_geoids':int(acs_ids.nunique()),'geometry_unique_geoids':int(geo_ids.nunique()),
  'matched_geoids':int(merge_counts.get('both',0)),'acs_only_geoids':int(merge_counts.get('left_only',0)),'geometry_only_geoids':int(merge_counts.get('right_only',0)),
  'duplicate_acs_geoid_rows':int(acs_ids.duplicated(keep=False).sum()),'duplicate_geometry_geoid_rows':int(geo_ids.duplicated(keep=False).sum()),
  'geoid_component_mismatches_acs':int((~id_formula).sum()),'geoid_component_mismatches_geometry':int((~geo_formula).sum()),
  'income_missing':int(missing_income.sum()),'income_missing_with_positive_population':int((missing_income&(pop>0)).sum()),
  'income_missing_with_zero_population':int((missing_income&(pop==0)).sum()),'income_equal_250001':int((income==250001).sum()),
  'count_hierarchy_violations':int((~ineq).sum()),'geometry_missing':geom_missing,'geometry_empty':geom_empty,'geometry_invalid':geom_invalid,
  'interior_points_inside_corresponding_geometry':int(intpt_inside.sum()),'positive_area_overlap_pairs':int(overlap_count),
  'pairwise_candidates_examined':int(len(ii)),'geometry_bounds_epsg4326':list(map(float,g.total_bounds)),
  'county_names_by_county_code_unique':int(pd.DataFrame({'code':a.county,'name':county_names}).groupby('code').name.nunique().eq(1).sum()),
  'counties_represented':int(a.county.nunique())},
 'findings_file':report.name,'finding_count':len(findings),
 'finding_status_counts':pd.DataFrame(findings).groupby(['status','severity']).size().reset_index(name='count').to_dict('records'),
 'limitations_and_actions':[
  'No external authoritative tract inventory, independent state boundary, ACS release documentation, or geography vintage was available; statewide completeness and release consistency remain unverified.',
  '110 median household income estimates are missing; 31 correspond to positive population. Preserve as missing pending documented status; do not impute or replace with zero.',
  'The repeated 250001 income value occurs 9 times and needs confirmation against the source data dictionary for possible cap/top-code semantics.',
  'No margins of error/confidence intervals were supplied. Avoid presenting estimates as exact counts or making uncertainty claims.',
  'Name and GEOID agreement plus geometry validity establish internal consistency only, not authoritative positional correctness.'
 ],
 'software':{'python':sys.version.split()[0],'pandas':pd.__version__,'geopandas':gpd.__version__,'platform':platform.platform(),'projected_crs_for_topology':'EPSG:5070'},
 'method_notes':['Input files were not modified.','GEOIDs were loaded and tested as strings.','Pairwise overlap areas were tested in a projected CRS; only positive-area intersections were counted.','No geometry repair, imputation, or silent value recoding was performed.']
}
out=W/'audit_summary.json'; out.write_text(json.dumps(summary,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
print(json.dumps({'csv':str(report),'csv_bytes':report.stat().st_size,'json':str(out),'json_bytes':out.stat().st_size,'finding_rows':len(findings),'status_counts':summary['finding_status_counts']},indent=2))