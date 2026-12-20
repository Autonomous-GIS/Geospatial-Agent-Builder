import os,pathlib,geopandas as gpd,pandas as pd,numpy as np,shapely,json
from scipy.spatial import cKDTree
src=pathlib.Path(os.environ['AGENT_DATA_DIR']); ws=pathlib.Path(os.environ['AGENT_WORKSPACE'])
assert (ws/'tract_distance_sensitivity.csv').is_file() and (ws/'interpretation.md').is_file()
t=gpd.read_file(src/'tracts_az.gpkg',layer='tracts'); t=t[(t.STATEFP=='04')&(t.COUNTYFP=='013')].copy().reset_index(drop=True)
h=pd.read_csv(src/'hospitals.csv'); h=h[(h.status=='OPEN')&h.latitude.notna()&h.longitude.notna()].copy().reset_index(drop=True)
assert len(t)==1009 and t.GEOID.is_unique and t.geometry.is_valid.all()
assert len(h)==1604
p=t.to_crs(26912)
points={
 'centroid':p.geometry.centroid,
 'interior':p.geometry.representative_point(),
 'census_internal':gpd.GeoSeries(gpd.points_from_xy(pd.to_numeric(t.INTPTLON),pd.to_numeric(t.INTPTLAT)),crs=4326).to_crs(26912),
 'mic_pole':gpd.GeoSeries([shapely.Point(shapely.maximum_inscribed_circle(x,tolerance=10).coords[0]) for x in p.geometry],crs=p.crs)
}
hp=gpd.GeoDataFrame(h,geometry=gpd.points_from_xy(h.longitude,h.latitude),crs=4326).to_crs(26912)
tree=cKDTree(np.c_[hp.geometry.x,hp.geometry.y])
out=pd.read_csv(ws/'tract_distance_sensitivity.csv',dtype={'GEOID':str})
assert len(out)==1009 and out.GEOID.is_unique and out.GEOID.tolist()==t.GEOID.tolist() and not out.isna().any().any()
results=[]
for m,ps in points.items():
 d,ix=tree.query(np.c_[ps.x,ps.y])
 expid=h.hospital_id.iloc[ix].astype(str).to_numpy()
 expdist=d/1000
 idok=(expid==out[f'{m}_hospital_id'].astype(str).to_numpy()).all()
 maxerr=np.max(np.abs(expdist-out[f'{m}_distance_km'].to_numpy()))
 covered=np.array([a.covers(b) for a,b in zip(p.geometry,ps)])
 results.append((m,idok,round(float(maxerr),9),int(covered.sum())))
print('audit',results)
assert all(x[1] and x[2]<0.000002 for x in results)
print('outputs bytes', (ws/'tract_distance_sensitivity.csv').stat().st_size,(ws/'interpretation.md').stat().st_size)
