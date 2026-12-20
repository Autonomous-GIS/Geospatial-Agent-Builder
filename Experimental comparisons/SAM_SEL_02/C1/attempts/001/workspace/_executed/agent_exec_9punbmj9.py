import os, warnings, numpy as np, pandas as pd, geopandas as gpd
from shapely.ops import unary_union
from scipy.stats import pearsonr, spearmanr
from libpysal.weights import Queen
from esda import Moran
import geopandas, shapely, libpysal, esda
root=os.environ['AGENT_DATA_DIR']; ws=os.environ['AGENT_WORKSPACE']
os.makedirs(ws,exist_ok=True)
# Read data and select the 41 Centre County tracts.
tracts=gpd.read_file(root+'/tracts_pa.gpkg')
roads=gpd.read_file(root+'/roads_pa.gpkg')
acs=pd.read_csv(root+'/acs_pa.csv',dtype={'GEOID':str})
tracts['GEOID']=tracts.GEOID.astype(str)
ct0=tracts[(tracts.STATEFP.astype(str)=='42')&(tracts.COUNTYFP.astype(str)=='027')].copy().sort_values('GEOID').reset_index(drop=True)
ct0['GEOID']=ct0.GEOID.astype(str)
county_acs=acs[acs.GEOID.isin(ct0.GEOID)].copy()
assert len(ct0)==41 and ct0.GEOID.is_unique and len(county_acs)==41 and county_acs.GEOID.is_unique
assert ct0.geometry.is_valid.all() and county_acs.total_population_est.notna().all()
# Project to UTM 18N; use Census ALAND for land area denominator.
ct=ct0.to_crs('EPSG:26918')
county_geom=ct.geometry.union_all()
xmin,ymin,xmax,ymax=county_geom.bounds
roads_p=roads.to_crs('EPSG:26918')
near=roads_p.cx[xmin:xmax,ymin:ymax]
near=near[near.geometry.intersects(county_geom)]
# Union the mapped linework first to avoid double counting coincident/duplicate line features.
network=unary_union(list(near.geometry))
ct['road_length_km']=[network.intersection(geom).length/1000 for geom in ct.geometry]
ct['land_area_km2']=ct['ALAND'].astype(float)/1e6
pop=county_acs.set_index('GEOID')['total_population_est'].astype(float)
ct['population_est']=ct.GEOID.map(pop)
ct['population_density_per_km2']=ct.population_est/ct.land_area_km2
ct['road_density_km_per_km2']=ct.road_length_km/ct.land_area_km2
assert np.isfinite(ct[['road_length_km','land_area_km2','population_est','population_density_per_km2','road_density_km_per_km2']].to_numpy()).all()
assert (ct.land_area_km2>0).all() and (ct.road_length_km>=0).all()
# Same-tract association; coefficients are descriptive, not IID-based inference.
x=ct.road_density_km_per_km2.to_numpy(); y=ct.population_density_per_km2.to_numpy(); n=len(ct)
rp=float(pearsonr(x,y).statistic); rs=float(spearmanr(x,y).statistic)
# Check whether the density association persists after adjusting the log counts for tract land area.
la=np.log(ct.land_area_km2.to_numpy()); lr=np.log(ct.road_length_km.to_numpy()); lp=np.log(ct.population_est.to_numpy())
def residual(v,c): return v-np.polyval(np.polyfit(c,v,1),c)
partial_log=float(pearsonr(residual(lr,la),residual(lp,la)).statistic)
# Queen-contiguity weights, row standardization; match weights IDs to sorted row order.
with warnings.catch_warnings():
 warnings.simplefilter('ignore'); w=Queen.from_dataframe(ct,ids=list(range(n)))
w.transform='r'
assert w.n==n and not w.islands and w.n_components==1
seed=202503; reps=9999
np.random.seed(seed); mor_road=Moran(x,w,permutations=reps)
np.random.seed(seed); mor_pop=Moran(y,w,permutations=reps)
# Directional bivariate Moran: focal z(x) against W z(y); randomize y across tracts.
W=w.sparse
zx=(x-x.mean())/x.std(ddof=0); zy=(y-y.mean())/y.std(ddof=0)
def bivar(a,b): return float(a @ (W @ b)/n)
obs_rp=bivar(zx,zy); obs_pr=bivar(zy,zx)
rng=np.random.default_rng(seed); perms_rp=np.empty(reps); perms_pr=np.empty(reps)
for i in range(reps):
 perms_rp[i]=bivar(zx,rng.permutation(zy))
 perms_pr[i]=bivar(zy,rng.permutation(zx))
def perm_p(obs,samples):
 center=float(samples.mean())
 return (1+int(np.sum(np.abs(samples-center)>=abs(obs-center))))/(len(samples)+1)
