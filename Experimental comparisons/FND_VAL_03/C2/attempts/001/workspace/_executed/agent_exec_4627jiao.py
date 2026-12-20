import os, json, math
from pathlib import Path
import pandas as pd, numpy as np
from shapely.geometry import shape, Point
from shapely.ops import transform
from pyproj import Transformer

base=Path(os.environ['AGENT_DATA_DIR']); out=Path(os.environ['AGENT_WORKSPACE']); out.mkdir(parents=True,exist_ok=True)
h=pd.read_csv(base/'hospitals.csv')
pop=pd.read_csv(base/'county_population.csv')
gj=json.loads((base/'counties.geojson').read_text())
# Arizona counties from population file, link by five-digit GEOID to county feature.
azpop=pop[pop.state_name.eq('Arizona')].copy()
features={f['properties']['GEOID']:f for f in gj['features']}
# CRS84 lon/lat -> UTM 12N, a suitable local projected CRS for Arizona distances
proj=Transformer.from_crs('EPSG:4326','EPSG:32612',always_xy=True).transform
counties=[]
for _,r in azpop.iterrows():
    geoid=f"{int(r.GEOID):05d}"
    feat=features[geoid]
    geom=transform(proj,shape(feat['geometry']))
    counties.append({'geoid':geoid,'fips':int(r.GEOID),'name':r.county_name.replace(' County',''),'pop':int(r.population_2024),'geom':geom,'geom_valid':geom.is_valid})
# Facility eligibility: recorded status OPEN, across all supplied states; no type restriction requested.
open_h=h[h.status.eq('OPEN')].copy()
# Guard coordinate/bed integrity and transform all supplied OPEN facilities.
coord_ok=open_h.latitude.notna() & open_h.longitude.notna() & open_h.latitude.between(-90,90) & open_h.longitude.between(-180,180)
open_h=open_h[coord_ok].copy()
open_h['beds_valid']=open_h.beds.notna() & np.isfinite(open_h.beds) & open_h.beds.ge(0)
pts=[]
for row in open_h.itertuples():
    x,y=proj(float(row.longitude),float(row.latitude))
    pts.append(Point(x,y))
open_h['xgeom']=pts
# Distances to polygon (0 for facilities inside, Euclidean projected distance outside)
rows=[]
for c in counties:
    dists=np.array([c['geom'].distance(p) for p in pts])
    for i, d in enumerate(dists):
        if d <= 20000:
            row=open_h.iloc[i]
            rows.append({'fips':c['fips'],'geoid':c['geoid'],'county_name':c['name'],'hospital_id':int(row.hospital_id),
                         'facility_state':str(row.state),'facility_county':str(row.county),'distance_m':float(d),
                         'beds':float(row.beds) if pd.notna(row.beds) else np.nan,'beds_valid':bool(row.beds_valid)})
accounts=pd.DataFrame(rows)
# For each threshold summarize each county; preserve facility count vs bed completeness.
summary={}
for km in [20,10]:
    s=[]
    for c in counties:
        sub=accounts[(accounts.fips==c['fips']) & (accounts.distance_m<=km*1000+1e-7)]
        b=sub.loc[sub.beds_valid,'beds'].sum()
        n=len(sub); known=int(sub.beds_valid.sum()); miss=n-known
        s.append({'county_fips':c['fips'],'county_name':c['name'],'population_2024':c['pop'],
                  f'open_facilities_{km}km':n, f'facilities_with_reported_beds_{km}km':known,
                  f'facilities_missing_beds_{km}km':miss, f'recorded_beds_{km}km':b,
                  f'beds_per_1000_{km}km':b/c['pop']*1000})
    summary[km]=pd.DataFrame(s)
county=summary[20].merge(summary[10],on=['county_fips','county_name','population_2024'])
county['beds_change_20km_vs_10km']=county.recorded_beds_20km-county.recorded_beds_10km
county['beds_per_1000_change_20km_vs_10km']=county.beds_per_1000_20km-county.beds_per_1000_10km
county['facility_count_change_20km_vs_10km']=county.open_facilities_20km-county.open_facilities_10km
county=county.sort_values('county_fips')
county.to_csv(out/'county_service_accounts.csv',index=False,float_format='%.6f')

