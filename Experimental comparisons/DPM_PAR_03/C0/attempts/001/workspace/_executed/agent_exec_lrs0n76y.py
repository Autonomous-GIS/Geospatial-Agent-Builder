from pathlib import Path
import os,subprocess,sys,pandas as pd
w=Path(os.environ['AGENT_WORKSPACE'])
note='''# Decision note — Pinal County tract-to-ACS join

**Deliverable:** `results.csv` contains one row per matched Pinal County tract, with ACS-supplied population, household-income and poverty estimates, both datasets’ identifiers, join/audit statuses, tract label, land/water area, and internal-point coordinates. Geometry itself is not serialized in CSV; use `canonical_geoid` to link the provided GeoPackage if polygons are needed.

**Method and agreement:** Used the supplied tract GeoPackage as the geography source and retained text identifiers to preserve leading zeroes. Built full 11-character GEOIDs from state + county + tract components and joined on these full keys—not tract number alone. Checked component-built and reported GEOIDs independently, and compared the ACS name’s tract number numerically with the tract code. The ACS and GeoPackage each contain 1,765 unique Arizona GEOIDs; all 1,765 match one-to-one, with no unmatched records or GEOID/component conflicts. For Pinal, all 95 tracts match one-to-one; the four ACS identifier components and GeoPackage components agree. No Pinal records were dropped as conflicts or unmatched. The outer join and status columns in `analysis.py` preserve such exceptions if encountered on rerun.

**Caveats:** Thirteen Pinal display labels omit a decimal suffix for whole-number tract labels (for example, “4” versus tract code `000400`); these are numerically equivalent, not key conflicts. Median household income is blank for one tract (GEOID `04021000903`); it remains missing, not imputed. Supplied filenames/fields do not identify an ACS release year, table, margin of error, or estimate methodology, so the values are presented as supplied estimates and are not independently validated against Census publications. The source GeoPackage includes tract boundaries; the CSV carries area and internal-point fields but not polygon geometry.
'''
(w/'decision_note.md').write_text(note)
print('words',len(note.split()))
r=subprocess.run([sys.executable,str(w/'analysis.py')],capture_output=True,text=True)
print(r.returncode,r.stdout,r.stderr)
if r.returncode: raise RuntimeError('final run failed')
x=pd.read_csv(w/'results.csv',dtype={'canonical_geoid':str,'geo_reported_geoid':str,'acs_reported_geoid':str})
print(x.shape, x.canonical_geoid.nunique(),x.record_match_status.value_counts().to_dict(),x.identifier_conflict.sum(),x.median_household_income_usd_est.isna().sum())
print('files',[(p.name,p.stat().st_size) for p in [w/'results.csv',w/'decision_note.md',w/'analysis.py']])