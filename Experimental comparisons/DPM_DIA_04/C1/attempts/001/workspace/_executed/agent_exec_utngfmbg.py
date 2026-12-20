import geopandas as gpd, os, pandas as pd, numpy as np
base=os.environ['AGENT_DATA_DIR']; county=gpd.read_file(base+'/counties.geojson',where="GEOID='42027'").to_crs(4326); cg=county.geometry.iloc[0]
roads=gpd.read_file(base+'/roads_pa.gpkg',mask=cg)
sel=roads[roads.geometry.intersects(cg)].copy()
print('selected',len(sel),'unique IDs',sel.LINEARID.nunique(),'null',sel.LINEARID.isna().sum(),'blank',sel.LINEARID.fillna('').str.strip().eq('').sum())
counts=sel.groupby('LINEARID',dropna=False).size()
print('groups',len(counts),'repeated',int((counts>1).sum()),'excess',int((counts-1).clip(lower=0).sum()),'max',counts.max())
rep=sel[sel.LINEARID.isin(counts[counts>1].index)].copy(); attr=['FULLNAME','RTTYP','MTFCC','state_code','county_geoid']
num=rep.groupby('LINEARID')[attr].nunique(dropna=False)
print('repeated rows',len(rep),'attr-conflict IDs',int(num.gt(1).any(axis=1).sum()), 'by field',num.gt(1).sum().to_dict())
print('distinct geom distribution',rep.groupby('LINEARID').geometry.apply(lambda x:x.to_wkb().nunique()).value_counts().sort_index().to_dict())
print('multiplicity distribution',counts.value_counts().sort_index().to_dict())