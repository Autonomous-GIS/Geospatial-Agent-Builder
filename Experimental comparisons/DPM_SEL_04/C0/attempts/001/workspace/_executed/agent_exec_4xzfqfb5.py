import os,pandas as pd
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE']); d=pd.read_csv(w/'results.csv')
print(d.shape, d.GEOID.nunique(), d.income_comparison_eligible.value_counts(dropna=False).to_dict())
print('eligible population', int(d.loc[d.income_comparison_eligible,'total_population_est'].sum()))
print('blank income count',d.median_household_income_usd_est.isna().sum())
print('eligible with blank income',int((d.income_comparison_eligible & d.median_household_income_usd_est.isna()).sum()))
print('note words',len((w/'decision_note.md').read_text().split()))
print(d.loc[~d.income_comparison_eligible,['GEOID','total_population_est','median_household_income_usd_est','ineligibility_reason']].to_string(index=False))
