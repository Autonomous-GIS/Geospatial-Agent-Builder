import os, geopandas as gpd, pandas as pd, numpy as np
from pathlib import Path
root=Path(os.environ['AGENT_DATA_DIR']); ws=Path(os.environ['AGENT_WORKSPACE'])
t=gpd.read_file(root/'tracts_wa.gpkg',layer='tracts'); king=t[t.GEOID.str.startswith('53033')].copy()
# geometry points based on given coords and test containment
pts=gpd.GeoSeries(gpd.points_from_xy(king.INTPTLON.astype(float),king.INTPTLAT.astype(float)),crs='EPSG:4326')
inside=np.array([geom.covers(pt) for geom,pt in zip(king.geometry,pts)])
res=pd.read_csv(ws/'results.csv')
print('internal points covered',inside.sum(),'/',len(inside),'not covered IDs',king.loc[~inside,'GEOID'].tolist()[:10])
print('distance stats m',res.distance_m.describe(percentiles=[.25,.5,.75,.9,.95]).round(3).to_dict())
print('nearest road null',res.nearest_road_id.isna().sum(),'duplicates output ids',res.GEOID.duplicated().sum(),'cols',res.columns.tolist())
print('head\n',res.head(3).to_string(index=False))
