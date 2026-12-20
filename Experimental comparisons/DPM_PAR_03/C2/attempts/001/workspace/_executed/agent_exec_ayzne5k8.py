import os,pathlib,pandas as pd,json
w=pathlib.Path(os.environ['AGENT_WORKSPACE']); d=pd.read_csv(w/'results.csv',dtype='string')
print('cols',d.columns.tolist())
print(d[['GEOID','GEOID_geo','acs_GEOID','acs_state','acs_county','acs_tract','acs_NAME','join_status','acs_median_household_income_usd_est']].head(3).to_string(index=False))
print('wkt present',d.geometry_wkt.notna().sum(),'sample prefix',d.geometry_wkt.iloc[0][:80])
print('zero denominator',d.loc[d.acs_poverty_universe_est=='0.0',['GEOID','acs_NAME','acs_poverty_universe_est','acs_below_poverty_est']].to_dict('records'))
print('file bytes',[(x.name,x.stat().st_size) for x in [w/'results.csv',w/'analysis.py']])