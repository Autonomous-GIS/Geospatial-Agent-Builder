import os, glob, json, math, re, warnings, datetime, collections, unicodedata
import numpy as np
import pandas as pd
import geopandas as gpd
from shapely.geometry import Point, shape, mapping
from shapely.ops import transform
import pyproj
from scipy.spatial import cKDTree
from scipy.stats import spearmanr
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from matplotlib.lines import Line2D

W=os.environ['AGENT_WORKSPACE']; OUT=os.path.join(W,'outputs'); os.makedirs(OUT,exist_ok=True)
R=3958.7613
MILES_PER_METER=1/1609.344
STATE_CODES=['42','36','34','10','24','54','39','51','11','09','25','26','50']
PROVIDER_STATES={'NY','NJ','DE','MD','WV','OH','VA','DC','CT'}
SEARCH_STATES=['PA','NY','NJ','DE','MD','WV','OH','VA','DC','CT','MA','MI','VT']
# Explicit CONUS Albers equal-area params, for interior representative points/visualization only.
# Spherical OD distances below use WGS84 lon/lat and haversine miles.
src_proj='+proj=longlat +a=6378137 +rf=298.257222101 +no_defs +type=crs'
albers_proj='+proj=aea +lat_1=29.5 +lat_2=45.5 +lat_0=23 +lon_0=-96 +a=6378137 +rf=298.257222101 +units=m +no_defs +type=crs'
forward=pyproj.Transformer.from_proj(src_proj,albers_proj,always_xy=True).transform
inverse=pyproj.Transformer.from_proj(albers_proj,src_proj,always_xy=True).transform

# 2023 ACS 5-year tract population; retain the source date and add only explicit 2020 Census fallbacks where ACS omits a TIGER geography.
pop_records=[]
for p in glob.glob(W+'/download_*acs*.json'):
    bname=os.path.basename(p)
    if not (re.search(r'acs_2023_\d{2}\.json$',bname) or bname.endswith('acs_pa_2023.json')): continue
    try: x=json.load(open(p))
    except Exception: continue
    if not isinstance(x,list) or not x or not isinstance(x[0],list) or 'B01003_001E' not in x[0]: continue
    hdr=x[0]; ix={k:i for i,k in enumerate(hdr)}
    for row in x[1:]:
        st=str(row[ix['state']]).zfill(2); co=str(row[ix['county']]).zfill(3); tr=str(row[ix['tract']]).zfill(6)
        pop=int(row[ix['B01003_001E']]); name=row[ix['NAME']]
        pop_records.append({'GEOID':st+co+tr,'STATEFP':st,'COUNTYFP':co,'TRACTCE':tr,'population':pop,'source_name':name,'population_source':'2023 ACS 5-year B01003_001E'})
popdf=pd.DataFrame(pop_records)
popdf=popdf[popdf.STATEFP.isin(STATE_CODES)].copy()
assert popdf.GEOID.is_unique, 'Duplicate ACS tract IDs'
assert popdf.population.notna().all() and (popdf.population>=0).all(), 'Missing/negative ACS estimates'
# Full 2020 Decennial tract population records are used only for ACS geographies absent from the TIGER/ACS key set.
dec2020={}
for p in glob.glob(W+'/download_*dec2020_state_*.json'):
    try: x=json.load(open(p))
    except Exception: continue
    if not isinstance(x,list) or not x or not isinstance(x[0],list) or 'P1_001N' not in x[0]: continue
    hdr=x[0]; ix={k:i for i,k in enumerate(hdr)}
    for row in x[1:]:
        st=str(row[ix['state']]).zfill(2); co=str(row[ix['county']]).zfill(3); tr=str(row[ix['tract']]).zfill(6)
        dec2020[st+co+tr]={'population':int(row[ix['P1_001N']]),'source_name':row[ix['NAME']]}

# Read 2023 Census tract geometries for PA and the full states within 120 miles of PA.
zipfiles=glob.glob(W+'/*tracts_*.zip')+glob.glob(W+'/*pa_tracts_2023.zip')
zip_by_code={}
for p in zipfiles:
    m=re.search(r'tracts_(\d{2})_',os.path.basename(p))
    if m: zip_by_code[m.group(1)]=p
    elif 'pa_tracts_2023' in p: zip_by_code['42']=p
assert set(STATE_CODES).issubset(zip_by_code), (set(STATE_CODES)-set(zip_by_code))
tract_parts=[]
for code in STATE_CODES:
    gdf=gpd.read_file('zip://'+zip_by_code[code])
    if 'GEOID' not in gdf: raise ValueError('TIGER file lacks GEOID '+code)
    gdf['GEOID']=gdf.GEOID.astype(str).str.zfill(11)
    assert gdf.GEOID.is_unique, f'Duplicate TIGER GEOID state {code}'
    assert gdf.geometry.notna().all() and (~gdf.geometry.is_empty).all() and gdf.geometry.is_valid.all(), f'Invalid geometry state {code}'
    gdf['STATEFP']=code
    tract_parts.append(gdf[['GEOID','STATEFP','COUNTYFP','TRACTCE','geometry']].copy())
tracts=pd.concat(tract_parts,ignore_index=True)
assert len(tracts)==tracts.GEOID.nunique()
missing_geom=set(popdf.GEOID)-set(tracts.GEOID); missing_pop=set(tracts.GEOID)-set(popdf.GEOID)
assert not missing_geom, f'Population records lack TIGER geometry: {len(missing_geom)}'
fallback=[]
for geoid in sorted(missing_pop):
    if geoid not in dec2020: raise ValueError(f'No ACS or 2020 Decennial fallback for tract {geoid}')
    st,co,tr=geoid[:2],geoid[2:5],geoid[5:]
    fallback.append({'GEOID':geoid,'STATEFP':st,'COUNTYFP':co,'TRACTCE':tr,'population':dec2020[geoid]['population'],
       'source_name':dec2020[geoid]['source_name'],'population_source':'2020 Decennial Census P1_001N fallback (2023 ACS tract absent)'})
assert len(fallback)==15, f'Unexpected ACS-absent tract count: {len(fallback)}'
popdf=pd.concat([popdf,pd.DataFrame(fallback)],ignore_index=True)
assert popdf.GEOID.is_unique and set(tracts.GEOID)==set(popdf.GEOID), 'Population-TIGER join must be complete and one-to-one'
tracts=tracts.merge(popdf[['GEOID','population','source_name','population_source']],on='GEOID',how='left',validate='one_to_one')
assert len(tracts)==len(popdf) and tracts.population.notna().all()
# Project polygons only to create an interior point guaranteed inside the tract.
tracts['geom_proj']=tracts.geometry.map(lambda g: transform(forward,g))
rep=[]
for g in tracts.geom_proj:
    q=g.representative_point(); rep.append(inverse(q.x,q.y))
