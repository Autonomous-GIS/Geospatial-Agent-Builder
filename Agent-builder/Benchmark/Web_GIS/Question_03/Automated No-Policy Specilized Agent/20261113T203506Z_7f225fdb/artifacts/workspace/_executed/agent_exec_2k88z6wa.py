import geopandas as gpd, json, os, math
from pathlib import Path
from datetime import date
from shapely.geometry import mapping
ws=Path(os.environ['AGENT_WORKSPACE']); out=ws/'brooklyn_school_map'; (out/'data').mkdir(parents=True,exist_ok=True)
r=Path(os.environ['AGENT_DATA_DIR'])
nta=gpd.read_file(r/'nta_brooklyn.gpkg'); sch=gpd.read_file(r/'schools_brooklyn.gpkg')
# Project only relevant source fields and calculate point-to-neighborhood assignment using polygon containment.
join=gpd.sjoin(sch,nta[['nta2020','ntaname','geometry']],how='left',predicate='within')
assert len(join)==600 and join.nta2020.notna().all()
# clean GeoJSON property schema, retain WGS84 coordinates
nfeatures=[]
for _,row in nta.iterrows():
    props={'nta_code':str(row['nta2020']),'neighborhood':str(row['ntaname']), 'abbreviation':str(row['ntaabbrev']), 'community_district':str(row['cdta2020']), 'district_name':str(row['cdtaname'])}
    nfeatures.append({'type':'Feature','geometry':mapping(row.geometry),'properties':props})
sfeatures=[]
for ix,row in join.iterrows():
    props={'ats_id':str(row['ATS']),'school_name':str(row['Name']),'building_code':str(row['Building_C']),'location_code':str(row['Location_C']),'geographic_district':int(row['Geographic']) if row['Geographic'] is not None else None,'latitude':float(row['Latitude']),'longitude':float(row['Longitude']),'nta_code':str(row['nta2020']),'neighborhood':str(row['ntaname'])}
    sfeatures.append({'type':'Feature','geometry':mapping(row.geometry),'properties':props})
for name,features in [('neighborhoods.geojson',nfeatures),('schools.geojson',sfeatures)]:
    (out/'data'/name).write_text(json.dumps({'type':'FeatureCollection','features':features},separators=(',',':')))
# counts + bounding boxes
neigh_school_counts=join.groupby('nta2020').size().to_dict()
for f in nfeatures: f['properties']['school_count']=int(neigh_school_counts.get(f['properties']['nta_code'],0))
(out/'data'/'neighborhoods.geojson').write_text(json.dumps({'type':'FeatureCollection','features':nfeatures},separators=(',',':')))
nbounds=nta.total_bounds.tolist(); sbounds=sch.total_bounds.tolist()
summary={'title':'Brooklyn neighborhoods and public schools','crs':'OGC:CRS84 (longitude, latitude; GeoJSON coordinates)','neighborhood_count':len(nta),'school_count':len(sch),'schools_within_neighborhood_polygons':int(join.nta2020.notna().sum()),'schools_outside_neighborhood_polygons':int(join.nta2020.isna().sum()),'neighborhood_bounds_wgs84':nbounds,'school_bounds_wgs84':sbounds,'combined_bounds_wgs84':[min(nbounds[0],sbounds[0]),min(nbounds[1],sbounds[1]),max(nbounds[2],sbounds[2]),max(nbounds[3],sbounds[3])],'sources':[{'file':'nta_brooklyn.gpkg','layer':'nta_brooklyn','feature_count':len(nta),'source_record_timestamp':'2026-11-02T19:20:20.395Z'},{'file':'schools_brooklyn.gpkg','layer':'schools_brooklyn','feature_count':len(sch),'source_record_timestamp':'not present in source attributes'}],'coverage_note':'Coverage is the spatial extent of supplied Brooklyn neighborhood polygons and supplied school point locations; it does not imply a complete school inventory. All supplied school points fall within one supplied neighborhood polygon under point-in-polygon containment.','read_only':True}
(out/'data'/'coverage.json').write_text(json.dumps(summary,indent=2))
print(json.dumps({'output':str(out),'neighborhoods_bytes':(out/'data/neighborhoods.geojson').stat().st_size,'schools_bytes':(out/'data/schools.geojson').stat().st_size,'summary':summary},indent=2))