import pandas as pd, os
D=os.environ['AGENT_DATA_DIR']; d=pd.read_csv(D+'/hospitals.csv'); o=d[(d.state=='TX')&(d.county_fips==48201)&d.status.eq('OPEN')]
for decimals in [6,5,4,3]:
 g=o.groupby([o.latitude.round(decimals),o.longitude.round(decimals)]).size()
 print(decimals,'groups shared',sum(g>1),'members',g[g>1].sum())
