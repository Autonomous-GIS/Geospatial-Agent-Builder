import os,pandas as pd, pathlib
w=pathlib.Path(os.environ['AGENT_WORKSPACE']); df=pd.read_csv(w/'tract_reconciliation.csv'); note=(w/'decision_note.md').read_text()
print('csv rows cols',df.shape,'unique geoid',df.GEOID.nunique())
print('sums raw/reconciled km2/county km2',df.developed_area_raw_km2.sum(),df.developed_area_reconciled_km2.sum(),df.county_direct_developed_km2.iloc[0])
print('reconciled pct range',df.developed_pct_of_valid_land_reconciled.min(),df.developed_pct_of_valid_land_reconciled.max())
print('note word count',len(note.split()),'files',[(p.name,p.stat().st_size) for p in [w/'analysis.py',w/'decision_note.md',w/'tract_reconciliation.csv']])
print(note)