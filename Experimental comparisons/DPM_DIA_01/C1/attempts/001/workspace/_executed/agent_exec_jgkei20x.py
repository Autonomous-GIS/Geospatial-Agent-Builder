import geopandas as gpd, os, numpy as np, pandas as pd
p=os.path.join(os.environ['AGENT_DATA_DIR'],'roads_wa.gpkg'); r=gpd.read_file(p); c=gpd.read_file(os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson')); poly=c[c.GEOID.eq('53033')].to_crs('EPSG:26910').geometry.union_all(); rm=r.to_crs('EPSG:26910')
ix=rm.sindex.query(poly,predicate='intersects'); cand=rm.iloc[ix].copy(); print('candidates',len(cand),'county code counts',cand.county_geoid.value_counts().to_dict())
clipped=cand.geometry.intersection(poly)
print('clip types',clipped.geom_type.value_counts(dropna=False).to_dict(),'empty',int(clipped.is_empty.sum()),'zero length',int((clipped.length==0).sum()),'length>0',int((clipped.length>0).sum()))
print('positive clipped totals m',clipped.length.sum(),'median',clipped.length[clipped.length>0].median(),'max',clipped.length.max())
# nonKing geoid positive clip and King label positive clip
pos=clipped.length>0
print('positive by geoid',cand.loc[pos,'county_geoid'].value_counts().to_dict())
print('original vs clipped length ratios quant', (clipped[pos].length/cand.loc[pos].length).describe().to_dict())
print('multi',int((clipped[pos].geom_type=='MultiLineString').sum()),'geomcollection',int((clipped[pos].geom_type=='GeometryCollection').sum()))
