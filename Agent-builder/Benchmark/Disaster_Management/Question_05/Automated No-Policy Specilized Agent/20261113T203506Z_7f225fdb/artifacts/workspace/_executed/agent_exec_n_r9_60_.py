import geopandas as gpd, os, pandas as pd
from shapely.ops import unary_union
from shapely.validation import explain_validity
from pyproj import Geod
D=os.environ['AGENT_DATA_DIR']; a=gpd.read_file(os.path.join(D,'D02_regional.gpkg')); t=gpd.read_file(os.path.join(D,'lancaster_2020_population_tracts.gpkg'))
print('valid',a.geometry.is_valid.sum(),len(a), 'tractvalid',t.geometry.is_valid.sum(),len(t))
print('tract counties', t.STATEFP.unique(),t.COUNTYFP.unique(), 'pop total',pd.to_numeric(t.P1_001N).sum())
# geodesic area (m2) over lonlat polygons
geod=Geod(ellps='WGS84')
def area(g):
 if g is None or g.is_empty:return 0
 # geod.geometry_area_perimeter handles polygon/multipolygon
 return abs(geod.geometry_area_perimeter(g)[0])
# merge zones and intersect tracts
zones={z:unary_union(list(a[a.FLD_ZONE==z].geometry)) for z in a.FLD_ZONE.unique()}
rows=[]
for _,r in t.iterrows():
 g=r.geometry
 trarea=area(g)
 vals={z:area(g.intersection(geom)) for z,geom in zones.items()}
 rows.append({'GEOID':r.GEOID,'NAMELSAD':r.NAMELSAD,'pop':int(r.P1_001N),'tract_km2':trarea/1e6,**{z+'_km2':v/1e6 for z,v in vals.items()},'A+AE_km2':(vals.get('A',0)+vals.get('AE',0))/1e6,'A+AE_pct':100*(vals.get('A',0)+vals.get('AE',0))/trarea})
df=pd.DataFrame(rows)
print('area zone', {z:round(area(g)/1e6,2) for z,g in zones.items()})
print('all tract area',round(df.tract_km2.sum(),2),'overlap sums', {z:round(df[z+'_km2'].sum(),2) for z in zones})
print('tract area percentages totals',df[['A+AE_km2']].sum().iloc[0], 'pct pooled',100*df['A+AE_km2'].sum()/df.tract_km2.sum())
print('top extent',df.sort_values('A+AE_km2',ascending=False)[['GEOID','NAMELSAD','A+AE_km2','A+AE_pct']].head(10).to_string(index=False))
print('top share',df.sort_values('A+AE_pct',ascending=False)[['GEOID','NAMELSAD','A+AE_km2','A+AE_pct']].head(10).to_string(index=False))
print('nonempty tracts',sum(df['A+AE_km2']>0))
