import geopandas as gpd, os, pandas as pd
n=gpd.read_file(os.path.join(os.environ['AGENT_DATA_DIR'],'nta_population_brooklyn.gpkg'))
print(n.ntatype.value_counts(dropna=False).to_dict())
print(n.groupby('ntatype').agg(n=('nta2020','size'),pop=('total_population_estimate','sum'),missingpop=('total_population_estimate',lambda x:x.isna().sum())).to_string())
print(n[n.total_population_estimate.isna()][['nta2020','ntaname','ntatype']].to_string(index=False))