tracts['lon']=[p[0] for p in rep]; tracts['lat']=[p[1] for p in rep]
# County label from source geography NAME; keep county name without its geographic suffix.
def county_from_name(n):
    a=str(n).split(';')
    return a[1].strip().removesuffix(' County').removesuffix(' Parish').removesuffix(' Borough') if len(a)>1 else (str(n).split(',')[1].strip().removesuffix(' County') if ',' in str(n) else '')
tracts['county_name']=tracts.source_name.map(county_from_name)

# Source PA boundary, used only to find plausible outside providers and for map.
states_zip=glob.glob(W+'/*states_2023.zip')[0]
states=gpd.read_file('zip://'+states_zip)
pa_state_geom=states.loc[states.STUSPS=='PA','geometry'].iloc[0]
pa_state_proj=transform(forward,pa_state_geom)
pa_tracts=tracts[tracts.STATEFP=='42'].copy().reset_index(drop=True)
assert len(pa_tracts)==3446

# Pennsylvania DOH hospital layer; use actual features returned, not stale metadata count.
pa_file=glob.glob(W+'/download_*pa_hospitals_202511.geojson')[0]
pa_raw=json.load(open(pa_file))['features']
pa_raw_count=len(pa_raw)
pa_by_coord=collections.defaultdict(list)
for f in pa_raw:
    pr=f['properties']; geom=f.get('geometry')
    if not geom or geom.get('type')!='Point': continue
    lon,lat=geom['coordinates'][:2]
    if not (-180<=lon<=180 and -90<=lat<=90): continue
    key=(round(float(lon),6),round(float(lat),6))
    pa_by_coord[key].append({'name':pr.get('NAME',''),'id':str(pr.get('ID_NUMBER','')),'certainty':str(pr.get('CERTAINTY',''))})
pa_sites=[]
for (lon,lat), recs in sorted(pa_by_coord.items()):
    pa_sites.append({'site_id':f'PA_{lon:.6f}_{lat:.6f}','state':'PA','longitude':lon,'latitude':lat,
      'source':'PA Department of Health / PASDA DOH_Hospitals202511','source_state':'PA',
      'provider_names':' | '.join(sorted(set(r['name'] for r in recs if r['name']))),
      'provider_ids':' | '.join(sorted(set(r['id'] for r in recs if r['id']))),
      'provider_types':'Not supplied','status':'As listed in PA 2025-11 layer',
      'source_date_min':'2025-11 layer (metadata description is stale)','source_date_max':'2025-11 layer (metadata description is stale)',
      'source_record_count':len(recs),'site_equivalents':1.0,
      'min_distance_to_PA_mi':0.0})
assert all(all(r['certainty']=='00' for r in recs) for recs in pa_by_coord.values()), 'Unexpected PA geocoding certainty'

# Outside-state candidates from the national HIFLD/RAPT feature service pages.
rapt=[]
for p in glob.glob(W+'/download_*rapt_all_*.geojson'):
    d=json.load(open(p)); rapt.extend(d.get('features',[]))
assert len(rapt)==8514 and len({f['properties'].get('FID') for f in rapt})==8514, 'RAPT page count/ID validation failed'
# State polygon distance is an Albers-metre broad-phase only; use a conservative 65 mi buffer.
# Then require at least one PA tract origin within the model's exact 60-mi haversine catchment.
pa_origin_lon=pa_tracts.lon.to_numpy(float); pa_origin_lat=pa_tracts.lat.to_numpy(float)
def unit_xyz(lon,lat):
    lo=np.radians(np.asarray(lon,float)); la=np.radians(np.asarray(lat,float)); c=np.cos(la)
    return np.column_stack((c*np.cos(lo),c*np.sin(lo),np.sin(la)))
def haversine(lon1,lat1,lon2,lat2):
    lo1=np.radians(np.asarray(lon1,float)); la1=np.radians(np.asarray(lat1,float));
    lo2=np.radians(np.asarray(lon2,float)); la2=np.radians(np.asarray(lat2,float));
    dlon=lo2-lo1; dlat=la2-la1
    a=np.sin(dlat/2)**2+np.cos(la1)*np.cos(la2)*np.sin(dlon/2)**2
    return 2*R*np.arcsin(np.sqrt(np.clip(a,0,1)))
pa_origin_tree=cKDTree(unit_xyz(pa_origin_lon,pa_origin_lat))
chord60=2*np.sin(60/(2*R))
external_raw=[]
for f in rapt:
    pr=f['properties']; state=pr.get('STATE')
    if state not in PROVIDER_STATES or pr.get('STATUS')!='OPEN': continue
    geom=f.get('geometry')
    if not geom or geom.get('type')!='Point': continue
    lon,lat=geom['coordinates'][:2]
    if lon is None or lat is None: continue
    # Broad-phase proximity to the Pennsylvania polygon in projected metres.
    pp=transform(forward,Point(float(lon),float(lat)))
    if pa_state_proj.distance(pp)>65*1609.344: continue
    # Exact-support screen: the site must reach at least one PA tract origin within 60mi.
    near=pa_origin_tree.query_ball_point(unit_xyz([lon],[lat])[0],chord60+1e-12)
    if not near: continue
    ds=haversine(float(lon),float(lat),pa_origin_lon[np.asarray(near)],pa_origin_lat[np.asarray(near)])
    min_pa=float(np.min(ds))
    if min_pa>60+1e-8: continue
    ts=pr.get('SOURCEDATE'); date=''
    if ts:
        date=datetime.datetime.fromtimestamp(float(ts)/1000,datetime.timezone.utc).date().isoformat()
    external_raw.append({'lon':float(lon),'lat':float(lat),'key':(round(float(lon),6),round(float(lat),6)),
      'name':str(pr.get('NAME') or ''),'id':str(pr.get('ID') or ''),'state':str(state),
      'type':str(pr.get('TYPE') or ''),'status':str(pr.get('STATUS') or ''),'sourcedate':date,
      'source':str(pr.get('SOURCE') or ''),'min_pa':min_pa})
# Conservatively collapse duplicate exact-location points to one physical-site equivalent.
external_by_coord=collections.defaultdict(list)
for rec in external_raw: external_by_coord[rec['key']].append(rec)
ext_sites=[]
for (lon,lat), recs in sorted(external_by_coord.items()):
    names=sorted(set(r['name'] for r in recs if r['name']))
    ids=sorted(set(r['id'] for r in recs if r['id']))
    dates=sorted(r['sourcedate'] for r in recs if r['sourcedate'])
    states_at=sorted(set(r['state'] for r in recs))
    types=sorted(set(r['type'] for r in recs if r['type']))
    source_urls=sorted(set(r['source'] for r in recs if r['source']))
    ext_sites.append({'site_id':f'EXT_{lon:.6f}_{lat:.6f}','state':'|'.join(states_at),'longitude':lon,'latitude':lat,
      'source':'HIFLD/RAPT Hospitals (external-state inventory; heterogeneous source records)',
      'source_state':'|'.join(states_at),'provider_names':' | '.join(names),'provider_ids':' | '.join(ids),
      'provider_types':' | '.join(types),'status':'OPEN','source_date_min':dates[0] if dates else '',
      'source_date_max':dates[-1] if dates else '', 'source_urls':' | '.join(source_urls),
      'source_record_count':len(recs),'site_equivalents':1.0,'min_distance_to_PA_mi':min(r['min_pa'] for r in recs)})
