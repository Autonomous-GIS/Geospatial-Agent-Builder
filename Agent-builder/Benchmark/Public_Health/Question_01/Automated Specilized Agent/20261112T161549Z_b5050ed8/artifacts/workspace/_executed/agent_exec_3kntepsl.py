import pandas as pd, os, json
from pathlib import Path
W=Path(os.environ['AGENT_WORKSPACE']); D=Path(os.environ['AGENT_DATA_DIR'])
src=pd.read_csv(D/'places_nyc_tracts.csv')
t20=pd.read_csv(W/'nyc_asthma_top20.csv')
summary=pd.read_csv(W/'nyc_asthma_borough_summary.csv')
top15=pd.read_csv(W/'nyc_asthma_highest_tied_14_6plus.csv')
print('source row count/unique/missing:',len(src),src.tractfips.nunique(),src.casthma_crudeprev.isna().sum(),src.casthma_crude95ci.isna().sum())
print('top20 exact table columns:',t20.columns.tolist())
print(t20[['rank','borough','tractfips','current_asthma_crude_prevalence_pct','ci95_low_pct','ci95_high_pct']].to_string(index=False))
print('borough summary:',summary.to_dict('records'))
print('source year-ish fields:',[c for c in src.columns if any(x in c.lower() for x in ['year','date','release','time','period'])])
# prove exact source matches to ranked output, including CIs
checks=[]
for _,r in t20.iterrows():
 s=src.loc[src.tractfips==r.tractfips].iloc[0]
 checks.append(float(s.casthma_crudeprev)==r.current_asthma_crude_prevalence_pct and s.casthma_crude95ci==f'({r.ci95_low_pct:.1f}, {r.ci95_high_pct:.1f})')
print('top20 source value+CI matches:',all(checks),'n',len(checks))
print('top20 borough counts:',t20.borough.value_counts().to_dict(),'top20 lowest:',t20.current_asthma_crude_prevalence_pct.min())
