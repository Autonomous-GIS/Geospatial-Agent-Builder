import os, json, pandas as pd, geopandas as gpd, numpy as np
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE']); d=Path(os.environ['AGENT_DATA_DIR'])
csv=pd.read_csv(w/'county_classes.csv')
# Recheck output columns, assignments, coverage, data integrity and map files.
geo=gpd.read_file(d/'counties.geojson'); pop=pd.read_csv(d/'county_population.csv',dtype={'GEOID':str})
pag=geo[geo.STATEFP.astype(str).str.zfill(2)=='42'].copy(); pap=pop[pop.state_fips.eq(42)]
assert len(csv)==len(pag)==len(pap)==67 and csv.GEOID.is_unique
assert csv.density_per_sq_mi.notna().all() and csv.land_area_sq_mi.gt(0).all()
assert np.allclose(csv.population_2024/csv.land_area_sq_mi,csv.density_per_sq_mi,rtol=1e-10)
assert csv.quantile_class.between(1,5).all() and csv.natural_breaks_class.between(1,5).all()
assert set(csv.GEOID)==set(pag.GEOID) and set(csv.GEOID)==set(pap.GEOID)
for f in ['pa_density_map_a.png','pa_density_map_b.png']:
    from PIL import Image
    im=Image.open(w/f); assert im.format=='PNG' and im.width>1000 and im.height>1000
record={
 'objective':'Map Pennsylvania county population density using two grouping approaches and assess how the geographic interpretation changes.',
 'definition':{'mapped_quantity':'2024 county population estimate / county land area','units':'residents per land square mile','geographic_support':'67 Pennsylvania counties','interpretation':'A county-level average density, not within-county distribution or individual risk.'},
 'inputs':[{'path':'counties.geojson','provenance':'Supplied local input; county polygons with GEOID, STATEFP, CENSUSAREA field and EPSG:4326 CRS','period':'No vintage metadata available in supplied file','units':'CENSUSAREA interpreted as land square miles based on field name and supplied geometry attributes.'},{'path':'county_population.csv','provenance':'Supplied local input; population_2024 field and GEOID','period':'2024 as indicated by field name','units':'residents; source publisher/method not specified in supplied file.'}],
 'selected_method':{'measure':'population_2024 / CENSUSAREA; ratio not needed because each row is a county-level total over its area','classifications':[{'name':'Quantiles','k':5,'breaks_upper_inclusive':[53.4165923,98.61329752,193.45022793,458.22733287,11736.79540048],'counts':[14,13,13,13,14],'purpose':'Within-Pennsylvania rank with near-equal county counts.'},{'name':'NaturalBreaks','k':5,'breaks_upper_inclusive':[273.75773896,873.72014575,1820.11841669,3181.42110388,11736.79540048],'counts':[48,13,4,1,1],'purpose':'Data-dependent clusters in this skewed single-period distribution.'}],'palette':'YlOrRd sequential; identical class-order ramp for both maps','map_crs':'EPSG:5070 (USA Contiguous Albers Equal Area)'},
 'verified_evidence_and_artifacts':['67/67 one-to-one GEOID match between PA polygons and population records; 67 unique output IDs.','67 valid polygon geometries in source layer; all PA areas positive and all joined populations/densities present.','CSV checks: density equals population / land area; both class IDs in 1..5.','Rendered and visually inspected final PNGs: legend intervals/units, title, boundaries, and source/method note visible; county fill not obscured.','Workspace/pa_density_map_a.png','Workspace/pa_density_map_b.png','Workspace/county_classes.csv'],
 'completed_operations':['Filtered supplied nationwide inputs to STATEFP/state_fips 42 (Pennsylvania).','Validated one-to-one join by 5-character GEOID.','Calculated resident density using population_2024 divided by CENSUSAREA.','Classified with mapclassify Quantiles(k=5) and NaturalBreaks(k=5); retained unrounded breaks for assignment.','Generated two equal-area maps and county-level CSV including density and both class IDs/interval labels.','Compared class sizes, breaks and cross-tabulation to assess geographic pattern sensitivity.'],
 'assessment':'The strongly right-skewed distribution (median 139.1; maximum 11,736.8 residents/sq mi) yields very different maps. Quantiles allocate 13–14 counties per class and show a broader gradation, including a 14-county top tier across southeast/urban counties and Allegheny. Natural breaks place 48 counties in the lowest bin (<=273.8), then isolate a smaller urban/suburban hierarchy: 13 in class 2, four in class 3, Delaware County alone in class 4, and Philadelphia alone in class 5. All quantile classes 1–3 map to natural-breaks class 1; the quantile top class splits across natural-breaks classes 2–5. Thus quantiles are useful for county rank, while natural breaks better expose density concentration/outliers but visually flatten differences among most counties.',
 'unresolved_assumptions_and_limits':['Population publisher, estimation methodology, and exact reference date within 2024 are not specified in the supplied CSV and were not independently verified.','CENSUSAREA treated as county land area in sq mi; the local input provides no full documentation/vintage.','No uncertainty intervals or suppression flags are present; map describes relative density only, not statistical significance or risk.','Areal aggregation, county size/support and MAUP limit within-county or individual-level inference; breaks are display choices, not policy thresholds.','Natural-breaks and quantile thresholds are specific to this PA dataset/time and should not be reused for cross-year comparison without fixed common breaks.'],
 'validation_gates':{'join_and_geometry':'passed','numeric_measure_and_denominator':'passed with provenance caveat above','class_count_and_assignment':'passed; nonempty classes sum to 67 for both schemes','visual_review':'passed for both map images','reproducibility':'inputs, formula, schemes, breaks, colors, CRS and output paths recorded; library versions not yet captured'},
 'next_action':'Deliver the two final PNGs and county_classes.csv; cite pattern divergence and limits.'
}
record['software_versions']={'Python':__import__('platform').python_version(),'GeoPandas':gpd.__version__,'pandas':pd.__version__,'mapclassify':__import__('mapclassify').__version__}
(w/'skill_task_state.json').write_text(json.dumps(record,indent=2))
print('validation passed; dims and bytes:')
from PIL import Image
for fn in ['pa_density_map_a.png','pa_density_map_b.png']:
 im=Image.open(w/fn); print(fn,im.size,(w/fn).stat().st_size)
print('county_classes.csv',csv.shape,(w/'county_classes.csv').stat().st_size,'state record', (w/'skill_task_state.json').stat().st_size)
print('density range',csv.density_per_sq_mi.min(),csv.density_per_sq_mi.max(),'median',csv.density_per_sq_mi.median())
