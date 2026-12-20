import geopandas as gpd,os, pandas as pd
root=os.environ['AGENT_DATA_DIR']; p=os.path.join(root,'roads_pa.gpkg')
r=gpd.read_file(p,where="county_geoid = '42027'")
c=gpd.read_file(os.path.join(root,'counties.geojson')); poly=c.loc[c.GEOID.eq('42027'),'geometry'].iloc[0]
# projected length
rp=r.to_crs(26918); pp=gpd.GeoSeries([poly],crs=4326).to_crs(26918).iloc[0]
inside=rp.geometry.intersection(pp)
print('attr rows',len(r),'unique',r.LINEARID.nunique(),'dup rows',r.LINEARID.duplicated().sum())
print('sum km',rp.length.sum()/1000, 'inside km',inside.length.sum()/1000, 'outside diff km',(rp.length-inside.length).sum()/1000)
print('features affected',sum((rp.length-inside.length)>0.001),'fully out',sum(inside.length==0),'partial',sum((inside.length>0)&(inside.length+0.001<rp.length)))
print('geom beyond fraction', (rp.length.sum()-inside.length.sum())/rp.length.sum())
print('by RTTYP')
q=pd.DataFrame({'typ':r.RTTYP.fillna('NULL'),'km':rp.length/1000,'inside':inside.length/1000})
print(q.groupby('typ').agg(n=('km','size'),km=('km','sum'),clip=('inside','sum')).to_string())
# spatial candidate: all roads intersect county, and clip; count rows
allr=gpd.read_file(os.path.join(root,'roads_pa.gpkg'))
print('total all loaded',len(allr));