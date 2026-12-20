import geopandas as gpd,os,numpy as np,pandas as pd
D=os.environ['AGENT_DATA_DIR']; bk=gpd.read_file(D+'/park_property_area_nta.gpkg'); bk=bk[bk.boroname.eq('Brooklyn')].to_crs(2263)
p=gpd.read_file(D+'/park_property_footprints_nyc.gpkg').to_crs(2263)
for nm in ['Spring Creek-Starrett City','Jamaica Bay (West)','Canarsie Park & Pier','East New York-New Lots','Flatlands']:
 row=bk[bk.ntaname.eq(nm)].iloc[0]
 print('\n',nm,'centroid inside?',row.geometry.covers(row.geometry.centroid),'centroid point',row.geometry.centroid.x,row.geometry.centroid.y)
 for label,point in [('centroid',row.geometry.centroid),('point_on_surface',row.geometry.representative_point())]:
  dd=p.geometry.distance(point)
  ii=dd.idxmin(); rr=p.loc[ii]
  print(label, 'distance m',dd.loc[ii]*.3048,'parkname',rr.get('name311'),'location',rr.get('location'),'type',rr.get('typecategory'),'borough',rr.get('borough'))
print('\ncentroids outside:')
for _,r in bk.iterrows():
 if not r.geometry.covers(r.geometry.centroid): print(r.ntaname)
