import os,pandas as pd,geopandas as gpd
root=os.environ['AGENT_DATA_DIR']; x=pd.read_csv(os.path.join(root,'acs_az.csv'),dtype={'GEOID':str}); y=gpd.read_file(os.path.join(root,'tracts_az.gpkg'),layer='tracts'); z=x[(x.state=='04')&(x.county=='021')]
print('n',len(z),'geo',len(y[y.GEOID.str.startswith('04021')]),'missing',z[['poverty_universe_est','below_poverty_est']].isna().sum().to_dict());z['rate']=z.below_poverty_est/z.poverty_universe_est*100
print(z.rate.describe().to_string());print('above/below/equal',sum(z.rate>20),sum(z.rate<20),sum(z.rate==20)); print('aggregate',z.below_poverty_est.sum()/z.poverty_universe_est.sum()*100)
