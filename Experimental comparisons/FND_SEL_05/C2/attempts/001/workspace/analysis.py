#!/usr/bin/env python3
"""King County tract hospital proximity / recorded-bed screening.
Inputs are read-only; outputs go to AGENT_WORKSPACE (or --output-dir).
Distances are planar straight-line distances in EPSG:32610, not travel times.
"""
from pathlib import Path
import argparse, os
import numpy as np
import pandas as pd
import geopandas as gpd


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--data-dir', default=os.environ.get('AGENT_DATA_DIR'))
    ap.add_argument('--output-dir', default=os.environ.get('AGENT_WORKSPACE', '.'))
    args=ap.parse_args()
    if not args.data_dir: raise SystemExit('Set AGENT_DATA_DIR or --data-dir')
    data=Path(args.data_dir); out=Path(args.output_dir); out.mkdir(parents=True,exist_ok=True)
    tr=gpd.read_file(data/'tracts_wa.gpkg')
    # Preserve identifiers as text; King County FIPS 033 in Washington (state 53).
    tr['GEOID']=tr['GEOID'].astype(str).str.zfill(11)
    tr=tr[(tr['STATEFP'].astype(str).str.zfill(2)=='53') &
          (tr['COUNTYFP'].astype(str).str.zfill(3)=='033')].copy()
    if tr['GEOID'].duplicated().any(): raise ValueError('Duplicate King tract GEOID')
    tr=tr.to_crs('EPSG:32610')
    # Interior representative point avoids point falling outside a tract; it is
    # not population-weighted and is only an origin proxy.
    origins=tr.geometry.representative_point()

    pop=pd.read_csv(data/'acs_wa.csv',dtype={'GEOID':str})
    pop['GEOID']=pop['GEOID'].str.zfill(11)
    if pop['GEOID'].duplicated().any(): raise ValueError('Duplicate ACS GEOID')
    pop=pop[['GEOID','total_population_est']]
    base=tr[['GEOID','NAME','NAMELSAD']].merge(pop,on='GEOID',how='left',validate='one_to_one')
    if base['total_population_est'].isna().any(): raise ValueError('Missing population for King tract')

    hosp=pd.read_csv(data/'hospitals.csv')
    # Include all OPEN records from the supplied file to avoid county-edge
    # truncation; do not discard neighboring WA counties. King proximity in
    # practice is based on supplied WA records.
    h=hosp[hosp['status'].astype(str).str.upper().eq('OPEN')].copy()
    h=h.dropna(subset=['latitude','longitude'])
    hp=gpd.GeoDataFrame(h,geometry=gpd.points_from_xy(h.longitude,h.latitude),crs='EPSG:4326').to_crs(tr.crs)
    if hp['hospital_id'].duplicated().any(): raise ValueError('Duplicate open hospital_id')
    # Explicit all-origin x all-facility distance matrix, unique facilities.
    d=np.array([[p.distance(q) for q in hp.geometry] for p in origins],dtype=float)
    if d.shape != (len(tr),len(hp)): raise ValueError('Distance matrix dimension mismatch')
    ix=np.argmin(d,axis=1)
    res=base.copy()
    res['nearest_open_hospital_id']=hp.iloc[ix]['hospital_id'].to_numpy()
    res['nearest_open_hospital_type']=hp.iloc[ix]['type'].fillna('').to_numpy()
    res['nearest_open_distance_km']=d[np.arange(len(tr)),ix]/1000
    beds=hp['beds'].to_numpy(dtype=float)
    types=hp['type'].fillna('').astype(str).str.upper().to_numpy()
    popv=res['total_population_est'].to_numpy(dtype=float)
    for km in (5,10,15):
        within=d <= km*1000
        res[f'open_facilities_{km}km']=within.sum(axis=1)
        known=within & np.isfinite(beds)[None,:]
        unknown=within & ~np.isfinite(beds)[None,:]
        knownbeds=np.where(known,beds[None,:],0).sum(axis=1)
        has_known=known.sum(axis=1)>0
        res[f'known_beds_{km}km']=np.where(has_known,knownbeds,np.nan)
        res[f'facilities_unknown_beds_{km}km']=unknown.sum(axis=1)
        res[f'known_bed_facility_share_{km}km']=np.divide(known.sum(axis=1),within.sum(axis=1),out=np.full(len(tr),np.nan),where=within.sum(axis=1)>0)
        # NA where there is no nearby bed report: unknown is not zero.
        res[f'known_beds_per_1000_pop_{km}km']=np.divide(knownbeds*1000,popv,out=np.full(len(tr),np.nan),where=(popv>0)&has_known)
        acute=within & (types=='GENERAL ACUTE CARE')[None,:]
        res[f'open_general_acute_facilities_{km}km']=acute.sum(axis=1)
        acute_known=acute & np.isfinite(beds)[None,:]
        acute_beds=np.where(acute_known,beds[None,:],0).sum(axis=1)
        res[f'known_general_acute_beds_{km}km']=np.where(acute_known.sum(axis=1)>0,acute_beds,np.nan)
        res[f'unknown_bed_general_acute_facilities_{km}km']=(acute & ~np.isfinite(beds)[None,:]).sum(axis=1)
    # Relative ranking among King tracts with a computable 10-km indicator.
    # Percentile 0 is low; missing values are not ranked as zero.
    metric='known_beds_per_1000_pop_10km'
    res['known_beds_per_1000_pop_10km_pctile_king']=res[metric].rank(method='average',pct=True)*100
    # Audit-friendly geometry and population fields; no joins on spatial overlaps.
    res['population_estimate']=res.pop('total_population_est')
    res['origin_method']='tract representative point; unweighted proxy'
    res.to_csv(out/'results.csv',index=False,na_rep='')
    # concise diagnostics and reproducibility checks
    print(f'King tracts={len(tr)}; population matched={res.population_estimate.notna().sum()}; open facilities used={len(hp)}')
    print(f'WA OPEN facilities={sum(h.state.eq("WA"))}; WA open null beds={int(h.loc[h.state.eq("WA"),"beds"].isna().sum())}; WA coordinate duplicates={int(h.loc[h.state.eq("WA"),["latitude","longitude"]].duplicated().sum())}')
    for km in (5,10,15):
        s=res[f'open_facilities_{km}km']
        print(f'{km}km: tracts with >=1={int((s>0).sum())}; none={int((s==0).sum())}; min/max count={int(s.min())}/{int(s.max())}')
    print(f'10km known beds/pop valid={int(res.known_beds_per_1000_pop_10km.notna().sum())}; unknown-bed nearby facilities in {int((res.facilities_unknown_beds_10km>0).sum())} tracts')

if __name__=='__main__': main()
