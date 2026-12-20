import os,pandas as pd, geopandas as gpd
D=os.environ['AGENT_DATA_DIR']; df=pd.read_csv(os.path.join(D,'acs_fl.csv'),dtype={'GEOID':str}); md=df[(df.state==12)&(df.county==86)].copy();
print('dups geo',md.GEOID.duplicated().sum(),'duplicates income vals',md.median_household_income_usd_est.duplicated().sum())
print('population bins',pd.cut(md.total_population_est,[-1,0,99,499,999,1999,999999],labels=['0','1-99','100-499','500-999','1000-1999','2000+']).value_counts().sort_index().to_dict())
print('income missing / pop',md[md.median_household_income_usd_est.isna()].total_population_est.describe().to_dict())
print('cap rows',md[md.median_household_income_usd_est==250001][['GEOID','NAME','total_population_est']].to_dict('records'))
gdf=gpd.read_file(os.path.join(D,'tracts_fl.gpkg'))
print('geometry target count',sum(gdf.GEOID.str.startswith('12086')),'unique',gdf.GEOID.nunique())
print('missing geom count',len(set(md.GEOID)-set(gdf.GEOID)), 'extra county geoms',len(set(gdf[gdf.GEOID.str.startswith('12086')].GEOID)-set(md.GEOID)))
print('pop zero',int((md.total_population_est==0).sum()), 'income existing with zero pop',md[(md.total_population_est==0)&md.median_household_income_usd_est.notna()].shape[0])