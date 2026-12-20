import os, math, json
from pathlib import Path
import pandas as pd, geopandas as gpd
import numpy as np
from shapely.geometry import Point

root=Path(os.environ['AGENT_DATA_DIR']); out=Path(os.environ['AGENT_WORKSPACE']); out.mkdir(parents=True,exist_ok=True)
h=pd.read_csv(root/'hospitals.csv'); pop=pd.read_csv(root/'county_population.csv',dtype={'GEOID':str}); counties=gpd.read_file(root/'counties.geojson')
# Normalize county identifiers and select Arizona county polygons
counties['GEOID']=counties['GEOID'].astype(str).str.zfill(5)
counties['STATEFP']=counties['STATEFP'].astype(str).str.zfill(2)
az=counties[counties.STATEFP=='04'].copy()
pop['GEOID']=pop['GEOID'].astype(str).str.zfill(5)
az=az.merge(pop[['GEOID','population_2024']],on='GEOID',how='left',validate='one_to_one')
assert len(az)==15 and az.population_2024.notna().all()
# Select recorded OPEN point facilities (all facility types and states); beds missing remains unknown.
h['status_norm']=h.status.astype('string').str.strip().str.upper()
open_h=h[h.status_norm.eq('OPEN') & h.latitude.notna() & h.longitude.notna()].copy()
open_h['beds_num']=pd.to_numeric(open_h.beds,errors='coerce')
# Sanity check coordinate and bed values
valid_coord=open_h.latitude.between(-90,90)&open_h.longitude.between(-180,180)
assert valid_coord.all()
assert not (open_h.beds_num.dropna()<0).any()
# Use CONUS Albers equal-area projection for consistent regional distance calculation.
open_g=gpd.GeoDataFrame(open_h,geometry=gpd.points_from_xy(open_h.longitude,open_h.latitude),crs='EPSG:4326').to_crs('EPSG:5070')
azp=az.to_crs('EPSG:5070')
thresholds=[20,10]
records=[]
county_sets={t:{} for t in thresholds}
for _,r in azp.iterrows():
    geoid=r.GEOID
    for t in thresholds:
        geom=r.geometry.buffer(t*1000)
        ix=np.flatnonzero(open_g.geometry.intersects(geom).to_numpy())
        ids=set(open_g.iloc[ix].hospital_id.astype(int).tolist())
        county_sets[t][geoid]=ids
        sel=open_g.iloc[ix]
        n=len(sel); known=sel.beds_num.notna(); beds=float(sel.loc[known,'beds_num'].sum())
        records.append({'GEOID':geoid,'county':r['NAME'],'distance_km':t,'population_2024':int(r.population_2024),
                        'open_facilities':n,'facilities_with_recorded_beds':int(known.sum()),
                        'facilities_missing_beds':int((~known).sum()),'recorded_beds':beds,
                        'beds_per_1000_population':beds/int(r.population_2024)*1000,
                        'facility_ids':';'.join(map(str,sorted(ids)))})
