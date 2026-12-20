import os, geopandas as gpd, pandas as pd, numpy as np
D=os.environ['AGENT_DATA_DIR']; roads=gpd.read_file(D+'/roads_pa.gpkg',layer='roads'); counties=gpd.read_file(D+'/counties.geojson')
county=counties.loc[counties.GEOID=='42027'].to_crs(roads.crs).geometry.union_all()
idx=roads.sindex.query(county,predicate='intersects')
print('bbox spatial candidate',len(idx))
sp=np.zeros(len(roads),dtype=bool); sp[idx]=roads.geometry.iloc[idx].intersects(county).to_numpy()
code=roads.county_geoid.eq('42027').to_numpy()
print('code',code.sum(),'spatial',sp.sum(),'both',(code&sp).sum(),'code_only',(code&~sp).sum(),'spatial_only',(~code&sp).sum(),'union',(code|sp).sum())
print('linearid duplicates',roads.LINEARID.duplicated().sum(),'code intersect records feature id missing')
# project lengths, selected county length clipped
rp=roads.to_crs(26918); cp=counties.loc[counties.GEOID=='42027'].to_crs(26918).geometry.union_all()
geom=rp.geometry
length=geom.length
clip=geom.iloc[idx].intersection(cp).length
sp_len_inside=float(clip.sum())
code_len=float(length[code].sum())
code_inside=float(geom[code].intersection(cp).length.sum())
full_sp_len=float(length[sp].sum())
print('km code full, code clipped, spatial full, spatial clipped',code_len/1000,code_inside/1000,full_sp_len/1000,sp_len_inside/1000)
# disagreements detail
m=roads.loc[code^sp,['LINEARID','FULLNAME','RTTYP','MTFCC','county_geoid','geometry']].copy(); m['code_selected']=code[code^sp];m['spatial_intersects']=sp[code^sp]
print(m.drop(columns='geometry').groupby(['code_selected','spatial_intersects'],dropna=False).size())
print('disagreement examples',m.drop(columns='geometry').head(12).to_string(index=False))
# code status counts intersection ratio
