import os, json, math, pandas as pd, numpy as np, rasterio, geopandas as gpd, matplotlib
W=os.environ['AGENT_WORKSPACE']; D=os.environ['AGENT_DATA_DIR']
a=pd.read_csv(os.path.join(W,'king_landcover_areas.csv'))
g=gpd.read_file(os.path.join(D,'counties.geojson')); k=g[g.GEOID.astype(str)=='53033'].to_crs(5070)
sqmi=float(k.CENSUSAREA.iloc[0]); km2=sqmi*2.589988110336
sumkm=float(a.area_km2.sum()); waterkm=float(a.loc[a.class_code==11,'area_km2'].iloc[0]); ice=float(a.loc[a.class_code==12,'area_km2'].iloc[0]); vec=float(k.geometry.area.iloc[0])/1e6
print('sum csv',sumkm,'Census land sqmi/km2',sqmi,km2,'area gap km2 pct vs census',(sumkm-km2)/km2*100,'vector area',vec,'nonwaterish raster km2',sumkm-waterkm-ice,'diff to Census',sumkm-waterkm-ice-km2)
print('versions pandas',pd.__version__,'geopandas',gpd.__version__,'rasterio',rasterio.__version__,'matplotlib',matplotlib.__version__)
for f in ['king_landcover_map.png','king_landcover_areas.csv']: print(f,os.path.getsize(os.path.join(W,f)))