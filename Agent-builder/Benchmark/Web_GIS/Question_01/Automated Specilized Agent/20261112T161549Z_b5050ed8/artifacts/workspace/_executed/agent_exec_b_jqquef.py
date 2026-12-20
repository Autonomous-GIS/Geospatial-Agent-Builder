from pathlib import Path
import os, json, math, textwrap, shutil
import geopandas as gpd
import pandas as pd
from shapely.ops import unary_union

W=Path(os.environ['AGENT_WORKSPACE'])/'brooklyn_explorer'
W.mkdir(parents=True,exist_ok=True)
D=Path(os.environ['AGENT_DATA_DIR'])
parks=gpd.read_file(D/'park_property_footprints_nyc.gpkg')
schools=gpd.read_file(D/'schools_brooklyn.gpkg')
nta=gpd.read_file(D/'nta_brooklyn.gpkg')
# Respect supplied CRS, filter the park-property inventory using its borough code.
assert str(parks.crs)=='EPSG:4326' and str(schools.crs)=='EPSG:4326' and str(nta.crs)=='EPSG:4326'
p=parks.loc[parks['borough'].astype(str).str.upper().eq('B')].copy()
# Keep only useful display/identification properties; retain source geometry unchanged.
p['acres']=pd.to_numeric(p['acres'],errors='coerce')
p['acquisitiondate']=p['acquisitiondate'].astype('string').replace({'<NA>':None})
p['name']=p['signname'].where(p['signname'].notna(),p['name311'])
p=p.rename(columns={'gispropnum':'property_id','typecategory':'category','subcategory':'subtype','acquisitiondate':'acquired','jurisdiction':'jurisdiction'})
p=p[['property_id','name','category','subtype','acres','address','zipcode','jurisdiction','acquired','geometry']]
s=schools[['ATS','Building_C','Location_C','Name','Geographic','Latitude','Longitude','geometry']].copy()
s=s.rename(columns={'ATS':'ats_id','Building_C':'building_code','Location_C':'location_code','Name':'name','Geographic':'district','Latitude':'latitude','Longitude':'longitude'})
n=nta[['nta2020','ntaname','ntaabbrev','cdtaname','geometry']].copy().rename(columns={'nta2020':'nta_code','ntaname':'name','ntaabbrev':'abbreviation','cdtaname':'community_district'})
for df,fn in [(p,'parks.geojson'),(s,'schools.geojson'),(n,'neighborhoods.geojson')]:
    out=W/fn
    out.write_text(df.to_json(drop_id=True,na='null'),encoding='utf-8')
    print(fn, len(df), 'bytes',out.stat().st_size)
# Independent geometry/count checks, retaining 4326; union membership check is for extent sanity only.
nyc_bk=unary_union(nta.geometry.tolist())
school_in_nta=sum(bool(pt.within(nyc_bk) or nyc_bk.covers(pt)) for pt in s.geometry)
park_intersects=sum(bool(g.intersects(nyc_bk)) for g in p.geometry)
print('checks: park polygons valid',int(p.geometry.is_valid.sum()),'/',len(p),'; school points within BK NTA union',school_in_nta,'/',len(s),'; park polys intersect NTA union',park_intersects,'/',len(p))
print('geometry bounds',p.total_bounds.tolist(),s.total_bounds.tolist())