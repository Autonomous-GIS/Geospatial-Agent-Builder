import os, geopandas as gpd, pandas as pd, numpy as np
D=os.environ['AGENT_DATA_DIR']
f=gpd.read_file(os.path.join(D,'ida_2021_lancaster_footprint.gpkg'))
t=gpd.read_file(os.path.join(D,'lancaster_2020_population_tracts.gpkg'))
s=gpd.read_file(os.path.join(D,'schools_lancaster_2021.gpkg'))
print('CRS', f.crs,t.crs,s.crs)
print('bounds',f.total_bounds,t.total_bounds,s.total_bounds)
print('valid',f.geometry.is_valid.sum(),len(f),t.geometry.is_valid.sum(),len(t),s.geometry.is_valid.sum(),len(s))
print('empty',f.geometry.is_empty.sum(),t.geometry.is_empty.sum(),s.geometry.is_empty.sum())
print('population types',t.P1_001N.dtype,'pop sum',pd.to_numeric(t.P1_001N,errors='coerce').sum(),'tract county vals',t.COUNTYFP.unique())
print('school counties',s.CNTY.unique(),'years',s.SCHOOLYEAR.unique())
print('footprint rows',f[['Id','gridcode']].value_counts().to_dict())
# Transform to NAD83 / UTM zone 18N
crs='EPSG:26918'
f=f.to_crs(crs); t=t.to_crs(crs); s=s.to_crs(crs)
print('projected footprint area km2',f.geometry.area.sum()/1e6,'union km2',f.geometry.union_all().area/1e6)
print('tract area comparing geometry to ALAND + AWATER (median ratio)',np.median(t.geometry.area/(pd.to_numeric(t.ALAND)+pd.to_numeric(t.AWATER))))
# dissolve footprint, avoid duplicate overlapping footprint pieces
fp=f.geometry.union_all()
# intersect each tract and calculate area; raw union area
pops=pd.to_numeric(t.P1_001N,errors='coerce')
areas=t.geometry.area
inter=t.geometry.intersection(fp).area
land=pd.to_numeric(t.ALAND,errors='coerce')
water=pd.to_numeric(t.AWATER,errors='coerce')
print('overlap count', (inter>0).sum(),'outlier ratio >1 geom', (inter/areas>1.000001).sum(),'maxfraction geom', (inter/areas).max(),'maxfraction landarea', (inter/land).max())
res_geom=(pops*inter/areas).sum()
res_land=(pops*np.minimum(inter,land)/land).sum()
print('area weighted geometry',res_geom,'by ALAND denom capped',res_land)
# school point inclusion within/intersects dissolved polygon
inside=s.geometry.within(fp) | s.geometry.intersects(fp)
print('schools intersect',int(inside.sum()))
print(s.loc[inside,['NAME','CITY','STREET','NCESSCH']].to_string(index=False))
# tract detail with material contributions
out=t[['GEOID','NAME_y','P1_001N','ALAND','AWATER']].copy();out['pop']=pops;out['overlap_m2']=inter;out['area_m2']=areas;out['frac_geom']=inter/areas;out['estimated_residents']=pops*inter/areas
print(out.loc[out.overlap_m2>0,['GEOID','NAME_y','pop','frac_geom','estimated_residents']].sort_values('estimated_residents',ascending=False).to_string(index=False))
# geometry overlap union and validity after reproj
