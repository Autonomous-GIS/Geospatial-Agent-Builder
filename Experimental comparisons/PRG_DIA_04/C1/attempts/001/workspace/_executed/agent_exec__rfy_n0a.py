import os,pandas as pd, pathlib
W=pathlib.Path(os.environ['AGENT_WORKSPACE']); d=pd.read_csv(W/'results.csv',dtype={'GEOID':'string','hospital_id':'string'})
assert len(d.drop_duplicates('GEOID'))==41
assert d.hospital_id.notna().sum()==37
assert d.hospital_id.dropna().nunique()==3
assert d.relationship_population_est.sum()==156223
covered=d.loc[d.open_hospital_count_within_10km.gt(0)].drop_duplicates('GEOID').tract_population_est.sum()
assert covered==115416
print('validated:',[(p.name,p.stat().st_size) for p in [W/'results.csv',W/'decision_note.md',W/'analysis.py']])
print('note words',len((W/'decision_note.md').read_text().split()),'tract/pop/link checks passed')
print('CSV headers',d.columns.tolist())