import geopandas as gpd, pathlib, os, numpy as np
from shapely.ops import unary_union
r=pathlib.Path(os.environ['AGENT_DATA_DIR']); c=gpd.read_file(r/'counties.geojson'); t=gpd.read_file(r/'tracts_fl.gpkg')
county=c[c.GEOID=='12086'].to_crs('EPSG:5070').geometry.iloc[0]
tracts=t[(t.STATEFP=='12')&(t.COUNTYFP=='086')].to_crs('EPSG:5070').copy()
print('county valid',county.is_valid,'type',county.geom_type,'area km2',county.area/1e6,'bounds 5070',county.bounds)
print('tract area sum km2',tracts.geometry.area.sum()/1e6, 'unioning...')
u=unary_union(list(tracts.geometry))
ix=county.intersection(u); spill=u.difference(county); gap=county.difference(u); sym=county.symmetric_difference(u)
for name,g in [('union',u),('inter',ix),('outside',spill),('gap',gap),('symdiff',sym)]: print(name,g.geom_type,'area km2',g.area/1e6,'components',len(g.geoms) if hasattr(g,'geoms') else 1)
print('county uncovered %',gap.area/county.area*100,'tract outside %',spill.area/u.area*100,'IoU',ix.area/sym.area if False else ix.area/(county.area+u.area-ix.area))
# geometry-to-geometry areas per tract and any outside
tracts['geom_km2']=tracts.area/1e6
tracts['intersection_km2']=[x.intersection(county).area/1e6 for x in tracts.geometry]
tracts['outside_km2']=tracts.geom_km2-tracts.intersection_km2
tracts['cover']=tracts.intersection_km2/tracts.geom_km2
print('tract cover distribution',tracts.cover.describe(percentiles=[.01,.05,.25,.5,.75,.95,.99]).to_dict())
print('tracts any spill', (tracts.outside_km2>1e-8).sum(),'below 99.9%',(tracts.cover<.999).sum(),'below 99%',(tracts.cover<.99).sum(),'min',tracts.loc[tracts.cover.idxmin(),['GEOID','geom_km2','intersection_km2','outside_km2','cover']].to_dict())
print('lowest 15'); print(tracts.sort_values('cover')[['GEOID','NAMELSAD','geom_km2','intersection_km2','outside_km2','cover']].head(15).to_string(index=False))
# Attributes vs polygon area
tracts['reported_total_km2']=(tracts.ALAND+tracts.AWATER)/1e6
tracts['reported_land_km2']=tracts.ALAND/1e6
print('attr geom ratio total', (tracts.geom_km2/tracts.reported_total_km2).describe().to_dict())
print('sum reported',tracts.ALAND.sum()/1e6,tracts.AWATER.sum()/1e6,'sumgeom',tracts.geom_km2.sum())
print('tract 990000',tracts[tracts.TRACTCE=='990000'][['GEOID','NAMELSAD','ALAND','AWATER','geom_km2','cover']].to_string(index=False))