p_rp=perm_p(obs_rp,perms_rp); p_pr=perm_p(obs_pr,perms_pr)
# Write tract-level table, one row per tract, preserving units in the column names.
out=pd.DataFrame({
 'GEOID':ct.GEOID.astype(str),
 'tract_name':ct.NAMELSAD,
 'population_est':ct.population_est.astype(float),
 'land_area_km2':ct.land_area_km2.astype(float),
 'population_density_per_km2':ct.population_density_per_km2.astype(float),
 'road_length_km':ct.road_length_km.astype(float),
 'road_density_km_per_km2':ct.road_density_km_per_km2.astype(float),
}).sort_values('GEOID')
csvpath=os.path.join(ws,'tract_roads_population.csv')
out.to_csv(csvpath,index=False,float_format='%.6f')
# Validate file round-trip: 41 unique tracts, finite values, expected columns.
check=pd.read_csv(csvpath,dtype={'GEOID':str})
assert len(check)==41 and check.GEOID.is_unique
assert check[['population_est','land_area_km2','population_density_per_km2','road_length_km','road_density_km_per_km2']].notna().all().all()
# Report some descriptive values.
road_median=float(np.median(x)); pop_median=float(np.median(y))
road_min,road_max=float(x.min()),float(x.max()); pop_min,pop_max=float(y.min()),float(y.max())
county_union_km=network.intersection(county_geom).length/1000
tract_sum_km=float(ct.road_length_km.sum())
report=f'''# Road concentration and estimated population density: Centre County, Pennsylvania

## Findings

The analysis covers **{n} census tracts**. Tracts with greater mapped road length per unit of land generally also have higher estimated population per unit of land: the same-tract association is **Pearson r = {rp:.3f}** and **Spearman ρ = {rs:.3f}**. These are descriptive coefficients; ordinary correlation p-values are not used because tract observations are spatially dependent.

The association is strongly spatially structured as well. With row-standardized Queen-contiguity weights, global Moran's I is **{mor_road.I:.3f}** for road density and **{mor_pop.I:.3f}** for population density (each expected I = {mor_road.EI:.3f}; permutation pseudo-p = {mor_road.p_sim:.4f} and {mor_pop.p_sim:.4f}, respectively). Directional bivariate Moran statistics are **{obs_rp:.3f}** for road density at a tract against population density in neighboring tracts (permutation pseudo-p = {p_rp:.4f}) and **{obs_pr:.3f}** for population density at a tract against neighboring road density (pseudo-p = {p_pr:.4f}). With {reps:,} random permutations, the smallest attainable reported pseudo-p is 0.0001; these results are thus **p ≤ 0.0001**, not p = 0.

**Important scale caveat:** both density measures divide by the same tract land area. As a sensitivity check, the partial correlation between log road length and log population estimate, controlling linearly for log land area, is only **r = {partial_log:.3f}**. This suggests the strong density-to-density pattern should not be read as a strong relationship between the underlying tract totals independent of tract size; compact urban tracts and their shared denominator can drive much of the apparent density association. The spatial test also remains conditional on these density definitions and the chosen weights. Overall, the results support a strong geographic co-patterning of the two mapped/estimated density surfaces, but are not causal evidence.

## Measures and processing

- **Population:** `total_population_est` from the supplied `acs_pa.csv`, joined to Census tract polygons by 11-digit `GEOID`. Density is estimated persons divided by Census `ALAND` (land area) in square kilometres. The source table does not specify its estimate vintage or uncertainty in the provided fields; the values should be treated as estimates, not exact counts.
- **Road concentration:** total mapped road-line length inside each tract divided by Census land area, in **km of mapped line per km²**. All road features intersecting the Centre County tract footprint were included without a road-class filter. Linework was projected from EPSG:4326 to **EPSG:26918 (UTM 18N)**, then geometrically unioned before clipping to avoid counting coincident duplicate mapped lines more than once. Census `ALAND`, rather than polygon area including water, is the denominator for both measures.
- The tract-level road lengths sum to **{tract_sum_km:,.1f} km**; the unique linework within the county footprint is about **{county_union_km:,.1f} km**. A road coincident with a shared tract boundary can be counted in each adjoining tract's intersection, so the tract sums need not equal the unique county network total. This is retained because boundary roads are part of the mapped network for both adjoining tracts.
- The output CSV contains one row per tract and includes estimated population, land area, population density, clipped road length, and road density. Density ranges in this sample are **{road_min:.2f}–{road_max:.2f} km/km²** for roads (median {road_median:.2f}) and **{pop_min:.2f}–{pop_max:,.2f} persons/km²** for population (median {pop_median:,.2f}).

## Spatial association method

Contiguity was defined by **Queen neighbors** (shared edge or vertex), row-standardized; all {n} tracts were retained, there were **0 islands** and **1 connected component**. Arrays and weights used the same GEOID-sorted tract order. Global univariate Moran's I was assessed with {reps:,} random permutations. Bivariate Moran's I used standardized variables and the directional form `z(focal)ᵀ W z(other) / n`; the neighboring variable was permuted across tracts for its randomization test. Seed: `{seed}`. Bivariate results are reported in both directions because the focal and spatially lagged variables are not interchangeable.

## Limitations and interpretation

These are tract-level ecological patterns; they do not establish that roads cause population concentration or vice versa. Results can change with tract boundaries (the modifiable areal unit problem), the road inventory and completeness, the population-estimate vintage, land-area denominator, boundary handling, and weights definition. Queen contiguity describes adjacency, not travel access or distance. Local cluster/hotspot tests were not run, so the global results do not identify specific significant tracts. The positive bivariate spatial statistics show cross-tract spatial co-patterning under the stated weights, not a causal effect.

## Reproducibility

Inputs: `tracts_pa.gpkg`, `roads_pa.gpkg`, and `acs_pa.csv` from the provided data directory. Processing used GeoPandas {geopandas.__version__}, Shapely {shapely.__version__}, libpysal {libpysal.__version__}, and esda {esda.__version__}. The CSV was re-read and checked for 41 unique GEOIDs and finite non-missing measures.
'''
mdpath=os.path.join(ws,'analysis.md')
with open(mdpath,'w',encoding='utf-8') as f: f.write(report)
print('WROTE',csvpath,os.path.getsize(csvpath),'bytes',mdpath,os.path.getsize(mdpath),'bytes')
print('correlations',rp,rs,partial_log,'Moran',mor_road.I,mor_pop.I,'biv',obs_rp,p_rp,obs_pr,p_pr)
print('CSV preview\n',check.head(3).to_string(index=False))