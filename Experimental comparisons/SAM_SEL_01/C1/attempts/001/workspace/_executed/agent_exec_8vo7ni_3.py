import pandas as pd, geopandas as gpd, os, numpy as np
root=os.environ['AGENT_DATA_DIR']
df=pd.read_csv(root+'/acs_wa.csv',dtype={'GEOID':str,'state':str,'county':str,'tract':str})
print(df.shape,df['county'].value_counts().head().to_dict())
king=df[df.GEOID.str.startswith('53033')].copy()
print('King rows',len(king)); print(king[['GEOID','NAME','poverty_universe_est','below_poverty_est']].head().to_string(index=False)); print('missing',king.isna().sum().to_dict())
g=gpd.read_file(root+'/tracts_wa.gpkg'); kg=g[g.GEOID.str.startswith('53033')]
print('geometry King',len(kg),kg.GEOID.nunique(), 'intersect',len(set(king.GEOID)&set(kg.GEOID)), 'only csv',len(set(king.GEOID)-set(kg.GEOID)), 'only geo',len(set(kg.GEOID)-set(king.GEOID)))
print('invalid geom',(~kg.geometry.is_valid).sum(),'empty',kg.geometry.is_empty.sum())