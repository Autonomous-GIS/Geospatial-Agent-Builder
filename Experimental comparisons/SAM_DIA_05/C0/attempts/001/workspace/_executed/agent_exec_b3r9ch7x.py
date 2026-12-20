import pandas as pd,os
x=pd.read_csv(os.path.join(os.environ['AGENT_WORKSPACE'],'results.csv'),dtype={'GEOID':str});
for n in [10,25,50,101]: print(n,x.head(n).polygon_vs_land_area_pct.abs().max(),x.head(n).polygon_vs_land_area_pct.abs().median())
print(x.head(101).nlargest(5,'polygon_vs_land_area_pct')[['GEOID','tract_name','land_area_km2','road_density_km_per_km2','polygon_vs_land_area_pct']].to_string(index=False));
