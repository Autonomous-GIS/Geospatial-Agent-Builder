import geopandas as gpd, os, sqlite3
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR'])
for fn in D.glob('*.gpkg'):
 con=sqlite3.connect(fn)
 print(fn.name,'size_mb',round(fn.stat().st_size/1e6,2),'tables',con.execute("select table_name,data_type,srs_id from gpkg_contents").fetchall())
 print('metadata tables',con.execute("select name from sqlite_master where type='table' and name like '%metadata%'").fetchall())
 con.close()
parks=gpd.read_file(D/'park_property_footprints_nyc.gpkg')
parks=parks[parks.borough=='B']
print('parks',len(parks),'unique gispropnum',parks.gispropnum.nunique(),'retired',parks.retired.value_counts(dropna=False).to_dict())
for c in ['signname','name311','typecategory','subcategory','acres','address','zipcode','jurisdiction','acquisitiondate']:
 print(c,'nonnull',int(parks[c].notna().sum()),'distinct',parks[c].nunique(dropna=True))
print('acre sum values parse',parks.acres.astype(str).head())
sch=gpd.read_file(D/'schools_brooklyn.gpkg')
print('schools unique ATS',sch.ATS.nunique(),'Name nonnull',sch.Name.notna().sum(),'districts',sch.Geographic.nunique(),'loc unique',sch.Location_C.nunique())
print('school districts',sch.Geographic.value_counts().sort_index().to_dict())
print('school duplicate names',sch.Name.duplicated().sum(),'null fields',sch.isna().sum().to_dict())
nta=gpd.read_file(D/'nta_brooklyn.gpkg')
print('nta count',len(nta),'unique name',nta.ntaname.nunique(),'valid',nta.geometry.is_valid.sum())
print('parks valid',parks.geometry.is_valid.sum(),'schools point in bbox',len(sch))