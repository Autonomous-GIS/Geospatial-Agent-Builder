import geopandas as gpd, pandas as pd, os
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE']); cp=ws/'county_shape_sensitivity.csv'; gp=ws/'screening.gpkg'
df=pd.read_csv(cp,dtype={'GEOID':str,'STATEFP':str,'COUNTYFP':str})
df=df.rename(columns={'CENSUSAREA_sqmi_input':'CENSUSAREA'})
df.to_csv(cp,index=False,float_format='%.10g')
g=gpd.read_file(gp,layer='fl_county_shape_screen')
if 'CENSUSAREA_sqmi_input' in g.columns: g=g.drop(columns=['CENSUSAREA_sqmi_input'])
tmp=ws/'screening_tmp.gpkg'; g.to_file(tmp,layer='fl_county_shape_screen',driver='GPKG',index=False)
tmp.replace(gp)
r=gpd.read_file(gp,layer='fl_county_shape_screen')
print('CSV columns',df.columns.tolist())
print('GPKG columns',r.columns.tolist())
print('rows/crs',len(r),r.crs.to_epsg(),'valid',r.geometry.is_valid.all())