long=pd.DataFrame(records)
wide=long.pivot(index=['GEOID','county','population_2024'],columns='distance_km',values=['open_facilities','facilities_with_recorded_beds','facilities_missing_beds','recorded_beds','beds_per_1000_population','facility_ids'])
wide.columns=[f'{col}_{int(t)}km' for col,t in wide.columns]
wide=wide.reset_index().sort_values('GEOID')
wide['beds_delta_10km_vs_20km']=wide['recorded_beds_10km']-wide['recorded_beds_20km']
wide['rate_delta_10km_vs_20km']=wide['beds_per_1000_population_10km']-wide['beds_per_1000_population_20km']
wide['rate_pct_change_10km_vs_20km']=np.where(wide['beds_per_1000_population_20km']!=0,100*wide['rate_delta_10km_vs_20km']/wide['beds_per_1000_population_20km'],np.nan)
wide.to_csv(out/'county_service_accounts.csv',index=False)
# statewide reconciliation table. The county union deduplicates any facility assigned to >= one AZ county.
recon=[]
state_pop=int(az.population_2024.sum())
for t in thresholds:
    union=set().union(*county_sets[t].values())
    assigned=sum(len(x) for x in county_sets[t].values())
    selected=open_g[open_g.hospital_id.astype(int).isin(union)]
    beds_known=float(selected.beds_num.sum(min_count=1))
    missing=int(selected.beds_num.isna().sum())
    azfac=selected[selected.state.astype('string').str.upper().eq('AZ')]
    outfac=selected[~selected.state.astype('string').str.upper().eq('AZ')]
    # Counts/recorded beds of every OPEN Arizona-located facility (county accounts include all such facilities if point lies inside county polygons)
    az_all=open_g[open_g.state.astype('string').str.upper().eq('AZ')]
    recon.extend([
      {'distance_km':t,'measure':'Sum of county account facility assignments','value':assigned,'units':'facility-assignments','interpretation':'Counts the same facility once for every county account it serves; not unique.'},
      {'distance_km':t,'measure':'Sum of county-account recorded beds','value':float(sum(long[(long.distance_km==t)].recorded_beds)),'units':'bed-assignments','interpretation':'Beds repeated in each county account; not a statewide bed total.'},
      {'distance_km':t,'measure':'Unique OPEN facilities in union of county accounts','value':len(union),'units':'facilities','interpretation':'Each hospital_id counted once across all Arizona county accounts.'},
      {'distance_km':t,'measure':'Unique-union recorded beds','value':beds_known,'units':'beds','interpretation':'Each matched hospital_id counted once; missing bed records contribute no recorded beds.'},
      {'distance_km':t,'measure':'Unique-union facilities with missing beds','value':missing,'units':'facilities','interpretation':'OPEN union facilities with no recorded bed value.'},
      {'distance_km':t,'measure':'Unique union Arizona-located OPEN facilities','value':len(azfac),'units':'facilities','interpretation':'State field AZ; deduplicated union; includes county and qualifying border facilities.'},
      {'distance_km':t,'measure':'Unique union Arizona-located recorded beds','value':float(azfac.beds_num.sum()),'units':'beds','interpretation':'Deduplicated Arizona-located facilities represented in county accounts.'},
      {'distance_km':t,'measure':'Unique union non-Arizona OPEN facilities','value':len(outfac),'units':'facilities','interpretation':'Nearby cross-border facilities assigned to one or more Arizona counties.'},
      {'distance_km':t,'measure':'Unique union non-Arizona recorded beds','value':float(outfac.beds_num.sum()),'units':'beds','interpretation':'Recorded beds of nearby out-of-state facilities; included in county accounts.'},
      {'distance_km':t,'measure':'Arizona-located OPEN facilities (full state inventory in input)','value':len(az_all),'units':'facilities','interpretation':'All OPEN AZ state-tagged records, irrespective of county-boundary matching.'},
      {'distance_km':t,'measure':'Arizona-located recorded beds (full state inventory in input)','value':float(az_all.beds_num.sum()),'units':'beds','interpretation':'Deduplicated in-state inventory; missing beds omitted from recorded sum.'},
      {'distance_km':t,'measure':'Arizona-located recorded beds per 1,000 residents','value':float(az_all.beds_num.sum())/state_pop*1000,'units':'beds per 1,000 residents','interpretation':'Candidate statewide rate using Arizona-located OPEN records only and 2024 population; not a sum of county rates.'},
      {'distance_km':t,'measure':'Unique county-union recorded beds per 1,000 Arizona residents','value':beds_known/state_pop*1000,'units':'beds per 1,000 residents','interpretation':'Cross-border buffer-union indicator; not an Arizona-located statewide supply rate.'},
      {'distance_km':t,'measure':'Arizona population denominator','value':state_pop,'units':'residents','interpretation':'Sum of county_population.csv population_2024 for Arizona.'},
    ])
recon=pd.DataFrame(recon)
recon.to_csv(out/'statewide_reconciliation.csv',index=False)
# Validation and concise results
print('workspace',out)
print('county rows',len(wide),'population',state_pop)
print(wide[['county','open_facilities_20km','recorded_beds_20km','beds_per_1000_population_20km','open_facilities_10km','recorded_beds_10km','beds_per_1000_population_10km','rate_pct_change_10km_vs_20km']].to_string(index=False))
print('recon key')
print(recon[recon.measure.isin(['Sum of county-account recorded beds','Unique-union recorded beds','Arizona-located recorded beds (full state inventory in input)','Arizona-located recorded beds per 1,000 residents','Unique-union facilities in union of county accounts'])].to_string(index=False))
