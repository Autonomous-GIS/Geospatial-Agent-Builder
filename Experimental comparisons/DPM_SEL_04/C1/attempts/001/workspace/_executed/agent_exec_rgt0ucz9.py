from pathlib import Path
import os, pandas as pd
w=Path(os.environ['AGENT_WORKSPACE']); d=pd.read_csv(w/'results.csv',dtype={'GEOID':str,'STATEFP':str,'COUNTYFP':str,'TRACTCE':str})
print(d.shape, d.columns.tolist());print(d[['GEOID','median_household_income_usd_est','total_population_est','comparison_status','eligible_population_est']].tail(3).to_string(index=False)); print('missing income',d.median_household_income_usd_est.isna().sum(),'eligible pop sum',d.eligible_population_est.sum(),'all GEOIDs 11',d.GEOID.str.len().eq(11).all());print('bad statuses eligibility',((d.comparison_eligible)&(d.comparison_status!='eligible')).sum())
