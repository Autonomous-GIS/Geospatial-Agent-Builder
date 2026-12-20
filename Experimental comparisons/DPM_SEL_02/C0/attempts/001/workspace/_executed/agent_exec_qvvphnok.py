import geopandas as gpd, pandas as pd, numpy as np, os, json
from pathlib import Path
root=Path(os.environ['AGENT_DATA_DIR']); out=Path(os.environ['AGENT_WORKSPACE']);out.mkdir(parents=True,exist_ok=True)
gdf=gpd.read_file(root/'tracts_wa.gpkg',layer='tracts')
acs=pd.read_csv(root/'acs_wa.csv',dtype={'state':'string','county':'string','tract':'string','GEOID':'string'})
# Scope to Washington state and King County, retaining geographic key formatting.
kg=gdf.loc[(gdf['STATEFP']=='53') & (gdf['COUNTYFP']=='033')].copy()
ka=acs.loc[(acs['state'].str.zfill(2)=='53') & (acs['county'].str.zfill(3)=='033')].copy()
# Audit key uniqueness and set coverage before joining.
gdup=int(kg.GEOID.duplicated().sum()); adup=int(ka.GEOID.duplicated().sum())
gkeys=set(kg.GEOID.astype(str)); akeys=set(ka.GEOID.astype(str))
geo_only=sorted(gkeys-akeys); acs_only=sorted(akeys-gkeys)
# Use cardinality-checked left join to preserve every target geography.
keep=['GEOID','NAME','total_population_est','median_household_income_usd_est','poverty_universe_est','below_poverty_est']
joined=kg.merge(ka[keep].rename(columns={'NAME':'acs_name'}),on='GEOID',how='left',validate='one_to_one',indicator=True)
matched=joined['_merge'].eq('both')
joined['poverty_rate_pct']=np.where(joined['poverty_universe_est'].notna() & (joined['poverty_universe_est']>0),100*joined['below_poverty_est']/joined['poverty_universe_est'],np.nan)
joined=joined.drop(columns='_merge')
# Keep source geography identifiers/metadata and supplied estimates; explicitly order attributes.
cols=['STATEFP','COUNTYFP','TRACTCE','GEOID','GEOIDFQ','NAME','NAMELSAD','MTFCC','FUNCSTAT','ALAND','AWATER','INTPTLAT','INTPTLON','acs_name','total_population_est','median_household_income_usd_est','poverty_universe_est','below_poverty_est','poverty_rate_pct','geometry']
joined=joined[cols]
gpkg=out/'king_tract_demographics.gpkg'
if gpkg.exists(): gpkg.unlink()
joined.to_file(gpkg,layer='king_tract_demographics',driver='GPKG',index=False)
# Audit report rows
rows=[]
def add(metric,value,notes=''): rows.append({'metric':metric,'value':value,'notes':notes})
add('geography_source_features',len(gdf),'Input layer: tracts from tracts_wa.gpkg')
add('acs_source_records',len(acs),'Input file: acs_wa.csv')
add('geography_target_features',len(kg),'Washington (STATEFP=53), King County (COUNTYFP=033)')
add('acs_target_records',len(ka),'Filtered using state=53 and county=033')
add('geography_duplicate_GEOID_count',gdup)
add('acs_duplicate_GEOID_count',adup)
add('geography_keys_without_acs',len(geo_only),';'.join(geo_only[:50]))
add('acs_keys_without_geography',len(acs_only),';'.join(acs_only[:50]))
add('matched_features',int(matched.sum()),'Exact GEOID matches')
add('unmatched_geography_features',int((~matched).sum()),'Left join preserves target geographies')
add('output_features',len(joined),'Single feature per King County census tract')
add('missing_total_population_est',int(joined.total_population_est.isna().sum()))
add('missing_median_household_income_usd_est',int(joined.median_household_income_usd_est.isna().sum()))
add('missing_poverty_universe_est',int(joined.poverty_universe_est.isna().sum()))
add('missing_below_poverty_est',int(joined.below_poverty_est.isna().sum()))
add('missing_derived_poverty_rate_pct',int(joined.poverty_rate_pct.isna().sum()),'Undefined when poverty universe is missing or zero')
add('invalid_geometry_count',int((~joined.geometry.is_valid).sum()))
add('output_crs',str(joined.crs),'Preserved from source geography')
add('join_method','left, one_to_one','GEOID string exact match')
pd.DataFrame(rows).to_csv(out/'join_report.csv',index=False)
