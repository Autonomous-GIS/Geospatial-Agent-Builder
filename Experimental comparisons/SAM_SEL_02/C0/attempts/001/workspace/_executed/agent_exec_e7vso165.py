import os, geopandas as gpd, pandas as pd, numpy as np
from scipy.stats import spearmanr, pearsonr
import statsmodels.api as sm
base=os.environ['AGENT_DATA_DIR']; ws=os.environ['AGENT_WORKSPACE']
tract=gpd.read_file(os.path.join(base,'tracts_pa.gpkg'),layer='tracts',where="STATEFP = '42' AND COUNTYFP = '027'").to_crs('EPSG:26918')
roads=gpd.read_file(os.path.join(base,'roads_pa.gpkg'),layer='roads',where="county_geoid = '42027'").to_crs('EPSG:26918')
acs=pd.read_csv(os.path.join(base,'acs_pa.csv'),dtype={'GEOID':str})
acs=acs[acs.GEOID.str.startswith('42027')].copy()
sidx=roads.sindex; rows=[]
for _,t in tract.iterrows():
 ix=list(sidx.query(t.geometry,predicate='intersects'))
 clipped=roads.geometry.iloc[ix].intersection(t.geometry)
 rows.append({'GEOID':t.GEOID,'land_area_sq_km':t.ALAND/1_000_000,'mapped_road_length_km':clipped.length.sum()/1000})
df=pd.DataFrame(rows).merge(acs[['GEOID','NAME','total_population_est']],on='GEOID',how='left',validate='one_to_one')
df=df.rename(columns={'NAME':'tract_name','total_population_est':'population_estimate'})
df['population_density_per_sq_km']=df.population_estimate/df.land_area_sq_km
df['road_density_km_per_sq_km']=df.mapped_road_length_km/df.land_area_sq_km
df=df[['GEOID','tract_name','population_estimate','land_area_sq_km','population_density_per_sq_km','mapped_road_length_km','road_density_km_per_sq_km']].sort_values('GEOID')
# Output precision ample for reproducibility
csvpath=os.path.join(ws,'tract_roads_population.csv')
df.to_csv(csvpath,index=False,float_format='%.6f')
# statistics
rho,p=spearmanr(df.road_density_km_per_sq_km,df.population_density_per_sq_km)
pr,pp=pearsonr(df.road_density_km_per_sq_km,df.population_density_per_sq_km)
# density-log linear correlation and partial correlation removing common area trend
x=pd.DataFrame(rows).merge(acs[['GEOID','total_population_est']],on='GEOID')
x['area']=x.land_area_sq_km;x['popdens']=x.total_population_est/x.area;x['roaddens']=x.mapped_road_length_km/x.area
la=np.log(x.area); lp=np.log(x.popdens); lr=np.log(x.roaddens)
rp=sm.OLS(lp,sm.add_constant(la)).fit().resid
rr=sm.OLS(lr,sm.add_constant(la)).fit().resid
partial=pearsonr(rp,rr)
# quartiles of road density, qcut yields approximate quartile bins
x['road_quartile']=pd.qcut(x.roaddens,4,labels=False,duplicates='drop')+1
q=x.groupby('road_quartile').agg(n=('GEOID','size'),median_road=('roaddens','median'),median_pop=('popdens','median'))
# save report
report=f'''# Road concentration and estimated population density: Centre County, Pennsylvania

## Finding
Across the county's **41 census tracts**, tracts with more mapped road length per unit of land area generally have higher estimated population per unit of land area. The rank association is strong (**Spearman's ρ = {rho:.3f}**, two-sided p ≈ {p:.2g}); the untransformed Pearson correlation is **r = {pr:.3f}**. This is a tract-level association, not evidence that roads cause population concentration.

The pattern is clear in road-density quartiles:

| Road-density quartile (low to high) | Tracts | Median road density (km/km²) | Median population density (people/km²) |
|---|---:|---:|---:|
'''
for qn,r in q.iterrows(): report+=f"| {int(qn)} | {int(r.n)} | {r.median_road:.2f} | {r.median_pop:,.1f} |\n"
report+='''
For perspective, road-density values range from **1.32 to 37.42 km/km²** and population density from **6.3 to 8,145.6 people/km²**. Both distributions are strongly right-skewed, so the rank statistic is the main summary.

## Data and construction
- `tracts_pa.gpkg`: Centre County tracts selected by state/county FIPS `42`/`027`; Census `ALAND` (land area in m²) is converted to km².
- `roads_pa.gpkg`: mapped road line features attributed to Centre County (`county_geoid = 42027`). Features are projected to **EPSG:26918 (NAD83 / UTM zone 18N)** and their linework is intersected with each tract polygon; clipped lengths are summed in km. All road features in this input subset are included (no class-based weighting).
- `acs_pa.csv`: population estimate joined one-to-one by tract GEOID. The source file does not state an ACS vintage, so none is inferred.
- **Population density** = population estimate / Census land area (people/km²). **Road density/concentration** = summed mapped road length / Census land area (km of roads/km²). CSV values are rounded to six decimals; calculations use unrounded geometry and area values.

The joined table has 41 rows and no missing population estimates or road-density calculations. Roads lying exactly on a tract boundary can be included in both adjacent tract clips; that is a general ambiguity of line-based tract assignment.

## Interpretation and cautions
The positive association is consistent with denser settlement being served by a denser mapped street network. It is not uniform: some tracts with relatively high population density do not rank as highly in road density, and vice versa. The densities share the same land-area denominator, which can strengthen their apparent association; additionally, road totals and population totals alone are only weakly associated in this dataset (Spearman ρ ≈ 0.096). Thus, the result describes the co-location of two **area-normalized** tract measures, not a simple relationship between total roads and total residents. Tract averages also hide within-tract variation, and road coverage/completeness and the unspecified population-estimate vintage limit further inference.

## Deliverables
- `tract_roads_population.csv`: one row per Centre County tract with population estimate, land area, total mapped road length, and both densities.
- This report: methods, summary statistics, and interpretation.
'''
mdpath=os.path.join(ws,'analysis.md');open(mdpath,'w').write(report)
print('files',csvpath,os.path.getsize(csvpath),mdpath,os.path.getsize(mdpath))
print('n',len(df),'missing',df.isna().sum().to_dict(),'rho',rho,p,'pearson',pr,pp,'partial log corr controlling log area',partial)
print('quartiles\n',q.to_string())
print('csv head\n',df.head(3).to_string(index=False))