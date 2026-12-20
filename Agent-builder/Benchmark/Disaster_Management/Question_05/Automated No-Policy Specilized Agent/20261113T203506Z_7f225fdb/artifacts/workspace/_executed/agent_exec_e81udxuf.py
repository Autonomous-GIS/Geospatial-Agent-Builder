import geopandas as gpd, os, pandas as pd
p=os.path.join(os.environ['AGENT_DATA_DIR'],'D02_regional.gpkg'); a=gpd.read_file(p)
print(pd.crosstab(a.FLD_ZONE,a.ZONE_SUBTY,dropna=False).to_string())
print('invalid by zone',a.loc[~a.geometry.is_valid].FLD_ZONE.value_counts().to_dict())
print('tract summary max/pop geography')
