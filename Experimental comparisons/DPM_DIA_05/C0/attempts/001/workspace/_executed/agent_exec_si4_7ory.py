import pandas as pd,os,fiona,geopandas as gpd
p=os.environ['AGENT_WORKSPACE']; a=pd.read_csv(p+'/audit.csv'); print(a[a.metric.str.contains('candidate|clipped_inventory|point_only|nonKing|exact_duplicate')].to_string(index=False))
with fiona.open(p+'/roads_reviewed.gpkg') as s: print('layers',fiona.listlayers(p+'/roads_reviewed.gpkg'),'rows',len(s),s.crs,s.schema,s.bounds)