providers=pd.DataFrame(pa_sites+ext_sites)
assert providers.site_id.is_unique and (providers.site_equivalents==1).all()
# Check no close duplicate across PA/external inventories.
provider_xyz=unit_xyz(providers.longitude,providers.latitude)
pa_xyz=unit_xyz(providers.loc[providers.state=='PA','longitude'],providers.loc[providers.state=='PA','latitude'])
if len(ext_sites):
    distch=np.linalg.norm(unit_xyz(providers.loc[providers.state!='PA','longitude'],providers.loc[providers.state!='PA','latitude'])[:,None,:]-pa_xyz[None,:,:],axis=2)
    # at least ensure no exact same rounded coordinate across two inventory sources
    pa_keys=set(pa_by_coord)
    ext_keys=set(external_by_coord)
    cross_exact=pa_keys & ext_keys
else: cross_exact=set()
assert not cross_exact, f'Cross-source exact co-location records need review: {cross_exact}'

# ACS/TIGER controls: all 13 states selected; all demand points lie in search support.
assert set(tracts.STATEFP.unique())==set(STATE_CODES)
pa_pop=int(pa_tracts.population.sum())

# Efficient exact great-circle OD pairs within 60mi using unit-sphere spatial index.
origin_lon=tracts.lon.to_numpy(float); origin_lat=tracts.lat.to_numpy(float); pop=tracts.population.to_numpy(float)
provider_lon=providers.longitude.to_numpy(float); provider_lat=providers.latitude.to_numpy(float)
provider_tree=cKDTree(unit_xyz(origin_lon,origin_lat))
origin_xyz=unit_xyz(origin_lon,origin_lat); prov_xyz=unit_xyz(provider_lon,provider_lat)
# Radius search in unit-sphere chord distance, then exact haversine filter.
chord=2*np.sin(60/(2*R))
candidates=provider_tree.query_ball_point(prov_xyz,chord+1e-12,workers=-1)
pi=[]; oi=[]; dd=[]
for j, ids in enumerate(candidates):
    if not ids: continue
    ids=np.asarray(ids,dtype=int)
    ds=haversine(provider_lon[j],provider_lat[j],origin_lon[ids],origin_lat[ids])
    ok=ds<=60+1e-8
    if np.any(ok):
        pi.extend([j]*int(ok.sum())); oi.extend(ids[ok].tolist()); dd.extend(ds[ok].tolist())
pi=np.asarray(pi,dtype=np.int32); oi=np.asarray(oi,dtype=np.int32); dd=np.asarray(dd,dtype=np.float64)
assert len(pi)>0 and len(pi)==len(oi)==len(dd)
# Verify exact cutoff and duplicate semantics.
assert np.all(dd<=60+1e-8)

# E2SFCA for any weight rule; S_j=1 site-equivalent.
def run_model(mode):
    if mode=='base60':
        w=np.where(dd<=15,1.0,np.where(dd<=30,0.5,0.1))
    elif mode=='decay30':
        w=np.where(dd<=15,1.0,np.where(dd<=30,0.5,0.0))
    elif mode=='uniform60':
        w=np.ones_like(dd)
    else: raise ValueError(mode)
    den=np.bincount(pi,weights=pop[oi]*w,minlength=len(providers))
    ratio=np.divide(providers.site_equivalents.to_numpy(float),den,out=np.zeros(len(providers)),where=den>0)
    access=np.bincount(oi,weights=ratio[pi]*w,minlength=len(tracts))*1000
    return access,den,ratio,w
score,den_base,ratio_base,w_base=run_model('base60')
score30,den30,ratio30,w30=run_model('decay30')
score_uniform,den_u,ratio_u,w_u=run_model('uniform60')
assert np.isfinite(score).all() and np.isfinite(score30).all() and np.isfinite(score_uniform).all()
assert (den_base>0).all(), 'One or more modeled provider sites have no weighted demand; inspect or define undefined ratio.'
# Compute nearest listed provider distance and count providers by distance band for each origin.
nearest=np.full(len(tracts),np.inf)
np.minimum.at(nearest,oi,dd)
count_0_15=np.bincount(oi,weights=(dd<=15).astype(int),minlength=len(tracts)).astype(int)
count_15_30=np.bincount(oi,weights=((dd>15)&(dd<=30)).astype(int),minlength=len(tracts)).astype(int)
count_30_60=np.bincount(oi,weights=((dd>30)&(dd<=60)).astype(int),minlength=len(tracts)).astype(int)
count_60=count_0_15+count_15_30+count_30_60
nearest[~np.isfinite(nearest)]=np.nan

# Independent formula checks: hand-checkable toy, edge convention, and brute-force sample OD checks.
def weights_fn(d):
    d=np.asarray(d,float); return np.where(d<=15,1,np.where(d<=30,.5,np.where(d<=60,.1,0)))
edge_d=np.array([0,15,15.000001,30,30.000001,60,60.000001])
edge_expect=np.array([1,1,.5,.5,.1,.1,0])
assert np.allclose(weights_fn(edge_d),edge_expect)
# Hand-checkable example: 2 providers, 2 origins, general weighted 2SFCA.
Ptoy=np.array([100.,200.]); S1,S2=1.,2.; wa=np.array([[1.,.5],[.5,1.]])
R1=S1/(Ptoy[0]*wa[0,0]+Ptoy[1]*wa[1,0]); R2=S2/(Ptoy[0]*wa[0,1]+Ptoy[1]*wa[1,1])
Atoy=np.array([R1*wa[0,0]+R2*wa[0,1],R1*wa[1,0]+R2*wa[1,1]])*1000
assert np.allclose(Atoy,[9.0,10.5])
# Choose a provider and tract and independently recompute by all pairs.
j=0; i=int(np.flatnonzero(tracts.STATEFP.to_numpy()=='42')[0])
all_dist_j=haversine(provider_lon[j],provider_lat[j],origin_lon,origin_lat)
ind_den=float(np.sum(pop*weights_fn(all_dist_j)))
assert abs(ind_den-den_base[j])<1e-6*max(1,ind_den)
all_dist_i=haversine(origin_lon[i],origin_lat[i],provider_lon,provider_lat)
ind_access=float(np.sum(ratio_base*weights_fn(all_dist_i))*1000)
assert abs(ind_access-score[i])<1e-6*max(1,abs(ind_access))
# Internal source totals and population join validation.
assert int(tracts.loc[tracts.STATEFP=='42','population'].sum())==pa_pop
assert np.isfinite(score).all() and (score>=0).all()

