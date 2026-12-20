import os, pandas as pd, geopandas as gpd, numpy as np
root=os.environ['AGENT_DATA_DIR']; ws=os.environ['AGENT_WORKSPACE']
df=pd.read_csv(root+'/acs_fl.csv',dtype={'GEOID':'string','state':'string','county':'string','tract':'string'})
data=df[(df.state=='12')&(df.county=='086')].copy()
geo=gpd.read_file(root+'/tracts_fl.gpkg',where="COUNTYFP = '086'")
data['GEOID']=data.GEOID.str.strip(); geo['GEOID']=geo.GEOID.astype('string').str.strip()
joined=geo.merge(data[['GEOID','NAME','median_household_income_usd_est']],on='GEOID',how='left',validate='one_to_one',indicator=True,suffixes=('_boundary','_estimate'))
assert len(joined)==707 and joined.GEOID.nunique()==707 and (joined['_merge']=='both').all()
metric='median_household_income_usd_est'; vals=joined[metric].dropna(); q=vals.quantile([.2,.4,.6,.8]).to_numpy()
labels=['≤ $50,318','$50,319–$65,778','$65,779–$80,891','$80,892–$105,788','> $105,788']
joined['class_id']=pd.cut(joined[metric],[-np.inf,*q,np.inf],labels=False,include_lowest=True).astype('Int64')
joined['income_class']=joined.class_id.map({i:labels[i] for i in range(5)}).fillna('No estimate')
counts=joined.class_id.value_counts().sort_index().tolist()
export=joined[['GEOID','NAME_estimate',metric,'income_class']].copy().rename(columns={'NAME_estimate':'tract_name'})
export['state_fips']='12'; export['county_fips']='086'
export=export[['GEOID','state_fips','county_fips','tract_name',metric,'income_class']].sort_values('GEOID')
export.to_csv(os.path.join(ws,'mapped_values.csv'),index=False,na_rep='')
meta=f'''# Miami-Dade County tract-level estimated median household income map

## Deliverables
- `miami_income_map.png` — report-ready choropleth.
- `mapped_values.csv` — one record per Miami-Dade census tract, with the source estimate and assigned map class. Missing estimate cells are blank, not zero.

## Data and geography
- Attribute input: `acs_fl.csv` (provided). Mapped field: `{metric}`; unit: U.S. dollars per household, following the field name.
- Geometry input: `tracts_fl.gpkg` (provided); tract features filtered with state FIPS `12` and county FIPS `086`.
- Geographic identifier: 11-digit census tract GEOID, preserved as text. The key was checked for duplicates and joined one-to-one. All {len(joined)} geometry records matched to an attribute record; the GEOID sets match exactly.
- The supplied CSV is labeled ACS-derived by its filename, but the files do not specify estimate reference period, ACS release/table/line, uncertainty, or boundary vintage. No particular period or margin of error is inferred. The map flags the reference period as not stated.

## Measure, missingness, and classification
- Mapped quantity: the supplied estimated median household income. No rate, adjustment, inflation conversion, or other transformation was made.
- {len(joined)} tracts are mapped: {len(vals)} have numeric values and {int(joined[metric].isna().sum())} have no estimate. Missing values are shown in gray and not interpreted as zero.
- Classification: five equal-count quantile classes calculated among nonmissing Miami-Dade values (n={len(vals)}). There are {counts} tracts in the five ascending classes. County-specific integer-dollar ranges and exact quantile cutoffs:
  1. ≤ $50,318 (cutoff ${q[0]:,.1f})
  2. $50,319–$65,778 (cutoffs above ${q[0]:,.1f} through ${q[1]:,.1f})
  3. $65,779–$80,891 (cutoffs above ${q[1]:,.1f} through ${q[2]:,.1f})
  4. $80,892–$105,788 (cutoffs above ${q[2]:,.1f} through ${q[3]:,.1f})
  5. > $105,788
- Classes are based on this county's distribution; they are not fixed thresholds for comparisons with other places or years.

## Cartography and validation
- Source geometry CRS is EPSG:4326; display projection is NAD83 / Conus Albers (EPSG:5070). No area calculations were performed.
- The selected {len(joined)} source geometries are multipolygons, with no missing or empty geometries and no invalid geometries; no geometry repair was needed.
- The map uses a sequential five-color palette, white tract boundaries, and a distinct neutral fill for missing values. Class ranges, valid counts, missing count, source filenames, and projection are identified on the map.
- Processing used GeoPandas, pandas, NumPy, and Matplotlib with the provided local inputs.

## Interpretation
A choropleth displays tract-level area estimates; it does not show the distribution of income among households within a tract. Class colors emphasize relative rank, not statistical significance. The supplied files provide no uncertainty estimates, so statistical significance cannot be assessed.
'''
open(os.path.join(ws,'map_metadata.md'),'w',encoding='utf-8').write(meta)
# Validation summary and list artifacts.
print('artifacts:',[(f,os.path.getsize(os.path.join(ws,f))) for f in ['miami_income_map.png','map_metadata.md','mapped_values.csv']])
print('joined',len(joined),'valid',len(vals),'missing',int(joined[metric].isna().sum()),'class counts',counts,'q',q.tolist())
print('csv head:\n',pd.read_csv(os.path.join(ws,'mapped_values.csv')).head(3).to_string(index=False))
