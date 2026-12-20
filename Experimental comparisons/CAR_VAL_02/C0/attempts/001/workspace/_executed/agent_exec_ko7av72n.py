import os, geopandas as gpd,pandas as pd,numpy as np,mapclassify
p=os.environ['AGENT_DATA_DIR']; g=gpd.read_file(os.path.join(p,'counties.geojson')); pop=pd.read_csv(os.path.join(p,'county_population.csv'),dtype={'GEOID':str})
pa=g[g.STATEFP=='42'].merge(pop[['GEOID','population_2024']],on='GEOID',validate='one_to_one')
pa['density']=pa.population_2024/pa.CENSUSAREA
for Cls in [mapclassify.Quantiles,mapclassify.NaturalBreaks]:
 c=Cls(pa.density,k=5)
 print(Cls.__name__,c.bins,np.bincount(c.yb), 'unique',pa.density.nunique())
print(pa.nlargest(10,'density')[['NAME','population_2024','CENSUSAREA','density']].to_string(index=False))
print(pa.density.describe())