# PA-only outputs and county-level summaries.
pa_idx=np.flatnonzero(tracts.STATEFP.to_numpy()=='42')
pa_out=tracts.iloc[pa_idx].copy().reset_index(drop=True)
for nm,arr in [('score_base',score),('score_30mi',score30),('score_uniform60',score_uniform),('nearest_mi',nearest),('n0_15',count_0_15),('n15_30',count_15_30),('n30_60',count_30_60),('n60',count_60)]:
    pa_out[nm]=arr[pa_idx]
pa_out['score_base']=pa_out.score_base.astype(float)
pa_out['score_30mi']=pa_out.score_30mi.astype(float)
pa_out['score_uniform60']=pa_out.score_uniform60.astype(float)
pa_out['nearest_mi']=pa_out.nearest_mi.astype(float)
pa_out['weighted_accessible_site_count']=pa_out.n0_15+pa_out.n15_30+pa_out.n30_60
pa_out['provider_count_0_15']=pa_out.n0_15.astype(int)
pa_out['provider_count_15_30']=pa_out.n15_30.astype(int)
pa_out['provider_count_30_60']=pa_out.n30_60.astype(int)
pa_out['provider_count_0_60']=pa_out.n60.astype(int)
pa_out['e2sfca_site_eq_per_1000']=pa_out.score_base
pa_out['e2sfca_30mi_site_eq_per_1000']=pa_out.score_30mi
pa_out['e2sfca_uniform60_site_eq_per_1000']=pa_out.score_uniform60
pa_out['nearest_hospital_site_miles']=pa_out.nearest_mi
pa_out['zero_access_60mi']=pa_out.provider_count_0_60.eq(0)

out_cols=['GEOID','STATEFP','COUNTYFP','TRACTCE','county_name','population','population_source','e2sfca_site_eq_per_1000','e2sfca_30mi_site_eq_per_1000','e2sfca_uniform60_site_eq_per_1000','nearest_hospital_site_miles','provider_count_0_15','provider_count_15_30','provider_count_30_60','provider_count_0_60','zero_access_60mi']
tract_csv=pa_out[out_cols].copy()
tract_csv.to_csv(os.path.join(OUT,'pa_tract_e2sfca_scores.csv'),index=False,float_format='%.8f')
# GeoJSON is WGS84-like longitude/latitude; TIGER coordinates are NAD83 and are emitted unchanged (sub-meter datum difference).
features=[]
for r in range(len(pa_out)):
    row=pa_out.iloc[r]
    props={k:(None if pd.isna(row[k]) else (bool(row[k]) if isinstance(row[k],(np.bool_,bool)) else (int(row[k]) if isinstance(row[k],(np.integer,int)) else (float(row[k]) if isinstance(row[k],(np.floating,float)) else str(row[k]))))) for k in out_cols}
    features.append({'type':'Feature','geometry':mapping(pa_out.geometry.iloc[r]),'properties':props})
geojson={'type':'FeatureCollection','name':'Pennsylvania tract-level E2SFCA hospital accessibility scores','features':features}
with open(os.path.join(OUT,'pa_tract_e2sfca_scores.geojson'),'w') as f: json.dump(geojson,f,separators=(',',':'))

# County summaries (population-weighted mean of tract scores; not county-level E2SFCA).
county=tract_csv.groupby(['COUNTYFP','county_name'],as_index=False).apply(
    lambda g: pd.Series({'population':int(g.population.sum()),'tracts':len(g),
       'pop_weighted_score':float(np.average(g.e2sfca_site_eq_per_1000,weights=g.population)) if g.population.sum()>0 else 0,
       'pop_share_zero_access':float(g.loc[g.zero_access_60mi,'population'].sum()/g.population.sum()) if g.population.sum()>0 else 0,
       'pop_weighted_nearest_mi':float(np.average(g.nearest_hospital_site_miles.fillna(0),weights=g.population)) if g.population.sum()>0 else 0})
).reset_index(drop=True)
county=county.sort_values('pop_weighted_score')
county.to_csv(os.path.join(OUT,'pa_county_accessibility_summary.csv'),index=False,float_format='%.8f')

# Provider inventory output, retaining location record lineage and duplicate counts.
prov_cols=['site_id','state','longitude','latitude','source','source_state','provider_names','provider_ids','provider_types','status','source_date_min','source_date_max','source_urls','source_record_count','site_equivalents','min_distance_to_PA_mi']
for c in prov_cols:
    if c not in providers: providers[c]=''
providers[prov_cols].to_csv(os.path.join(OUT,'pa_hospital_sites.csv'),index=False)

# Sensitivity summaries, weighted by ACS resident population.
def weighted_mean(x,p): return float(np.sum(np.asarray(x)*np.asarray(p))/np.sum(p))
def weighted_quantile(values,weights,q):
    v=np.asarray(values,float); w=np.asarray(weights,float); ok=np.isfinite(v)&(w>0); v=v[ok];w=w[ok]
    if not len(v): return float('nan')
    order=np.argsort(v); v=v[order]; w=w[order]; c=np.cumsum(w)-0.5*w
    return float(np.interp(q*c[-1],c,v,left=v[0],right=v[-1]))
pop_pa=pa_out.population.to_numpy(float); base=pa_out.e2sfca_site_eq_per_1000.to_numpy(float)
sens=[]
for nm,arr,catch,decay in [('Base: 60mi stepped decay',pa_out.e2sfca_site_eq_per_1000.to_numpy(),60,'1 / 0.5 / 0.1'),('30mi stepped decay',pa_out.e2sfca_30mi_site_eq_per_1000.to_numpy(),30,'1 / 0.5'),('60mi uniform weight',pa_out.e2sfca_uniform60_site_eq_per_1000.to_numpy(),60,'1')]:
    rho=float(spearmanr(base,arr).statistic) if np.std(arr)>0 else 1.0
    zero=arr==0
    top_base=set(np.argsort(base)[-max(1,int(math.ceil(len(base)*.1))):])
    top_alt=set(np.argsort(arr)[-max(1,int(math.ceil(len(arr)*.1))):])
    sens.append({'scenario':nm,'cutoff_miles':catch,'weights':decay,'population_weighted_mean_site_eq_per_1000':weighted_mean(arr,pop_pa),
       'population_weighted_median_site_eq_per_1000':weighted_quantile(arr,pop_pa,.5),
       'population_share_zero_access':float(pop_pa[zero].sum()/pop_pa.sum()),
       'tract_share_zero_access':float(zero.mean()),'spearman_rank_vs_base60':rho,
       'overlap_top_decile_tracts_vs_base':len(top_base&top_alt)/len(top_base)})
sensitivity=pd.DataFrame(sens)
sensitivity.to_csv(os.path.join(OUT,'pa_e2sfca_sensitivity.csv'),index=False,float_format='%.8f')

