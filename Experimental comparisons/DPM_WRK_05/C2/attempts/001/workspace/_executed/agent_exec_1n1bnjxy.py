import geopandas as gpd,pandas as pd,pathlib,os
r=gpd.read_file(pathlib.Path(os.environ['AGENT_DATA_DIR'])/'roads_wa.gpkg')
r['wkb']=r.geometry.to_wkb(hex=True)
d=r[r.wkb.duplicated(False)].sort_values('wkb')
print('records in duplicated geometry sets',len(d),'sets',d.wkb.nunique())
print(d.groupby('wkb').size().value_counts().head().to_dict())
print(d.head(15).drop(columns='geometry').to_string(index=False))
print('same geometry differing LINEARID',d.groupby('wkb').LINEARID.nunique().gt(1).sum(),'different fullname',d.groupby('wkb').FULLNAME.nunique().gt(1).sum())