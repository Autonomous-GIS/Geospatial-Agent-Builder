# count IDs and FIPS comparison to geographic assignment
import os,pandas as pd,geopandas as gpd
D=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'hospitals.csv'))
c=gpd.read_file(os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson'))
metro=['Collin','Dallas','Denton','Ellis','Hunt','Johnson','Kaufman','Parker','Rockwall','Tarrant','Wise']
x=D[(D.state=='TX')&D.county.isin(metro)].copy(); p=gpd.GeoDataFrame(x,geometry=gpd.points_from_xy(x.longitude,x.latitude),crs=4326)
j=gpd.sjoin(p,c[(c.STATEFP=='48')&c.NAME.isin(metro)][['NAME','GEOID','geometry']],predicate='within')
print('unique id',x.hospital_id.nunique(),len(x),'duplicate coords',x.duplicated(['latitude','longitude']).sum())
print('fips mismatch',sum(j.county_fips.astype('Int64').astype(str)!=j.GEOID.astype(str)),len(j))
print(j[j.county_fips.astype('Int64').astype(str)!=j.GEOID.astype(str)][['hospital_id','county','county_fips','NAME','GEOID']].to_string(index=False))
