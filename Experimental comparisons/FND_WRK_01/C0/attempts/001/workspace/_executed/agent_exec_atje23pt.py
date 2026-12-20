from pathlib import Path
import os, geopandas as gpd, pandas as pd
out=Path(os.environ['AGENT_WORKSPACE'])
g=gpd.read_file(out/'monitored_counties_2024.gpkg',layer='monitored_counties_2024').sort_values('rank')
g.to_file(out/'monitored_counties_2024.gpkg',layer='monitored_counties_2024',driver='GPKG',index=False)
p=out/'methods.md'; text=p.read_text(); text=text.replace('g = gpd.GeoDataFrame(g, geometry="geometry", crs=b.crs).to_crs("EPSG:4326")\ng.to_file', 'g = gpd.GeoDataFrame(g, geometry="geometry", crs=b.crs).to_crs("EPSG:4326")\ng = g.sort_values("rank")\ng.to_file')
p.write_text(text)
csv=pd.read_csv(out/'monitored_counties_2024.csv')
g2=gpd.read_file(out/'monitored_counties_2024.gpkg',layer='monitored_counties_2024')
print('aligned',csv.county_geoid.tolist()==g2.county_geoid.tolist(),'rows',len(g2),'CRS',g2.crs,'nullgeom',g2.geometry.isna().sum(),'invalid',(~g2.geometry.is_valid).sum())
print('top3',csv[['rank','county','max_daily_mean_ug_m3_lc','date_local']].head(3).to_dict('records'))