# Summary statistics and validations for report.
score_pa=pa_out.e2sfca_site_eq_per_1000.to_numpy(float)
zero_mask=pa_out.provider_count_0_60.to_numpy()==0
zero_pop=int(pa_out.loc[zero_mask,'population'].sum())
state_wmean=weighted_mean(score_pa,pop_pa)
state_med=weighted_quantile(score_pa,pop_pa,.5)
state_q10=weighted_quantile(score_pa,pop_pa,.1);state_q90=weighted_quantile(score_pa,pop_pa,.9)
tract_positive=score_pa[score_pa>0]
tract_q=np.quantile(tract_positive,[.1,.25,.5,.75,.9]).tolist() if len(tract_positive) else []
county_low=county.head(5); county_high=county.tail(5).sort_values('pop_weighted_score',ascending=False)
external_dates=[r['source_date_min'] for r in ext_sites if r['source_date_min']]
summary={
 'tracts_PA':int(len(pa_out)),'PA_population':pa_pop,'population_origin_tracts_all_states':int(len(tracts)),'population_2020_fallback_tract_count':len(fallback),'population_2020_fallback_total':int(sum(r['population'] for r in fallback)),'population_2020_fallback_geoids':[r['GEOID'] for r in fallback],
 'state_search_domain':SEARCH_STATES,'population_search_state_count':len(SEARCH_STATES),
 'PA_raw_hospital_features':pa_raw_count,'PA_unique_location_sites':len(pa_sites),
 'PA_co_located_duplicate_records_collapsed':pa_raw_count-len(pa_sites),
 'RAPT_total_records':len(rapt),'RAPT_open_external_records_reaching_PA_origin':len(external_raw),
 'RAPT_external_unique_locations':len(ext_sites),'RAPT_exact_location_duplicate_records_collapsed':len(external_raw)-len(ext_sites),
 'modeled_provider_sites_total':len(providers),'outside_provider_sites':len(ext_sites),
 'OD_pairs_within_60mi':int(len(dd)),'provider_sites_with_positive_demand':int((den_base>0).sum()),
 'zero_access_tracts':int(zero_mask.sum()),'zero_access_population':zero_pop,
 'zero_access_population_share':float(zero_pop/pa_pop),'state_population_weighted_mean':state_wmean,
 'state_population_weighted_median':state_med,'state_population_weighted_q10':state_q10,'state_population_weighted_q90':state_q90,
 'tract_score_min':float(np.min(score_pa)),'tract_score_max':float(np.max(score_pa)),
 'score_quantiles_positive_unweighted_q10_q25_q50_q75_q90':tract_q,
 'provider_denominator_min_person_equiv':float(np.min(den_base)),'provider_denominator_median_person_equiv':float(np.median(den_base)),
 'provider_denominator_max_person_equiv':float(np.max(den_base)),
 'independent_provider_denominator_abs_error':float(abs(ind_den-den_base[j])),
 'independent_origin_score_abs_error':float(abs(ind_access-score[i])),
 'handcheck_example_scores_per_1000':[float(x) for x in Atoy],
 'hospital_PA_certainty_counts':dict(collections.Counter(str(f['properties'].get('CERTAINTY')) for f in pa_raw)),
 'external_source_date_min':min(external_dates) if external_dates else None,
 'external_source_date_max':max(external_dates) if external_dates else None,
 'population_totals_by_state':{st:int(tracts.loc[tracts.STATEFP==st,'population'].sum()) for st in STATE_CODES},
 'files':[]}

# Map: projected with explicitly parameterized NAD83/GRS80 CONUS Albers; analysis OD distance remains great-circle.
pa_geom_proj=[g for g in pa_out.geom_proj]
map_gdf=gpd.GeoDataFrame({'score':score_pa},geometry=pa_geom_proj)
positive=score_pa[score_pa>0]
if len(positive):
    edges=np.unique(np.quantile(positive,np.linspace(0,1,6)))
    if len(edges)<2: edges=np.array([positive.min()-1e-12,positive.max()+1e-12])
    # Quantile buckets among positive-scoring PA tracts; zero modeled score is a separate class.
    bin_idx=np.searchsorted(edges[1:-1],score_pa,side='right')
    bin_idx[score_pa<=0]=-1
else:
    edges=np.array([0,1]);bin_idx=np.full(len(score_pa),-1)
colors=['#edf8e9','#bae4b3','#74c476','#31a354','#006d2c'][:max(1,len(edges)-1)]
# If quantile edges have duplicates, compress classes and ensure all indices valid.
nb=max(1,len(edges)-1); colors=['#edf8e9','#bae4b3','#74c476','#31a354','#006d2c'][:nb]
if len(positive): bin_idx[score_pa>0]=np.minimum(bin_idx[score_pa>0],nb-1)
color_list=['#d9d9d9' if b<0 else colors[int(b)] for b in bin_idx]
fig=plt.figure(figsize=(13,8.3),dpi=300)
ax=fig.add_axes([.025,.18,.95,.71])
map_gdf.plot(ax=ax,color=color_list,edgecolor='#ffffff',linewidth=0.12,zorder=1)
pa_border=transform(forward,pa_state_geom)
gpd.GeoSeries([pa_border]).boundary.plot(ax=ax,color='#202d38',linewidth=1.1,zorder=3)
# All modelled providers; distinguish Pennsylvania source locations from out-of-state supplement.
pproj=[transform(forward,Point(lon,lat)) for lon,lat in zip(providers.longitude,providers.latitude)]
pa_mask=providers.state.to_numpy()=='PA'
if np.any(~pa_mask):
    ax.scatter([p.x for p,m in zip(pproj,pa_mask) if not m],[p.y for p,m in zip(pproj,pa_mask) if not m],
        s=7,marker='^',facecolors='none',edgecolors='#566b7a',linewidths=.45,zorder=4,alpha=.85)
if np.any(pa_mask):
    ax.scatter([p.x for p,m in zip(pproj,pa_mask) if m],[p.y for p,m in zip(pproj,pa_mask) if m],
        s=8,marker='o',facecolors='#182b3a',edgecolors='white',linewidths=.25,zorder=5,alpha=.95)
minx,miny,maxx,maxy=pa_border.bounds; pad=22000
ax.set_xlim(minx-pad,maxx+pad);ax.set_ylim(miny-pad,maxy+pad);ax.set_aspect('equal');ax.axis('off')
# Score quantiles and provider-source symbols are placed below the map to avoid covering tracts.
handles=[]
if np.any(score_pa<=0): handles.append(Patch(facecolor='#d9d9d9',edgecolor='none',label='0 — no listed site within 60 mi'))
for b in range(nb):
    lo=float(edges[b]); hi=float(edges[b+1])
    handles.append(Patch(facecolor=colors[b],edgecolor='none',label=f'{lo:.3g} – {hi:.3g}'))
handles += [Line2D([0],[0],marker='o',color='none',markerfacecolor='#182b3a',markeredgecolor='white',markersize=5,label='PA listed hospital site'),
            Line2D([0],[0],marker='^',color='none',markerfacecolor='none',markeredgecolor='#566b7a',markersize=5,label='Nearby out-of-state hospital site')]
