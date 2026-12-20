import os,pandas as pd
w=os.environ['AGENT_WORKSPACE']; r=pd.read_csv(os.path.join(w,'results.csv'),dtype='string');print(r.shape); print(r.columns.tolist());print(r.match_status.value_counts().to_dict());print(r[['geo_GEOID','acs_GEOID','geo_component_GEOID','acs_component_geoid']].head(2).to_string(index=False));print('income null',r.median_household_income_usd_est.isna().sum()); print('dups',r.geo_GEOID.duplicated().sum())
note='''# Decision note

Built a Pinal County (Arizona; state `04`, county `021`) tract-to-ACS table from the supplied `tracts_az.gpkg` and `acs_az.csv`. `results.csv` contains 95 tract rows, joined one-to-one using the compound string key (state, county, tract). Raw identifiers from both sources are retained alongside each source’s component-derived GEOID and explicit agreement/match status. No name-based or numeric coercion was used. Apparent Pinal ACS records are selected using any of the supplied county, GEOID-prefix, or NAME indicators; conflicts and orphans would be retained as audit rows rather than silently reassigned or discarded.

Validation found 1,765 rows in each statewide input; no duplicate GEOIDs; no component-versus-GEOID disagreements in either input; and exact statewide GEOID set equality (no unmatched tract IDs in either direction). Within Pinal, all 95 geography records and all 95 ACS candidates have mutually consistent state/county/tract and GEOID identifiers, and all 95 matched one-to-one. There are no conflicting or unmatched Pinal records. One Pinal median-household-income estimate is blank in the source and remains missing; it was not imputed.

The ACS input’s vintage, margins of error, and detailed provenance are not identified in the supplied file, so this output validates identifier alignment, not ACS vintage/estimate suitability. The tract geometry was used for the geography reference but is not included in the tabular result. Rerun `analysis.py` with `AGENT_DATA_DIR` and `AGENT_WORKSPACE` set to regenerate the CSV and print the audit counts.
'''
open(os.path.join(w,'decision_note.md'),'w').write(note)
print('words',len(note.split()))