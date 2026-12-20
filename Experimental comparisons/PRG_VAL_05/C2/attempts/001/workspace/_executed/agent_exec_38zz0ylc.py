import os,sys,time
from pathlib import Path
sys.path.insert(0,os.environ['AGENT_WORKSPACE'])
from analysis import run
out=Path(os.environ['AGENT_WORKSPACE']); inp=Path(os.environ['AGENT_DATA_DIR'])
t=time.time(); df,check=run(inp/'roads_wa.gpkg',inp/'counties.geojson',out/'results.csv')
print('elapsed',round(time.time()-t,1),'s')
print('county total',df.mapped_road_km.sum(),'attribute total',df.source_county_geoid_km.sum())
print('union check',check)
print(df.sort_values('source_minus_clipped_km',key=lambda x:x.abs(),ascending=False).head(10).to_string(index=False))
print('max diff',df.source_minus_clipped_km.abs().max(),'sum diff',df.source_minus_clipped_km.sum())