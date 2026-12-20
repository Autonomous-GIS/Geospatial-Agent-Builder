import geopandas as gpd,os,pandas as pd
r=gpd.read_file(os.environ['AGENT_DATA_DIR']+'/roads_az.gpkg',layer='roads',columns=['LINEARID','county_geoid'])
grp=r.groupby('LINEARID').agg(n=('county_geoid','size'),geo=('geometry','nunique'),counties=('county_geoid','nunique'))
print('features',len(r),'unique linearid',r.LINEARID.nunique(),'repeated ids',int((grp.n>1).sum()),'repeat geo diff',int((grp.geo>1).sum()),'all same geom repeated',int(((grp.n>1)&(grp.geo==1)).sum()),'mean multiplicity',grp.n[grp.n>1].mean())
print(grp[grp.geo>1].head())