# Reconciliation at state aggregate, computing individual unique facility sets for each scenario.
recon=[]
statepop=int(azpop.population_2024.sum())
for km in [20,10]:
    # account rows are 20km superset; reduce to target distance
    aa=accounts[accounts.distance_m<=km*1000+1e-7].copy()
    # Ensure distinct hospital_id (source audit confirms globally unique); assess state-of-record not inferred county.
    perid=aa.sort_values('distance_m').drop_duplicates('hospital_id')
    unique_beds=perid.loc[perid.beds_valid,'beds'].sum()
    account_beds=aa.loc[aa.beds_valid,'beds'].sum()
    account_fac=len(aa)
    unique_fac=len(perid)
    azloc=perid[perid.facility_state.eq('AZ')]
    azloc_beds=azloc.loc[azloc.beds_valid,'beds'].sum()
    outside=perid[~perid.facility_state.eq('AZ')]
    outside_beds=outside.loc[outside.beds_valid,'beds'].sum()
    missing_unique=int((~perid.beds_valid).sum())
    csum=summary[km]
    rate_sum=csum[f'beds_per_1000_{km}km'].sum()
    recon.extend([
       {'distance_km':km,'metric':'Arizona county population (2024)','value':statepop,'unit':'people','interpretation':'Sum of 15 Arizona county denominators; counted once.'},
       {'distance_km':km,'metric':'County-account facility appearances (OPEN)','value':account_fac,'unit':'facility-county appearances','interpretation':'A facility appearing in multiple county accounts is counted repeatedly.'},
       {'distance_km':km,'metric':'Unique OPEN facilities in union of county buffers','value':unique_fac,'unit':'facilities','interpretation':'Distinct hospital_id values in any county account; includes nearby facilities outside Arizona.'},
       {'distance_km':km,'metric':'Facility appearances beyond one per unique facility','value':account_fac-unique_fac,'unit':'extra appearances','interpretation':'Overlap / duplication in summed county accounts.'},
       {'distance_km':km,'metric':'County-account recorded beds, summed','value':account_beds,'unit':'beds','interpretation':'Duplicates beds when a facility appears in multiple counties; excludes missing bed records.'},
       {'distance_km':km,'metric':'Unique recorded beds in union of county buffers','value':unique_beds,'unit':'beds','interpretation':'Each facility counted once; includes non-Arizona facilities near Arizona counties and is not an Arizona-located bed stock.'},
       {'distance_km':km,'metric':'Unique OPEN facilities located in Arizona within union','value':len(azloc),'unit':'facilities','interpretation':'Deduplicated Arizona-state facility records represented in county accounts.'},
       {'distance_km':km,'metric':'Unique recorded beds at Arizona-located facilities','value':azloc_beds,'unit':'beds','interpretation':'Deduplicated recorded beds with facility state AZ; not utilization or capacity-adjusted access.'},
       {'distance_km':km,'metric':'Unique recorded beds at non-Arizona facilities in union','value':outside_beds,'unit':'beds','interpretation':'Nearby cross-border supply included in county accounts, not Arizona-located beds.'},
       {'distance_km':km,'metric':'Unique facilities with missing/invalid bed count','value':missing_unique,'unit':'facilities','interpretation':'OPEN facilities counted, but bed total/rate omits these facilities.'},
       {'distance_km':km,'metric':'Sum of county bed rates','value':rate_sum,'unit':'beds per 1,000 summed across counties (non-additive)','interpretation':'Not a valid statewide rate: county rates have distinct denominators and overlapping facility supply.'},
       {'distance_km':km,'metric':'Summed county-account beds / Arizona population','value':account_beds/statepop*1000,'unit':'beds per 1,000 residents (overlap-inflated proxy)','interpretation':'Not a valid statewide rate because the numerator double-counts facilities and includes nearby out-of-state beds.'},
       {'distance_km':km,'metric':'Unique union recorded beds / Arizona population','value':unique_beds/statepop*1000,'unit':'unique union beds per 1,000 AZ residents (qualified regional proxy)','interpretation':'Deduplicated, but includes nearby non-AZ facilities; not a pure statewide inventory rate.'},
       {'distance_km':km,'metric':'Arizona-located unique recorded beds / Arizona population','value':azloc_beds/statepop*1000,'unit':'AZ-located recorded beds per 1,000 AZ residents','interpretation':'Valid arithmetic aggregation of recorded, OPEN, AZ-located beds / summed AZ population; facility inventory completeness and bed-missingness limit interpretation.'},
    ])
pd.DataFrame(recon).to_csv(out/'statewide_reconciliation.csv',index=False,float_format='%.6f')

# Audit data and validation metadata.
print('AZ counties',len(counties),'valid geometries',sum(c['geom_valid'] for c in counties),'pop',statepop)
print('input facilities',len(h),'unique ids',h.hospital_id.nunique(),'open',len(h[h.status.eq('OPEN')]),'open valid coords',len(open_h),'bad open coords',len(h[h.status.eq('OPEN')])-len(open_h))
print('OPEN state counts AZ',len(h[(h.state=='AZ')&(h.status=='OPEN')]),'all statuses AZ',len(h[h.state=='AZ']))
print('beds validation open missing',int(open_h.beds.isna().sum()),'negative',int((open_h.beds<0).sum()))
print('county rows',len(county),'20km account sum beds',county.recorded_beds_20km.sum(),'10km',county.recorded_beds_10km.sum())
print('20km facilities range/count',county.open_facilities_20km.min(),county.open_facilities_20km.max(), 'zero counties',int((county.open_facilities_20km==0).sum()))
print('10km vs20 change county rows',int((county.beds_change_20km_vs_10km!=0).sum()))
print('artifacts',[(x.name,x.stat().st_size) for x in out.glob('*.csv')])