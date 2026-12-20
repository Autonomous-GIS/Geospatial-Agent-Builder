import geopandas as gpd,pandas as pd,os,pathlib
r=pathlib.Path(os.environ['AGENT_DATA_DIR']);w=pathlib.Path(os.environ['AGENT_WORKSPACE']);
h=pd.read_csv(r/'hospitals.csv');h=h[(h.state=='WA')&(h.status=='OPEN')].dropna(subset=['latitude','longitude']);hg=gpd.GeoDataFrame(h,geometry=gpd.points_from_xy(h.longitude,h.latitude),crs=4326).to_crs(32610)
t=gpd.read_file(r/'tracts_wa.gpkg');t=t[t.GEOID.str[:5].isin(['53033','53053'])].copy(); t['rp']=t.geometry.representative_point();pts=gpd.GeoDataFrame(t[['GEOID','NAME','COUNTYFP']],geometry=t.rp,crs=t.crs).to_crs(32610); j=gpd.sjoin_nearest(pts,hg[['hospital_id','name','county','geometry']],how='left',distance_col='m');j=j.sort_values('m').drop_duplicates('GEOID');j['km']=j.m/1000
for geoid in ['53033032800','53033031502','53033032706','53053073200','53053070100','53053073006']:
 row=j[j.GEOID==geoid].iloc[0]; print(geoid,row.NAME,round(row.km,2), 'coords',round(row.geometry.y,5),round(row.geometry.x,5),'nearest',row.hospital_id,row['name'],row.county)
