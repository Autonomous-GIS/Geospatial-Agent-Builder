import os, pathlib, pandas as pd, geopandas as gpd, json
ws=pathlib.Path(os.environ['AGENT_WORKSPACE']); data=pathlib.Path(os.environ['AGENT_DATA_DIR'])
c=pd.read_csv(ws/'map_data.csv',dtype={'GEOID':str})
print(c.columns.tolist(),len(c),c.estimate_status.value_counts().to_dict())
print('missing',c.loc[c.poverty_rate_pct.isna(),['GEOID','NAME_acs','poverty_universe_est','below_poverty_est']].to_dict('records'))
print('class counts',c.groupby('quantile_class',dropna=False).size().to_dict(),c.groupby('natural_breaks_class',dropna=False).size().to_dict())
print('top natural:')
print(c[c.natural_breaks_class==5][['GEOID','NAME_acs','poverty_rate_pct','quantile_class']].sort_values('poverty_rate_pct',ascending=False).to_string(index=False))
print('artifact sizes',[(f.name,f.stat().st_size) for f in ws.iterdir() if f.name in ['map_a.png','map_b.png','map_data.csv','analysis.py']])