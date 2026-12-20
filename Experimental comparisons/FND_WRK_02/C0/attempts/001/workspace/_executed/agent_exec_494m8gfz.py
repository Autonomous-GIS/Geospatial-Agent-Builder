import os,pandas as pd, geopandas as gpd
W=os.environ['AGENT_WORKSPACE']
c=pd.read_csv(os.path.join(W,'tract_joint_screen.csv'),dtype={'GEOID':str})
g=gpd.read_file(os.path.join(W,'tract_joint_screen.gpkg'))
print('csv',len(c),'gpkg',len(g),'crs',g.crs,'unique ids',c.GEOID.nunique(),g.GEOID.nunique())
print('joint counts',c.joint_screen.sum(),g.joint_screen.sum(),'flags consistency',((c.poverty_above_median & c.developed_above_median)==c.joint_screen).all())
print('gpkg selected IDs',g.loc[g.joint_screen,'GEOID'].tolist())
print('missing rates',c.poverty_rate.isna().sum(),'thresholds',c.county_median_poverty_rate.iloc[0],c.county_median_developed_share.iloc[0])