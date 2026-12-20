import geopandas as gpd,os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'roads_pa.gpkg')
x=gpd.read_file(p,bbox=(-77.5,40.8,-77.4,40.9));print(x.index[:5].tolist(),x.index.name,x.columns.tolist())