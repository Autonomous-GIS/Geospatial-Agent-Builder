import geopandas as gpd, os, numpy as np, pandas as pd
W=os.environ['AGENT_WORKSPACE']; z=gpd.read_file(os.path.join(W,'king_roads_reviewed.gpkg'),layer='king_roads_reviewed')
print('feature count',len(z),'components >1',sum(len(g.geoms)>1 for g in z.geometry),'total components',sum(len(g.geoms) for g in z.geometry),'coverage meters',z.geometry.length.sum(),'stored length total',z.length_m.sum(),'nonking',int((z.source_county_match==0).sum()),'clipped',int(z.was_clipped.sum()))
print('attr key',z.LINEARID.is_unique,z.geometry.is_valid.all(),z.crs)
print('outputs',[(f,os.path.getsize(os.path.join(W,f))) for f in ['king_roads_reviewed.gpkg','road_attribute_audit.csv','review_notes.md']])
