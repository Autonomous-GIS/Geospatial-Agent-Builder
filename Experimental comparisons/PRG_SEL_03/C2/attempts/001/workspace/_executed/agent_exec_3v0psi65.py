import os,pathlib, geopandas as gpd, pandas as pd, shapely, numpy as np
D=pathlib.Path(os.environ['AGENT_DATA_DIR']); W=pathlib.Path(os.environ['AGENT_WORKSPACE'])
cc=gpd.read_file(D/'counties.geojson'); cc=cc[cc.GEOID=='42027']
r=gpd.read_file(D/'roads_pa.gpkg',layer='roads',bbox=tuple(cc.total_bounds),columns=['LINEARID','state_code','county_geoid','FULLNAME','RTTYP','MTFCC'])
aoi=cc.geometry.union_all(); sel=r.geometry.intersects(aoi); matched=r.loc[sel]
clip=shapely.intersection(matched.geometry.array,aoi)
metric=gpd.GeoSeries(clip,crs=r.crs).to_crs('EPSG:26918')
out=pd.read_csv(W/'results.csv',dtype={'LINEARID':'string','state_code':'string','county_geoid':'string'})
print('expected/output rows',len(matched),len(out),'ids unique',out.LINEARID.nunique(),'match ids',set(matched.LINEARID)==set(out.LINEARID))
print('geometry types',pd.Series([g.geom_type for g in clip]).value_counts().to_dict(),'empty',sum(g.is_empty for g in clip),'valid',sum(g.is_valid for g in clip),'zero',sum(g.length==0 for g in metric))
print('county contains intersections all',all(aoi.covers(g) for g in clip))
print('length exact max abs difference',np.max(np.abs(metric.length.to_numpy()-out.within_county_length_m.to_numpy())))
print('length stats km',out.within_county_length_km.describe(percentiles=[.5,.9,.99]).to_dict())
print('sum km',out.within_county_length_km.sum(),'codes sums',out.groupby('county_geoid').size().to_dict())
print('headers',out.columns.tolist(),'sample',out.head(3).to_dict('records'))
