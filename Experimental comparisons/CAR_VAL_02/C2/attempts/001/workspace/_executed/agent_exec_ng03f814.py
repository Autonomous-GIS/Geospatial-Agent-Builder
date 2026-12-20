import os, json, pandas as pd, geopandas as gpd, numpy as np, mapclassify, platform
from pathlib import Path
from PIL import Image
w=Path(os.environ['AGENT_WORKSPACE']); d=Path(os.environ['AGENT_DATA_DIR'])
g=gpd.read_file(d/'counties.geojson'); p=pd.read_csv(d/'county_population.csv',dtype={'GEOID':str})
pa=g[g.STATEFP.astype(str).str.zfill(2)=='42'].merge(p[p.state_fips.eq(42)][['GEOID','population_2024']],on='GEOID',validate='one_to_one')
pa['density_per_sq_mi']=pa.population_2024/pa.CENSUSAREA
q=mapclassify.Quantiles(pa.density_per_sq_mi,k=5); n=mapclassify.NaturalBreaks(pa.density_per_sq_mi,k=5)
pa['quantile_class']=q.yb+1; pa['natural_breaks_class']=n.yb+1

def labels(b):
 out=[]; prior=0
 for i,v in enumerate(b): out.append(f'≤{v:,.1f}' if i==0 else f'({prior:,.1f}, {v:,.1f}]'); prior=float(v)
 return out
ql,nl=labels(q.bins),labels(n.bins)
pa['quantile_label']=[ql[c-1] for c in pa.quantile_class]; pa['natural_breaks_label']=[nl[c-1] for c in pa.natural_breaks_class]
pa[['GEOID','NAME','population_2024','CENSUSAREA','density_per_sq_mi','quantile_class','quantile_label','natural_breaks_class','natural_breaks_label']].rename(columns={'NAME':'county_name','CENSUSAREA':'land_area_sq_mi'}).sort_values('GEOID').to_csv(w/'county_classes.csv',index=False,float_format='%.10f')
# Stronger post-write validation.
c=pd.read_csv(w/'county_classes.csv',dtype={'GEOID':str})
assert len(c)==67 and c.GEOID.is_unique and np.allclose(c.population_2024/c.land_area_sq_mi,c.density_per_sq_mi,rtol=1e-10,atol=1e-10)
assert c.quantile_class.between(1,5).all() and c.natural_breaks_class.between(1,5).all()
assert list(c.quantile_class.value_counts().sort_index())==list(q.counts)
assert list(c.natural_breaks_class.value_counts().sort_index())==list(n.counts)
assert pa.geometry.is_valid.all() and pa.geometry.notna().all()
assert set(c.GEOID)==set(pa.GEOID)
for fn in ['pa_density_map_a.png','pa_density_map_b.png']:
 im=Image.open(w/fn); assert im.format=='PNG' and im.width>1000 and im.height>1000
state={
'objective':'Map Pennsylvania county population density using two credible value-grouping methods and assess geographic-pattern differences.',
'definition':{'measure':'population_2024 / CENSUSAREA','units':'residents per land square mile','geographic_support':'67 Pennsylvania counties','interpretation':'County-average density, not population distribution within counties or individual risk.'},
'inputs':[{'path':'counties.geojson','provenance':'Supplied local input; county geometries and GEOID/STATEFP/CENSUSAREA fields; EPSG:4326. Input has no vintage metadata.','CENSUSAREA units':'Assumed square miles, consistent with field name and the provided Census-area attribute.'},{'path':'county_population.csv','provenance':'Supplied local input; population_2024 and GEOID. Publisher/methodology/reference date within 2024 not documented in file.','units':'Population residents.'}],
'method':{'join':'Filter state FIPS 42; one-to-one join by 5-character GEOID.','formula':'population_2024 / CENSUSAREA (sq mi).','classifiers':[{'name':'Quantiles','k':5,'upper-inclusive breaks':[float(x) for x in q.bins],'counts':[int(v) for v in q.counts],'interpretation':'Within-state rank; approximately equal number of counties per class.'},{'name':'NaturalBreaks','k':5,'upper-inclusive breaks':[float(x) for x in n.bins],'counts':[int(v) for v in n.counts],'interpretation':'Data-dependent clusters for a single highly skewed distribution.'}],'palette':'YlOrRd sequential; same class order colors on both maps.','map_crs':'EPSG:5070 (USA Contiguous Albers Equal Area).'},
'findings':'Density ranges from 10.97 to 11,736.80 residents/sq mi (median 139.09; skewness 6.92). Quantiles create five populated near-equal groups (14,13,13,13,14), revealing broader rank gradations and a 14-county top tier spanning the southeast and Allegheny/other urban counties. Natural breaks instead put 48 counties in the lowest class (<=273.8), then show a narrower urban/suburban hierarchy: 13 in class 2, four in class 3, Delaware alone in class 4, and Philadelphia alone in class 5. All counties in quantile classes 1–3 map to natural-breaks class 1; quantile class 5 splits over natural-breaks classes 2–5. Quantiles emphasize relative county rank; natural breaks emphasize the strong concentration/outlier at the high end while flattening differences among most counties.',
'validation':{'feature/join':'67 PA polygon rows and 67 population rows; unique IDs; all one-to-one matches.','geometries':'All PA geometries valid and non-null; all CENSUSAREA values positive.','data':'No missing population/density; density formula validated after CSV export; CSV retains 10 decimal places for calculated density.','classification':'Each scheme assigns all 67 counties; non-empty classes and exported counts agree with classifier; breaks ordered and maximum covered.','visual':'Both final PNGs visually inspected; class legend and units, state/county boundaries, title, source/method notes legible; legend does not obscure polygons.','files':['pa_density_map_a.png','pa_density_map_b.png','county_classes.csv']},
'limitations':['Input provenance is local-only; population source/method and precise reference dates are unavailable and were not externally verified.','CENSUSAREA treated as land area in square miles as implied by field; input documentation absent.','Density is not a rate of a specific event; no uncertainty intervals supplied. County aggregation, MAUP, and within-county variation limit inference.','Breaks are sample-dependent display choices, not thresholds of policy or significance; do not compare other dates with independently recomputed breaks.'],
'artifacts':{'Workspace/pa_density_map_a.png':'Quantile choropleth','Workspace/pa_density_map_b.png':'Natural-breaks choropleth','Workspace/county_classes.csv':'County population, area, calculated density, classes and interval labels for both approaches.'},
'software_versions':{'Python':platform.python_version(),'GeoPandas':gpd.__version__,'pandas':pd.__version__,'mapclassify':mapclassify.__version__}
}
(w/'skill_task_state.json').write_text(json.dumps(state,indent=2))
print('PASS',{'rows':len(c),'quantile_counts':c.quantile_class.value_counts().sort_index().tolist(),'natural_counts':c.natural_breaks_class.value_counts().sort_index().tolist(),'density_range':[float(c.density_per_sq_mi.min()),float(c.density_per_sq_mi.max())],'files':{fn:(w/fn).stat().st_size for fn in ['pa_density_map_a.png','pa_density_map_b.png','county_classes.csv','skill_task_state.json']}})