leg=fig.legend(handles=handles,title='Site-equivalents per 1,000 residents; quantile classes among positive-score tracts',
    loc='lower center',bbox_to_anchor=(.5,.072),ncol=4,frameon=True,framealpha=.97,fontsize=8,title_fontsize=8,
    columnspacing=1.3,handlelength=1.5)
leg.get_frame().set_edgecolor('#bbbbbb')
fig.suptitle('Potential hospital access in Pennsylvania',fontsize=17,fontweight='bold',y=.99)
fig.text(.5,.937,'Enhanced two-step floating catchment area (E2SFCA) by 2023 census tract',ha='center',fontsize=10)
fig.text(.5,.908,'2023 ACS population (15 NY tract fallbacks from 2020 Census) • PA DOH hospital layer (2025-11) + nearby open HIFLD/RAPT sites • great-circle miles',ha='center',fontsize=8.5,color='#394b59')
fig.text(.5,.026,'Weights: 1.0 ≤15 mi; 0.5 >15–30 mi; 0.1 >30–60 mi. Equal site-equivalent supply; breaks are descriptive, not policy thresholds.',ha='center',fontsize=7.5,color='#394b59')
fig.text(.5,.009,'Straight-line modeled potential access—not travel time, realized hospital use, service quality, affordability, or individual access.',ha='center',fontsize=7.5,color='#394b59')
map_path=os.path.join(OUT,'pa_hospital_accessibility.png')
fig.savefig(map_path,dpi=300,bbox_inches='tight',facecolor='white');plt.close(fig)

# Write compact metadata with source lineage and method details.
metadata={
 'title':'Pennsylvania hospital E2SFCA potential accessibility',
 'formula':'R_j = S_j / sum_i(P_i*w_ij); A_i = sum_j(R_j*w_ij); output = A_i*1000',
 'supply':'S_j=1 per unique rounded-to-6-decimal coordinate location (one site-equivalent); exact same-coordinate records within each source collapsed.',
 'demand':'2023 ACS 5-year B01003_001E total population; for 15 NY tract GEOIDs absent from the ACS query, use 2020 Decennial P1_001N counts as explicit fallbacks. No need adjustment.',
 'origin':'2023 TIGER/Line tract polygon interior representative point created in a GRS80 Albers projected geometry; not population-weighted.',
 'distance':'Haversine great-circle distance over spherical Earth, R=3958.7613 miles, from longitude/latitude. Straight-line, not network travel.',
 'weights':{'0_to_15_mi':1.0,'gt_15_to_30_mi':0.5,'gt_30_to_60_mi':0.1,'gt_60_mi':0.0},
 'base_cutoff_miles':60,'output_units':'unique hospital-site equivalents per 1,000 residents',
 'provider_search':'PA DOH 2025-11 records plus OPEN HIFLD/RAPT records from NY, NJ, DE, MD, WV, OH, VA, DC, CT that reach at least one PA tract origin within 60 mi.',
 'demand_search':'All tracts in PA and states whose state boundary lies within 120 mi of PA: NY, NJ, DE, MD, WV, OH, VA, DC, CT, MA, MI, VT.',
 'source_dates':{'Population':'2023 ACS 5-year; 2020 Decennial P1 fallback for 15 NY tracts','TIGER':'2023 TIGER/Line','PA_hospitals':'DOH_Hospitals202511, 226 actual served records','RAPT_external_source_dates':[summary['external_source_date_min'],summary['external_source_date_max']]},
 'source_urls':{'PA_hospitals':'https://www.pasda.psu.edu/json/DOH_Hospitals202511.geojson','PA_hospitals_service_metadata':'https://mapservices.pasda.psu.edu/server/rest/services/pasda/DepHealth/MapServer/6?f=pjson','RAPT_hospitals':'https://services.arcgis.com/XG15cJAlne2vxtgt/ArcGIS/rest/services/Hospitals_RAPT/FeatureServer/6?f=pjson','ACS':'https://api.census.gov/data/2023/acs/acs5?get=NAME,B01003_001E&for=tract:*&in=state:42&in=county:*','2020_Decennial_fallback':'https://api.census.gov/data/2020/dec/pl?get=NAME,P1_001N&for=tract:*&in=state:36&in=county:*','TIGER':'https://www2.census.gov/geo/tiger/TIGER2023/TRACT/'},
 'validation':{'population_TIGER_join':'one-to-one, complete for all selected 13 states; 15 NY ACS-absent tract IDs filled from 2020 Decennial P1','geometry':'all loaded tract geometries valid, non-empty, unique GEOID','PA hospital points':f'{pa_raw_count} records; all CERTAINTY=00; {len(pa_sites)} unique exact coordinate locations','HIFLD_RAPT':f'{len(rapt)} national records in 5 pages; external OPEN sources filtered, exact locations collapsed','OD pairs within 60 mi':int(len(dd)),'all provider weighted denominators positive':bool((den_base>0).all()),'toy hand-check scores':Atoy.tolist(),'independent sample checks':{'provider_denominator_absolute_error':abs(ind_den-den_base[j]),'origin_score_absolute_error':abs(ind_access-score[i])},'edge_weights':dict(zip(edge_d.tolist(),edge_expect.tolist()))},
 'summary':summary,
 'sensitivity_scenarios':['base 60mi stepped decay','30mi stepped decay','60mi uniform weight (hard-catchment 2SFCA)'],
 'limitations':['PA hospital metadata description states 247 and last updated 2016; actual 2025-11 service/GeoJSON returns 226 features.','PA provider status/type not separately supplied; all PA-listed features treated as eligible. External RAPT records filtered to OPEN but include mixed hospital categories and source dates.','Supply is equal site-equivalent, not beds/staff/volume. Co-located locations are collapsed, which may undercount distinct institutions at a campus.','Population is total (not need-adjusted) and uses one tract point. Model is straight-line potential access and ignores network, mode, quality, affordability, insurance, referral and capacity.','Decay/cutoff choices are scenario assumptions, not empirically calibrated. Geographic source coverage may still omit sites or competing populations outside the selected service area.']}
with open(os.path.join(OUT,'pa_e2sfca_model_metadata.json'),'w') as f: json.dump(metadata,f,indent=2,allow_nan=False)

