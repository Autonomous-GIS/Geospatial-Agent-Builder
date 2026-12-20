import os, geopandas as gpd, pandas as pd, numpy as np, mapclassify
root=os.environ['AGENT_DATA_DIR']; g=gpd.read_file(os.path.join(root,'counties.geojson')); d=pd.read_csv(os.path.join(root,'county_population.csv'),dtype={'GEOID':str})
print(g.shape,g.crs,g.columns.tolist()); print(g.dtypes.to_string()); print('dups',g.GEOID.duplicated().sum(),d.GEOID.duplicated().sum())
pa=g[g.STATEFP=='42'].copy(); pop=d[d.state_name=='Pennsylvania'].copy()
print('features',len(pa),'records',len(pop),'geo ids missing data',len(set(pa.GEOID)-set(pop.GEOID)),'table only',len(set(pop.GEOID)-set(pa.GEOID)))
pa=pa.merge(pop[['GEOID','population_2024']],on='GEOID',how='left',validate='one_to_one',indicator=True)
print(pa._merge.value_counts().to_dict()); pa['density_per_sq_mi']=pa.population_2024/pa.CENSUSAREA
print(pa.density_per_sq_mi.describe().to_string());
for clf in (mapclassify.Quantiles(pa.density_per_sq_mi,k=5),mapclassify.NaturalBreaks(pa.density_per_sq_mi,k=5)):
 print(type(clf).__name__,clf.bins,clf.counts)
print(pa.nlargest(10,'density_per_sq_mi')[['NAME','population_2024','CENSUSAREA','density_per_sq_mi']].to_string(index=False))