import geopandas as gpd,pandas as pd,os
from pathlib import Path
out=Path(os.environ['AGENT_WORKSPACE'])
text='''# Methods: King County tract demographics

## Inputs
- `tracts_wa.gpkg`, layer `tracts`: Washington census-tract geography, including tract GEOID and source geography attributes.
- `acs_wa.csv`: tract-level ACS socioeconomic estimates. The supplied file does not identify an ACS release/vintage, so no vintage is inferred.

## Processing
1. Read both inputs without modifying the read-only source files. Treat identifiers as text to preserve Census GEOID formatting.
2. Select geography records with `STATEFP = 53` and `COUNTYFP = 033` (Washington, King County). Independently select ACS rows whose state/county identifiers equal 53/033 (county left-padded to three digits).
3. Join selected records on exact 11-character `GEOID`, as a left join from tract geography. The join was checked for one-to-one key cardinality. Geographic attributes and source GEOID are retained; the ACS `NAME` field is retained as `acs_name` to distinguish it from the geography name.
4. Preserve the four supplied estimate columns: `total_population_est`, `median_household_income_usd_est`, `poverty_universe_est`, and `below_poverty_est`. Missing source estimates remain null; they are not imputed.
5. Add `poverty_rate_pct = 100 * below_poverty_est / poverty_universe_est`. It is null if the poverty universe is missing or zero. This is a derived percentage, not a supplied ACS estimate.
6. Write a single-layer GeoPackage in the source CRS (EPSG:4326) and a CSV audit report. The report records target counts, duplicate and unmatched keys, estimate nulls, geometry validity, and join details.

## Output interpretation
`king_tract_demographics.gpkg` has one record per King County tract geography and a `poverty_rate_pct` in percentage units (0–100 scale under ordinary valid inputs). `join_report.csv` documents join coverage and data quality. ACS estimate vintage and margins of error are not supplied in the source CSV; no MOEs or confidence intervals are included.
'''
(out/'methods.md').write_text(text)
# Reopen and validate output files
p=out/'king_tract_demographics.gpkg'; check=gpd.read_file(p,layer='king_tract_demographics'); report=pd.read_csv(out/'join_report.csv')
print('output',len(check),check.crs,check.GEOID.nunique(),check.geometry.is_valid.all(),check.columns.tolist())
print(report.to_string(index=False));print('files',[(x.name,x.stat().st_size) for x in [p,out/'join_report.csv',out/'methods.md']])