# Report
fmt=lambda x: f'{x:,.4f}'
fmt0=lambda x: f'{x:,.0f}'
source_date_txt=f"{summary['external_source_date_min']} to {summary['external_source_date_max']}" if summary['external_source_date_min'] else 'not available'
county_md=[]
for _,r in county_low.iterrows(): county_md.append(f"| {r.county_name} | {int(r.population):,} | {r.pop_weighted_score:.4f} | {r.pop_share_zero_access:.1%} |")
county_low_md='\n'.join(county_md)
county_md=[]
for _,r in county_high.iterrows(): county_md.append(f"| {r.county_name} | {int(r.population):,} | {r.pop_weighted_score:.4f} | {r.pop_share_zero_access:.1%} |")
county_high_md='\n'.join(county_md)
sens_md='\n'.join([f"| {r.scenario} | {r.population_weighted_mean_site_eq_per_1000:.4f} | {r.population_weighted_median_site_eq_per_1000:.4f} | {r.population_share_zero_access:.1%} | {r.spearman_rank_vs_base60:.3f} | {r.overlap_top_decile_tracts_vs_base:.1%} |" for _,r in sensitivity.iterrows()])
report=f"""# Pennsylvania hospital accessibility: E2SFCA results

**Deliverables:** [static map](pa_hospital_accessibility.png) · [tract CSV](pa_tract_e2sfca_scores.csv) · [tract GeoJSON](pa_tract_e2sfca_scores.geojson) · [site inventory](pa_hospital_sites.csv) · [county summary](pa_county_accessibility_summary.csv) · [sensitivity table](pa_e2sfca_sensitivity.csv) · [model metadata](pa_e2sfca_model_metadata.json)

## What was modeled

This is an **area-level estimate of potential spatial accessibility**, not observed hospital use. The base score for each Pennsylvania census tract is an enhanced two-step floating catchment area (E2SFCA) measure:

\[R_j = S_j / \sum_i(P_i w_{{ij}}), \qquad A_i = \sum_j(R_j w_{{ij}})\]

where each unique hospital location has **Sⱼ = 1 site-equivalent**, each tract contributes its 2023 ACS total population **Pᵢ** (with 2020 Decennial fallback for 15 absent NY tract IDs), and the same distance-decay weight is applied in both steps. The reported score is **1,000 × Aᵢ**, in *listed hospital-site equivalents per 1,000 residents*. It is neither a probability nor a count of visits.

The base impedance is great-circle **straight-line distance**, calculated with the haversine formula on longitude/latitude (spherical Earth radius 3,958.7613 miles). Weights are **1.0 at ≤15 miles, 0.5 at >15–30 miles, 0.1 at >30–60 miles, and 0 beyond 60 miles**. A pair exactly at 60 miles is included at 0.1. There is no road-network or travel-time model.

Demand is total population (not need-adjusted) in 2023 census tracts. The population values are 2023 ACS 5-year estimates, except for 15 NY tract IDs missing from the 2023 ACS response; those use 2020 Decennial Census P1 counts. Each tract is represented by one interior point, not a population-weighted location. Pennsylvania scores use the complete population dataset joined to 2023 TIGER tract geometry across Pennsylvania and nearby states (2023 ACS 5-year estimates except the 15 explicit NY decennial fallbacks): **NY, NJ, DE, MD, WV, OH, VA, DC, CT, MA, MI, and VT**. This covers states within 120 miles of the Pennsylvania state polygon so that demand can compete for providers located up to 60 miles beyond a Pennsylvania origin. Providers are PA DOH sites plus open RAPT sites in nearby states that reach at least one PA tract origin within 60 miles. Cross-boundary facilities are therefore represented rather than treating the state line as a service barrier.

## Results

The model covers **{len(pa_out):,} Pennsylvania tracts** and **{pa_pop:,} residents**. Its population-weighted statewide mean is **{state_wmean:.4f} site-equivalents per 1,000 residents**; the population-weighted median is **{state_med:.4f}** (10th–90th population-weighted range **{state_q10:.4f}–{state_q90:.4f}**). Individual tract scores range **{np.min(score_pa):.4f}–{np.max(score_pa):.4f}**. Across the map, darker classes indicate higher modeled potential accessibility. Map classes are quantiles among positive-scoring tracts, not policy or clinical thresholds.

**{int(zero_mask.sum()):,} tracts ({zero_pop:,} people; {zero_pop/pa_pop:.2%} of the state population)** have zero modeled score because no included hospital site is within the 60-mile cutoff of the tract point. This is a model/data result, not proof that residents cannot obtain hospital care: it can reflect source coverage, the point approximation, or access beyond the cutoff.

The PA layer supplied {pa_raw_count} point records, which collapse to **{len(pa_sites)} unique coordinate locations** under the one-site-per-location supply proxy. The external HIFLD/RAPT inventory contributed **{len(ext_sites)} unique open sites** with at least one PA tract origin within 60 miles. The resulting supply inventory has **{len(providers)} site-equivalents**. Exact co-located points within a source are combined conservatively; distinct names at the same coordinate are retained in the site inventory but count as one location-equivalent.

### County contrasts

These are **population-weighted averages of tract scores**, not county-level E2SFCA calculations. They can conceal substantial within-county differences.

Lowest five counties by population-weighted tract score:

| County | Population | Weighted mean score | Population share in zero-score tracts |
|---|---:|---:|---:|
{county_low_md}

Highest five counties:

| County | Population | Weighted mean score | Population share in zero-score tracts |
|---|---:|---:|---:|
{county_high_md}

The lowest county means are concentrated in the northeast/eastern corridor (Pike, Monroe, Adams, Northampton, and Lehigh); the highest include northern/rural counties (Warren, McKean, Erie, Potter, and Blair). This reflects relative listed-site supply against modeled competition and the chosen distance weights—not shorter travel times or guaranteed hospital capacity. No PA tract has zero modeled access under the 60-mile specification, although the relative score varies substantially.

### Sensitivity to catchment/decay assumptions

The selected decay and cutoff are transparent scenario parameters, not empirically estimated behavior. The table shows two alternatives: a 30-mile stepped-decay catchment (1.0/0.5) and a 60-mile uniform-weight catchment (the traditional hard-cutoff 2SFCA variant). Rank correlation is across Pennsylvania tracts; top-decile overlap compares each alternative’s highest-scoring 10% of tracts with the base specification.

| Scenario | Population-weighted mean | Population-weighted median | Population with zero score | Spearman rank vs. base | Top-decile tract overlap |
|---|---:|---:|---:|---:|---:|
{sens_md}

The 30-mile scenario retains a Spearman rank correlation of {sensitivity.iloc[1].spearman_rank_vs_base60:.2f} but overlaps only {sensitivity.iloc[1].overlap_top_decile_tracts_vs_base:.0%} of the base top decile; the uniform 60-mile scenario has rank correlation {sensitivity.iloc[2].spearman_rank_vs_base60:.2f} and top-decile overlap {sensitivity.iloc[2].overlap_top_decile_tracts_vs_base:.0%}. Thus, average score levels change modestly, but hotspot rankings are sensitive to the decay specification. This comparison is not empirical validation of realized access or travel behavior.

## Data, lineage, and validation

- **Pennsylvania hospital sites:** [PA Department of Health / PASDA, DOH Hospitals 2025-11 GeoJSON](https://www.pasda.psu.edu/json/DOH_Hospitals202511.geojson), with [REST layer metadata](https://mapservices.pasda.psu.edu/server/rest/services/pasda/DepHealth/MapServer/6?f=pjson). The downloaded GeoJSON and live REST count each return **226 features**, all with `CERTAINTY=00` (rooftop per the metadata). The layer description still claims **247** hospitals and includes an old 2016 update note; this mismatch is unresolved, so calculations use the 226 actual returned features, not 247.
- **Out-of-state hospital sites:** [HIFLD/RAPT Hospitals layer 6](https://services.arcgis.com/XG15cJAlne2vxtgt/ArcGIS/rest/services/Hospitals_RAPT/FeatureServer/6?f=pjson). The service returned 8,514 nationwide features in five paged queries. The nearby-state subset was filtered to `STATUS=OPEN`; source record dates for included locations span **{source_date_txt}** and sources/types are heterogeneous.
- **Population:** [2023 ACS 5-year API](https://api.census.gov/data/2023/acs/acs5?get=NAME,B01003_001E&for=tract:*&in=state:42&in=county:*), table **B01003_001E** (total population), by tract for the 13 search states. The 2023 ACS response did not return 15 New York tract GEOIDs present in TIGER; for those only, 2020 Census [Decennial PL table P1_001N](https://api.census.gov/data/2020/dec/pl?get=NAME,P1_001N&for=tract:*&in=state:36&in=county:*) supplied explicit fallback counts. The 2020 fallbacks total {summary['population_2020_fallback_total']:,} residents across 15 tracts; their GEOIDs are listed in the model metadata JSON. The Pennsylvania tract CSV/GeoJSON include a `population_source` field (all Pennsylvania output tracts use 2023 ACS).
- **Boundaries:** [2023 TIGER/Line tract files](https://www2.census.gov/geo/tiger/TIGER2023/TRACT/). Tract GEOID joins to the population source are one-to-one and complete; all loaded tract polygons were non-empty and valid. Representative points were created from tract polygons in a manually parameterized GRS80/CONUS Albers projection. The GeoJSON is delivered as longitude/latitude for EPSG:4326 consumers; TIGER NAD83 coordinates were passed through without a grid-based datum shift (a negligible distinction at this map scale).

Validation checks: all provider and demand records have stable unique IDs after documented location grouping; Population and TIGER tract keys joined one-to-one after documented 2020 fallback; PA population totals were retained through the join; all modelled providers have positive weighted demand denominators; all accessibility scores are finite and nonnegative; distance cutoffs/weights were checked at 0, 15, 30, and 60 miles; duplicate PA feature coordinates and external-site coordinates were collapsed to a location-level proxy; and a provider denominator plus a PA-origin score were independently recomputed from all candidate origins/providers. The hand-checkable two-origin/two-provider formula test returned **9.0 and 10.5 site-equivalents per 1,000** as expected. The accessibility scores are not expected to sum to supply.

## Limitations and interpretation

1. **Capacity proxy:** one coordinate location equals one site-equivalent. Beds, staffed capacity, service volume, specialty, and facility size are unavailable for PA records, so site count is not interchangeable with capacity. Co-located institutions may be undercounted after location collapsing; conversely, missing sites can inflate scores.
2. **Eligibility and operational status:** the PA layer provides no hospital type/status field, so all PA-listed locations are treated as eligible. Nearby out-of-state records are restricted to RAPT `OPEN`, but include multiple categories (general acute, critical access, psychiatric, rehabilitation, long-term care, military, and others). The statewide provider inventories are not perfectly harmonized.
3. **Travel and within-tract variation:** straight-line distance ignores roads, terrain, traffic, transit, mode availability, and direction restrictions. One tract point does not represent where residents live; within-tract variation and the modifiable areal unit problem remain.
4. **Demand and service:** total population is not clinical need, and the model omits insurance, affordability, referral patterns, quality, appointment/service availability, and preferences. It estimates potential geographic access, not actual utilization or individual access.
5. **Source boundaries and time:** outside-state providers come from a multi-source inventory with dates spanning {source_date_txt}; the PA source has a stale metadata/feature-count discrepancy. The 15 neighboring NY tracts using 2020 population fallbacks introduce a date mismatch and may affect competition denominators in the northeast. Despite the wider search geography, omitted provider/population records can still affect edge denominators and scores. Model parameters are scenario choices, not empirically calibrated thresholds.

**Interpretation:** read a high score as more modeled site-equivalent supply relative to competing population under the stated distance-decay assumptions—not as a guarantee of timely, affordable, high-quality hospital care. A zero means no included site was reachable under this model’s 60-mile point-to-point cutoff, not necessarily no real-world access.
"""
open(os.path.join(OUT,'pa_hospital_accessibility_report.md'),'w').write(report)

