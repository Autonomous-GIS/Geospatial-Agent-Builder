import os,pandas as pd,geopandas as gpd,numpy as np
from pathlib import Path
from scipy.spatial.distance import cdist
D=Path(os.environ['AGENT_DATA_DIR']); W=Path(os.environ['AGENT_WORKSPACE']); h=pd.read_csv(D/'hospitals.csv'); out=pd.read_csv(W/'maricopa_indicator_comparison.csv',dtype={'GEOID':str}); t=gpd.read_file(D/'tracts_az.gpkg');
# Duplicate coordinates and source QA for AZ open records
az=h[(h.state=='AZ')&(h.status=='OPEN')].copy()
print('AZ open coordinate duplicate rows',int(az.duplicated(['latitude','longitude'],keep=False).sum()),'duplicate coordinate pairs',int(az.duplicated(['latitude','longitude']).sum()))
print('AZ open rows missing coordinates',int(az[['latitude','longitude']].isna().any(axis=1).sum()),'IDs unique',az.hospital_id.is_unique)
# explicit nearest-distance / counts checks on select low/high rows by independent Shapely projected distance
mar=t[(t.STATEFP.astype(str).str.zfill(2)=='04')&(t.COUNTYFP.astype(str).str.zfill(3)=='013')].copy(); mar['GEOID']=mar.GEOID.astype(str).str.zfill(11); mlookup=mar.set_index('GEOID')
origin=gpd.GeoDataFrame(mar,geometry=gpd.points_from_xy(pd.to_numeric(mar.INTPTLON),pd.to_numeric(mar.INTPTLAT)),crs=4326).to_crs(26912).set_index('GEOID')
acute=h[(h.state=='AZ')&(h.status=='OPEN')&h.type.isin(['GENERAL ACUTE CARE','CRITICAL ACCESS'])].copy()
hp=gpd.GeoDataFrame(acute,geometry=gpd.points_from_xy(acute.longitude,acute.latitude),crs=4326).to_crs(26912)
for geoid in [out.iloc[0].GEOID,out.iloc[-1].GEOID]:
 pt=origin.loc[geoid].geometry; d=np.array([pt.distance(x) for x in hp.geometry])/1000; row=out[out.GEOID==geoid].iloc[0]; j=int(np.argmin(d));
 print('check',geoid,'stored',row.nearest_open_general_acute_or_critical_km,'manual',d[j],'stored_id',row.nearest_open_general_acute_or_critical_id,'manual_id',int(hp.iloc[j].hospital_id),'10km_count stored',row.open_general_acute_or_critical_sites_10km,'manual',int((d<=10).sum()))
# high-distance top tract areas, low-distance example, table file headers
print('CSV columns',out.columns.tolist())
print('low-end samples',out.tail(3)[['GEOID','nearest_open_general_acute_or_critical_km','open_general_acute_or_critical_sites_10km']].to_dict('records'))
