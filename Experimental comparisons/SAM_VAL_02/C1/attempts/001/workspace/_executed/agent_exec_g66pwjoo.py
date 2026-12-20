import os,pandas as pd
ws=os.environ['AGENT_WORKSPACE']; p=os.path.join(ws,'tract_distance_sensitivity.csv')
df=pd.read_csv(p,dtype={'GEOID':str})
print('rows',len(df),'cols',len(df.columns),'unique GEOIDs',df.GEOID.nunique(),'nulls',int(df.isna().sum().sum()))
print('files',[(f,os.path.getsize(os.path.join(ws,f))) for f in ['tract_distance_sensitivity.csv','interpretation.md']])
print('header',df.columns.tolist())
print('distance min',df.filter(regex='_distance_km$').min().min(),'distance max',df.filter(regex='_distance_km$').max().max())