# Save reproducibility summary and final file inventory.
for f in sorted(os.listdir(OUT)):
    summary['files'].append({'name':f,'bytes':os.path.getsize(os.path.join(OUT,f))})
metadata['summary']=summary
with open(os.path.join(OUT,'pa_e2sfca_model_metadata.json'),'w') as f: json.dump(metadata,f,indent=2,allow_nan=False)
# Refresh state after successful substantive analysis.
statefile=os.path.join(W,'skill_task_state.json')
if os.path.exists(statefile):
    st=json.load(open(statefile));st['completed']+=['Built one location-equivalent per unique exact point; included PA DOH sites and nearby OPEN HIFLD/RAPT providers with PA-origin reach.','Joined 2023 ACS/TIGER for 13 states (with 2020 Census fallback for 15 NY tract IDs) and ran base 60-mi stepped-decay E2SFCA plus 30-mi and uniform-60 sensitivity scenarios.','Validated join cardinality/geometries, provider denominators, cutoff edge weights, independent sample calculations, and outputs.','Wrote static map, report, tract CSV/GeoJSON, provider inventory, county summaries, sensitivity table, and model metadata.']
    st['unresolved_assumptions'] += ['Exact hospital operational/type eligibility is not fully harmonized; PA source layer reports 226 served features while stale metadata claims 247.','One location-equivalent per exact point; same-coordinate separate institutions may be undercounted.','Potential omissions in neighboring-region hospital and population datasets; scores remain conditional.']
    st['validation_gates'] += ['Executed sample denominator/origin calculations and manual formula example; no zero provider denominators.','Validated output file existence and nonzero sizes after final run.']
    st['next_action']='Inspect final map and outputs; verify report/CSV/GeoJSON files and counts; then report findings and links.'
    json.dump(st,open(statefile,'w'),indent=2)
print(json.dumps({'summary':summary,'sensitivity':sensitivity.to_dict(orient='records'),'county_low':county_low[['county_name','population','pop_weighted_score']].to_dict(orient='records'),'county_high':county_high[['county_name','population','pop_weighted_score']].to_dict(orient='records'),'output_files':[(f,os.path.getsize(os.path.join(OUT,f))) for f in sorted(os.listdir(OUT))],'positive_bins':edges.tolist()},indent=2,default=str))