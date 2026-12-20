import geopandas as gpd, os, json, math
from shapely.ops import unary_union
base=os.environ['AGENT_DATA_DIR']; paths={f.split('.')[0]:os.path.join(base,f) for f in os.listdir(base)}
fp=gpd.read_file(paths['ida_2021_lancaster_footprint']); alt=gpd.read_file(paths['ida_boundary_sensitivity']); pop=gpd.read_file(paths['lancaster_2020_population_tracts']); schools=gpd.read_file(paths['schools_lancaster_2021'])
print('pop type/sample',pop['P1_001N'].dtype, pop['P1_001N'].head().tolist(), 'tract total',pop['P1_001N'].astype(int).sum())
print('fp valid',fp.geometry.is_valid.all(),'alt valid',alt.geometry.is_valid.all(),'tracts valid',pop.geometry.is_valid.all(),'school valid',schools.geometry.is_valid.all())
# Compare current polygon area estimate with proxy that scales area fractions up by each tract's land fraction, solely as diagnostic
fp=fp.to_crs(5070); alt=alt.to_crs(5070); pop=pop.to_crs(5070); schools=schools.to_crs(5070)
G={'reconstructed':unary_union(fp.geometry),'sensitivity':unary_union(alt.geometry)}
pop['p']=pop.P1_001N.astype(int)
for n,g in G.items():
 overlap=pop.geometry.intersection(g).area / pop.geometry.area
 estimate=(overlap*pop.p).sum()
 # if distribution among land area but assume intersection's water fraction equals tract-wide water fraction (not known): normalize by tract land fraction
 land=pop.ALAND / pop.geometry.area
 proxy=(overlap/land*pop.p).sum()
 print(n,'area weighted',estimate,'landfrac-adjust diagnostic',proxy)
