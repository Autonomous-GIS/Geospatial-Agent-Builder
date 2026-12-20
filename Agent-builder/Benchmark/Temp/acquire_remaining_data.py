#!/usr/bin/env python3
"""Best-effort bounded acquisition of missing real GIS benchmark sources in Codespaces.

Never treats discovery as data, never invents spatial observations, keeps provenance.
Requires: requests (optional), geopandas, rasterio, pyproj, numpy. Also uses the
existing downloader for NYC parcel extracts. No agent construction/execution.

Commands: list, fetch, verify, self-test. Partial failures reported explicitly.
"""
from __future__ import annotations
import argparse
import hashlib
import io
import json
import os
import csv
import re
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from urllib.request import Request, urlopen
from urllib.parse import urlencode
from urllib.error import HTTPError
import zipfile

ROOT=Path(__file__).resolve().parent
DATA=ROOT/'data'
ADDITIONAL=DATA/'additional'
# Geographic bboxes: Lancaster Conestoga (broad enough to locate basin),
# Harrisburg (compact imagery scene), and Lancaster city regulatory hazard.
LANCASTER=(-76.60,39.83,-75.98,40.26)
HARRISBURG=(-76.99,40.14,-76.66,40.42)
MAX_DOWNLOAD_MB=650
SOURCES={
 'N05':'NYC PLUTO attributes (Bronx and Brooklyn); large bounded Socrata export',
 'N06':'NYC tax-lot geometry (Bronx and Brooklyn); large bounded Socrata export',
 'P02':'CDC 2022 Social Vulnerability Index; 2020-vintage tract comparisons',
 'H01':'USGS 3DEP 1/3-arc-second DEM tiles, mosaic limited Lancaster area',
 'H02':'USGS WBD HUC8 and HUC12 near Lancaster via official ArcGIS service',
 'H04':'NRCS soil hydrologic groups; selection and semantics require human review',
 'E01':'USGS Landsat 2020/2024 scene bands; COG windows, cloud-QA check required',
 'E02':'Annual NLCD 2020/2024 land cover; bounded COG windows if hosted',
 'D01':'USGS Hurricane Ida 2021 Lancaster event-specific mapped flood footprint',
 'D02':'FEMA current effective National Flood Hazard Layer, not 2021 event evidence',
 'O01':'OSM Pennsylvania road network (optional; bounded extract requires license review)'
}
MANUAL={
 'H04': 'https://www.nrcs.usda.gov/resources/data-and-reports/soil-survey-geographic-database-ssurgo',
 'O01': 'https://download.geofabrik.de/north-america/us/pennsylvania.html',
}

def now():return datetime.now(timezone.utc).isoformat(timespec='seconds')
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as stream:
  for b in iter(lambda:stream.read(1<<20),b''):h.update(b)
 return h.hexdigest()
def get(url,limit=25):
 assert url.startswith('https://')
 with urlopen(Request(url,headers={'User-Agent':'GIS-Benchmark-Data/2.0','Accept':'application/json,*/*'}),timeout=80) as f:
  content=f.read(limit*1024*1024+1)
 if len(content)>limit*1024*1024:raise ValueError(f'Response exceeds limit {limit} MiB')
 return content

def jget(url,limit=25):
 d=json.loads(get(url,limit))
 if isinstance(d,dict) and ('error' in d or 'errorCode' in d):raise ValueError(str(d.get('error') or d.get('errorCode'))[:450])
 return d

def stream_url(url,dest,max_mb=MAX_DOWNLOAD_MB):
 if not url.startswith('https://'):raise ValueError('HTTPS required')
 dest=Path(dest); dest.parent.mkdir(parents=True,exist_ok=True)
 if dest.exists() and dest.stat().st_size>0:return dest
 tmp=dest.with_name('.partial-'+dest.name)
 limit=max_mb*1024*1024
 try:
  with urlopen(Request(url,headers={'User-Agent':'GIS-Benchmark-Data/2.0'}),timeout=180) as src, tmp.open('wb') as f:
   total=0
   while True:
    chunk=src.read(1024*1024)
    if not chunk:break
    total+=len(chunk)
    if total>limit:raise ValueError(f'Download exceeds {max_mb} MiB, stopped')
    f.write(chunk)
  if total<1024:raise ValueError('Suspiciously short response')
  if dest.suffix=='.zip':
   with zipfile.ZipFile(tmp) as z:
    if z.testzip():raise ValueError('ZIP CRC failure')
  tmp.rename(dest)
 finally:tmp.unlink(missing_ok=True)
 return dest

class Fetch:
 def __init__(self,data):
  self.data=Path(data);self.out=self.data/'additional';self.out.mkdir(parents=True,exist_ok=True)
  self.manifest=self.out/'acquisition.json'
  self.records=json.loads(self.manifest.read_text()) if self.manifest.exists() else {}
 def register(self,sid,p,url,notes='',meta=None):
  p=Path(p)
  if not p.is_file() or p.stat().st_size==0:raise ValueError('Cannot register nonexistent or empty file')
  self.records[sid]={'status':'downloaded_unreviewed','path':str(p.relative_to(self.data)),
                     'sha256':sha(p),'bytes':p.stat().st_size,'url':url,'notes':notes,
                     'captured_utc':now(),'metadata':meta or {}}
  self.save()
 def save(self):
  tmp=self.manifest.with_suffix('.tmp');tmp.write_text(json.dumps(self.records,indent=2)+'\n');tmp.replace(self.manifest)
 def status(self,sid,status,reason):
  self.records[sid]={'status':status,'reason':str(reason)[:900],'captured_utc':now()};self.save()
 def parcels(self,sid):
  """Only download Bronx subsets using the original counted Socrata API.

  The original source's --source command also requests Brooklyn and would
  needlessly double memory/disk for the five Bronx planning questions.
  """
  import importlib.util
  script=ROOT/'download_datasets.py'
  if not script.is_file():raise FileNotFoundError(script)
  spec=importlib.util.spec_from_file_location('benchmark_source_downloader',script)
  module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
  src=dict(module.SOURCES[sid]);src['subsets']=[v for v in src['subsets'] if v[0]=='bronx']
  if len(src['subsets'])!=1:raise ValueError('Expected exactly one Bronx subset in original catalog')
  getter=module.Fetcher(self.data,max_mb=900,allow_large=True)
  # Older releases wrote skipped_large into the manifest *without* a files key.
  # They could also move a fully verified download into raw/ before crashing
  # with KeyError('files'). Recover only after checking remote count + format.
  entry=getter.manifest['sources'].setdefault(sid,{})
  entry.setdefault('files',[])
  subset,clause=src['subsets'][0]
  filename=f"{src['dataset']}_{subset}.{src['extension']}"
  orphan=self.data/'raw'/sid/filename
  recorded=next((x for x in entry['files'] if x.get('name')==filename),None)
  if orphan.exists() and recorded is None:
   from urllib.parse import urlencode
   details=module.verify_file(orphan)
   check_url=f"https://{src['host']}/resource/{src['dataset']}.json?"+urlencode({'$where':clause,'$select':'count(*) as total'})
   rows=jget(check_url)
   expected=int(rows[0]['total'])
   if src['extension']=='csv':
    with orphan.open(newline='',encoding='utf-8-sig') as f:
     actual=sum(1 for _ in csv.reader(f))-1
   else:
    import pyogrio
    actual=int(pyogrio.read_info(orphan)['features'])
   if expected!=actual or actual<100:
    raise ValueError(f'{sid} untracked snapshot has {actual} features, API reports {expected}; refusing adoption')
   entry['files'].append({'name':filename,'relative_path':str(orphan.relative_to(self.data)),
      'source_url':check_url.split('?')[0]+'?'+urlencode({'$where':clause}),
      'downloaded_utc':now(),'sha256':sha(orphan),'bytes':orphan.stat().st_size,
      'structural_check':details,'recovered_after_manifest_bug':True,
      'count_verified_utc':now()})
   entry.update(status='downloaded_unreviewed',publisher=src['publisher'],
                vintage_claim=src['vintage'],landing=src['landing'],note=src['note'])
   module.atomic_json(getter.manifest_path,getter.manifest)
   print(f'  {sid}: recovered verified pre-existing Bronx snapshot ({actual:,} rows)')
  getter.socrata(sid,src)
  man=json.loads((self.data/'manifest.json').read_text())
  e=man.get('sources',{}).get(sid,{})
  files=[f for f in e.get('files',[]) if 'bronx' in f['name'].lower()]
  if len(files)!=1:raise ValueError(f'{sid} Bronx subset absent after download')
  for f in files:
   path=self.data/f['relative_path']
   if not path.is_file() or sha(path)!=f['sha256']:raise ValueError('Downloaded parcel file checksum mismatch')
  self.records[sid]={'status':'downloaded_unreviewed',
    'files':[{'path':f['relative_path'],'sha256':f['sha256'],'bytes':f['bytes'],
              'source_url':f['source_url']} for f in files],
    'notes':'Only Bronx subset; original source manifest records remote count, version and full provenance.',
    'captured_utc':now()}
  self.save()
 def svi(self):
  """Get official CDC 2022 US-national tract SVI rankings for New York State.

  The CDC ArcGIS service stores *US-national* ranks. Never label them as
  within-New-York ranks: they cannot be substituted without changing meaning.
  """
  import pandas as pd
  service=('https://onemap.cdc.gov/onemapservices/rest/services/SVI/'
           'CDC_ATSDR_Social_Vulnerability_Index_2022_USA/FeatureServer/2')
  meta=jget(service+'?f=json')
  fieldnames={str(f.get('name','')).upper() for f in meta.get('fields',[])}
  required={'FIPS','ST_ABBR','RPL_THEMES'}
  if not required.issubset(fieldnames) or meta.get('geometryType')!='esriGeometryPolygon':
   raise ValueError('CDC official tract layer schema changed; manual review required')
  url=service+'/query?'+urlencode({'where':"ST_ABBR='NY'",'returnIdsOnly':'true','f':'json'})
  idx=jget(url)
  ids=sorted(set(idx.get('objectIds') or []))
  if not 3000<len(ids)<10000:raise ValueError(f'Unexpected CDC New York 2022 tract count: {len(ids)}')
  records=[]
  fields='FIPS,ST_ABBR,STCNTY,RPL_THEMES,RPL_THEME1,RPL_THEME2,RPL_THEME3,RPL_THEME4'
  for i in range(0,len(ids),200):
   query=urlencode({'f':'json','objectIds':','.join(map(str,ids[i:i+200])),
                    'outFields':fields,'returnGeometry':'false'})
   response=jget(service+'/query?'+query)
   if not isinstance(response.get('features'),list):
    raise ValueError('CDC service returned no feature array')
   records.extend(f.get('attributes',{}) for f in response['features'])
  if len(records)!=len(ids):
   raise ValueError(f'CDC paging count mismatch: {len(records)} vs {len(ids)}')
  df=pd.DataFrame.from_records(records)
  if not required.issubset(set(df.columns)):
   raise ValueError('CDC SVI fields missing in returned records')
  df['FIPS']=df['FIPS'].astype(str).str.strip()
  if not df['FIPS'].str.fullmatch(r'36\d{9}').all() or df['FIPS'].duplicated().any():
   raise ValueError('CDC returned incomplete, malformed or duplicated New York tract IDs')
  if (df['ST_ABBR'].astype(str)!='NY').any():
   raise ValueError('CDC SVI returned non-New-York data')
  if len(df.loc[df['FIPS'].str[:5].isin(('36005','36047','36061','36081','36085'))])<1500:
   raise ValueError('CDC SVI missing New York City tract coverage')
  dest=self.out/'P02_svi_2022_new_york.csv'
  temp=dest.with_suffix('.partial.csv')
  try:
   df.to_csv(temp,index=False)
   temp.replace(dest)
  finally:temp.unlink(missing_ok=True)
  self.register('P02',dest,service,
   'Official CDC/ATSDR USA 2022 tract service, New York subset; RPL_THEMES is US-national percentile rank, NOT state-relative; 2018-2022 ACS inputs.',
   {'ranking_universe':'United States','source_layer':2,'id_count':len(ids),
    'where':"ST_ABBR='NY'",'geometry_vintage':'2022 SVI'} )
 def arcgis(self,sid,endpoint,layers,bbox):
  """BBox query as GeoJSON, with explicit pagination + count parity."""
  import geopandas as gpd
  from shapely.geometry import shape
  import pandas as pd
  frames=[]; endpoints=[]
  for lid in layers:
   src=f'{endpoint}/{lid}'
   base={'geometry':','.join(map(str,bbox)), 'geometryType':'esriGeometryEnvelope',
         'inSR':4326,'spatialRel':'esriSpatialRelIntersects','where':'1=1'}
   meta=jget(src+'?f=json')
   if not meta.get('geometryType','').startswith('esriGeometry'):
    raise ValueError('Requested ArcGIS layer lacks geometry type')
   # ObjectID-based paging avoids offset truncation if server lacks pagination.
   ids=jget(src+'/query?'+urlencode(dict(base,f='json',returnIdsOnly='true')))
   key=ids.get('objectIdFieldName') or meta.get('objectIdField') or 'OBJECTID'
   idlist=sorted(set(ids.get('objectIds') or []))
   if len(idlist)>8000:raise ValueError(f'{sid} ArcGIS query too large: {len(idlist)} features; clip smaller')
   if not idlist:continue
   geom=[]; attrs=[]
   # Large FEMA floodplain polygons can exceed a 20-MiB response at 100 IDs.
   # Request much smaller chunks, retry adaptively, and preserve full geometry
   # rather than reducing spatial precision or inventing a generalized map.
   def query_features(chunk):
    q={'f':'geojson','objectIds':','.join(map(str,chunk)),
       'outFields':'*' if sid!='D02' else 'OBJECTID,DFIRM_ID,FLD_ZONE,ZONE_SUBTY',
       'outSR':'4326','where':'1=1',
       'geometry':','.join(map(str,bbox)),
       'geometryType':'esriGeometryEnvelope','inSR':4326,
       'spatialRel':'esriSpatialRelIntersects'}
    try:
     data=jget(src+'/query?'+urlencode(q),limit=70)
    except (ValueError,HTTPError) as exc:
     if len(chunk)<2:raise
     if isinstance(exc,HTTPError) and exc.code not in (413,429,500,502,503,504):
      raise
     middle=len(chunk)//2
     return query_features(chunk[:middle])+query_features(chunk[middle:])
    ff=data.get('features')
    if data.get('type')!='FeatureCollection' or not isinstance(ff,list):
     raise ValueError('ArcGIS returned unexpected geometry format')
    if data.get('exceededTransferLimit'):
     if len(chunk)<2:raise ValueError('ArcGIS feature limit on single-object response')
     middle=len(chunk)//2
     return query_features(chunk[:middle])+query_features(chunk[middle:])
    return ff
   for i in range(0,len(idlist),15 if sid=='D02' else 100):
    chunk=idlist[i:i+(15 if sid=='D02' else 100)]
    for f in query_features(chunk):
     if f.get('geometry'):
      attrs.append(f.get('properties') or {});geom.append(shape(f['geometry']))
   if len(geom)!=len(idlist):raise ValueError('ArcGIS count mismatch; incomplete spatial snapshot')
   frame=gpd.GeoDataFrame(pd.DataFrame(attrs),geometry=geom,crs='EPSG:4326')
   frame['source_layer']=lid;frames.append(frame);endpoints.append(src)
  if not frames:raise ValueError('No features intersect the requested geographic region')
  frame=pd.concat(frames,ignore_index=True);frame=gpd.GeoDataFrame(frame,geometry='geometry',crs='EPSG:4326')
  dest=self.out/(sid+'_regional.gpkg');frame.to_file(dest,driver='GPKG',index=False)
  self.register(sid,dest,endpoints[0],f'Official ArcGIS service; layers={layers}; geographic bbox={bbox}',{'features':len(frame),'layers':layers})
 def wbd(self):
  self.arcgis('H02','https://hydro.nationalmap.gov/arcgis/rest/services/wbd/MapServer',[4,6],LANCASTER)
 def nfhl(self):
  # PASDA distributes Pennsylvania's FEMA-derived NFHL flood-hazard polygons.
  # The layer is 202610 (current), NOT evidence of what flooded in 2021 and
  # not necessarily the regulatory map effective in September 2021.
  base='https://mapservices.pasda.psu.edu/server/rest/services/pasda/FEMA_NationalFloodHazardLayer_PA/MapServer'
  meta=jget(base+'/0?f=json')
  if meta.get('geometryType')!='esriGeometryPolygon' or not {'FLD_ZONE','DFIRM_ID'}.issubset({f['name'] for f in meta.get('fields',[])}):
   raise ValueError('PASDA flood hazard layer schema unexpected; manual review required')
  self.arcgis('D02',base,[0],LANCASTER)
  self.records['D02']['notes']=('PA FEMA NFHL regulatory flood-hazard polygons; PASDA layer '+str(meta.get('name'))+
    '. This is CURRENT 2026 data, not 2021 effective-map vintage or observed Ida flood extent.')
  self.records['D02'].setdefault('metadata',{})['effective_vintage_warning']='Current PA layer; 2021 historical effective map NOT verified'
  self.save()
 def dem_image_service(self):
  """USGS 3DEP dynamic image service fallback; explicit 10-m UTM target.

  This is a dated web-service mosaic, NOT a frozen 1/3-arc-second tile product.
  Four small exports avoid the ImageServer large single-request limits.
  """
  import rasterio
  import numpy as np
  from rasterio.merge import merge
  from rasterio.warp import transform_bounds
  service='https://elevation.nationalmap.gov/arcgis/rest/services/3DEPElevation/ImageServer'
  e=transform_bounds('EPSG:4326','EPSG:26918',*LANCASTER)
  xmin,ymin,xmax,ymax=e
  xm=(xmin+xmax)/2;ym=(ymin+ymax)/2
  bounds=[(xmin,ymin,xm,ym),(xm,ymin,xmax,ym),
          (xmin,ym,xm,ymax),(xm,ym,xmax,ymax)]
  tiles=[];sources=[]
  for i,b in enumerate(bounds):
   width=max(100,int(round((b[2]-b[0])/10)))
   height=max(100,int(round((b[3]-b[1])/10)))
   if width>6500 or height>6500:raise ValueError('3DEP ImageServer export tile dimensions too large')
   url=service+'/exportImage?'+urlencode({'bbox':','.join(str(v) for v in b),
       'bboxSR':26918,'imageSR':26918,'size':f'{width},{height}',
       'format':'tiff','pixelType':'F32','interpolation':'RSP_BilinearInterpolation',
       'f':'json'})
   info=jget(url)
   href=info.get('href') or info.get('url')
   if not isinstance(href,str) or not href.startswith('https://'):
    raise ValueError(f'3DEP image-service tile {i} returned no HTTPS GeoTIFF href: {str(info)[:300]}')
   dest=self.out/f'H01_service_tile_{i:02}.tif';stream_url(href,dest,160)
   with rasterio.open(dest) as ds:
    if not ds.crs or ds.count!=1 or ds.width<100 or ds.height<100:
     raise ValueError('3DEP service export failed raster georeference/band validation')
   tiles.append(dest);sources.append(url)
  datasets=[rasterio.open(x) for x in tiles]
  try:
   if len({str(d.crs) for d in datasets})!=1:raise ValueError('3DEP image tiles differ in CRS')
   elev,transform=merge(datasets,bounds=e,nodata=datasets[0].nodata)
   if elev.size>65_000_000:raise ValueError('3DEP mosaic exceeds bounded pixel limit')
   arr=elev[0]
   if not np.isfinite(arr).mean()>=0.95:raise ValueError('3DEP DEM contains too many missing elevation samples')
   dest=self.out/'H01_lancaster_dem.tif'
   profile=datasets[0].profile.copy()
   profile.update(width=arr.shape[1],height=arr.shape[0],transform=transform,count=1,compress='deflate')
   with rasterio.open(dest,'w',**profile) as output:output.write(arr,1)
  finally:
   for ds in datasets:ds.close()
  self.register('H01',dest,service,
    'USGS 3DEP dynamic 10m-target export; source may mix resolution vintages; record service date, DEM vertical datum; edge effects.',
    {'delivery':'ImageServer/exportImage','nominal_target_cell_size_m':10,'request_urls':sources})

 def dem(self):
  src=self.data/'discovery/H01.json'
  if not src.exists():raise FileNotFoundError('Run download_datasets.py fetch --source H01 to discover USGS tiles')
  obj=json.loads(src.read_text());arr=obj.get('candidates',[])
  # Use only catalog-stated DEM downloads; select all distinct tiles for Lancaster bbox.
  files=[]
  for c in arr:
   name=(c.get('title') or '')+' '+(c.get('format') or '')
   url=c.get('url') or ''
   if not url.startswith('https://') or 'tif' not in url.lower() and 'geotiff' not in name.lower():continue
   if url in files:continue
   files.append(url)
  if not files:return self.dem_image_service()
  if len(files)>8:return self.dem_image_service()
  raw=[]
  for i,url in enumerate(files):raw.append(stream_url(url,self.out/f'H01_tile_{i:02}.tif',550))
  import rasterio
  from rasterio.merge import merge
  from rasterio.warp import transform_bounds
  from rasterio.windows import from_bounds
  from rasterio.enums import Resampling
  datasets=[rasterio.open(p) for p in raw]
  try:
   if len({str(ds.crs) for ds in datasets})!=1:raise ValueError('DEM tiles with incompatible CRS')
   desired=transform_bounds('EPSG:4326',datasets[0].crs,*LANCASTER)
   mosaic,transform=merge(datasets,bounds=desired)
   if mosaic.size>45_000_000:raise ValueError('DEM clip exceeds bounded grid limit')
   if mosaic.shape[1]<100 or mosaic.shape[2]<100:raise ValueError('DEM clip unexpectedly small')
   prof=datasets[0].profile.copy();prof.update(height=mosaic.shape[1],width=mosaic.shape[2],
          transform=transform,count=mosaic.shape[0],compress='deflate')
   dest=self.out/'H01_lancaster_dem.tif'
   with rasterio.open(dest,'w',**prof) as out:out.write(mosaic)
  finally:
   for ds in datasets:ds.close()
  self.register('H01',dest,'; '.join(files),'DEM bbox clip; review vertical/horizontal units, HUC coverage, edge effects.',{'input_tiles':len(files)})
 def flood(self):
  """Inspect the actual USGS Ida release; never infer flooding from FEMA zones.

  USGS release attachments can be named generically while the ZIP's internal
  shapefile carries the Conestoga/Lancaster locality. Accept only one archive
  that clearly contains locality+flood extent in its members. The downstream
  preparer independently checks that it overlaps Lancaster County.
  """
  index=self.data/'discovery/D01.json'
  if not index.exists():raise FileNotFoundError('Run discovery for D01 first')
  arr=json.loads(index.read_text()).get('candidates',[])
  if not isinstance(arr,list):raise ValueError('USGS D01 discovery candidates malformed')
  # Exact-name matching is insufficient because USGS archives often group
  # multiple localities. Select only authoritative HTTPS archive candidates.
  options=[c for c in arr if isinstance(c,dict) and
    str(c.get('url') or '').startswith('https://') and
    str(c.get('name') or '').lower().endswith(('.zip','.gpkg','.geojson'))]
  if not options:
   raise ValueError('USGS D01 index has no downloadable vector/archive candidates; review '+str(index))
  hits=[];review=[]
  for i,c in enumerate(options[:8]):
   name=Path(str(c['name'])).name
   candidate=str(c.get('url'))
   explicit=any(x in name.lower() for x in ('conestoga','lancaster'))
   if not (explicit or any(x in name.lower() for x in ('2021','ida','flood','extent'))):
    review.append(name);continue
   size=c.get('size')
   if isinstance(size,(int,float)) and size>350*1024*1024:
    review.append(name+' exceeds 350 MiB');continue
   dest=stream_url(candidate,self.out/f'D01_download_{i:02}_{name}',350)
   if dest.suffix.lower()=='.zip':
    with zipfile.ZipFile(dest) as z:
     shp=[n for n in z.namelist() if n.lower().endswith('.shp')]
    matches=[n for n in shp if
      any(k in n.lower() for k in ('conestoga','lancaster')) and
      any(k in n.lower() for k in ('flood','extent','inundat')) and
      not any(k in n.lower() for k in ('boundary','model_boundary','hwm'))]
    review.append(name+' (shapefiles: '+str(shp[:15])[:300]+')')
    if len(matches)==1:hits.append((dest,candidate,matches[0]))
    else:
     # Do not leave an unchecked D01_* archive in the downstream search path.
     dest.unlink(missing_ok=True)
   elif explicit and any(k in name.lower() for k in ('extent','flood','inundat')):
    hits.append((dest,candidate,None))
  if len(hits)!=1:
   raise ValueError('D01 has '+str(len(hits))+' explicitly matching Conestoga/Lancaster flood extent archives; '
    'refusing arbitrary selection. Candidate details: '+str(review[:5])[:450]+
    '; manually select the exact Ida flood extent from https://doi.org/10.5066/P14NXKVR '
    'and import it via --source D01 --file PATH --url ORIGINAL_URL.')
  dest,candidate,member=hits[0]
  self.register('D01',dest,candidate,
    'USGS 2021 Ida Conestoga/Lancaster candidate; archive member '+str(member)+
    '; downstream must independently confirm event, extent polygon and overlap.')
 @staticmethod
 def planetary_item_id(usgs_id):
  """Normalize USGS Collection-2 SR IDs into Planetary Computer STAC IDs.

  USGS: LC08_L2SP_015033_20200830_20200906_02_T1[_SR]
  PC:   LC08_L2SP_015033_20200830_02_T1
  """
  tokens=str(usgs_id).split('_')
  if tokens[-1:] == ['SR']:tokens=tokens[:-1]
  if len(tokens)==7 and len(tokens[4])==8 and tokens[4].isdigit():
   tokens=tokens[:4]+tokens[5:]
  if not (len(tokens)==6 and tokens[3].isdigit() and len(tokens[3])==8
          and tokens[4].isdigit() and len(tokens[4])==2 and tokens[5] in ('T1','T2','RT')):
   raise ValueError('Unsupported USGS Landsat Collection 2 item ID: '+str(usgs_id)[:90])
  return '_'.join(tokens)
 @staticmethod
 def choose_pc_scenes(features, bbox, year, minimum=2):
  """Choose real Landsat-8 Level-2 scenes covering the entire task study area.

  A STAC search bbox only guarantees intersection, not usable full coverage.
  """
  from shapely.geometry import shape, box
  region=box(*bbox)
  eligible=[]
  for item in features:
   if not isinstance(item,dict):continue
   scene_id=str(item.get('id') or '')
   if not scene_id.startswith('LC08_L2SP_'):continue
   geom=item.get('geometry')
   props=item.get('properties') or {}
   dt=str(props.get('datetime') or '')
   if not dt.startswith(str(year)) or not geom:continue
   assets=item.get('assets') or {}
   if not all(k in assets for k in ('red','nir08','qa_pixel')):continue
   try:
    footprint=shape(geom)
    coverage=footprint.intersection(region).area/region.area
    cloud=float(props.get('eo:cloud_cover',101))
   except (ValueError,TypeError,KeyError):
    continue
   if coverage<0.995 or not (0<=cloud<=100):continue
   eligible.append((cloud,dt,scene_id,item))
  eligible.sort(key=lambda v:(v[0],v[1],v[2]))
  picked=[]
  seen=set()
  for cloud,dt,scene_id,item in eligible:
   if scene_id in seen:continue
   seen.add(scene_id);picked.append(item)
   if len(picked)==minimum:break
  if len(picked)<minimum:
   raise ValueError(
    f'Only {len(picked)} Landsat-8 Level-2 scenes cover >=99.5% of Harrisburg in {year} '
    'with all red, NIR and QA assets; expand acquisition dates or inspect STAC footprints')
  return picked

 def stac(self):
  """Use spatially matching Planetary Computer scenes; save bounded real COG windows.

  Prior broad USGS discovery could rank scenes with only partial overlap.
  PC query is restricted to the Harrisburg bbox and matching summer dates.
  Never mix a partially acquired scene with a different selected product.
  """
  import rasterio
  from rasterio.warp import transform_bounds
  from rasterio.windows import from_bounds, transform as window_transform, Window
  from rasterio.errors import WindowError
  from urllib.parse import urlencode
  base='https://planetarycomputer.microsoft.com/api/stac/v1'
  picks={}
  search_urls={}
  for year in (2020,2024):
   params={'collections':'landsat-c2-l2',
     'bbox':','.join(map(str,HARRISBURG)),
     'datetime':f'{year}-06-01T00:00:00Z/{year}-08-31T23:59:59Z',
     'limit':100}
   search_url=base+'/search?'+urlencode(params)
   response=jget(search_url,limit=70)
   if response.get('type')!='FeatureCollection' or not isinstance(response.get('features'),list):
    raise ValueError(f'Planetary Computer returned no STAC feature collection for {year}')
   picks[year]=self.choose_pc_scenes(response['features'],HARRISBURG,year)
   search_urls[year]=search_url

  names=[f'E01_{year}_{n}_{band}.tif' for year in picks
         for n in (1,2) for band in ('SR_B4','SR_B5','QA_PIXEL')]
  scene_ids={str(year):[item['id'] for item in scenes] for year,scenes in picks.items()}
  existing={p.name:p for p in self.out.glob('E01_20*_*.tif')}
  current=self.records.get('E01') or {}
  if existing:
   registered={Path(rec['path']).name:rec for rec in current.get('files',[]) if 'path' in rec}
   if (current.get('status')=='downloaded_unreviewed'
        and current.get('scene_ids')==scene_ids
        and set(registered)==set(names)
        and all((self.data/registered[name]['path']).is_file()
                and sha(self.data/registered[name]['path'])==registered[name]['sha256']
                for name in names)):
    print('E01: reuse all 12 previously verified scene bands')
    return
   # Preserve failed/untracked products as forensic evidence, without
   # allowing stale red/NIR/QA bands to be silently reused.
   archive=self.out/'previous_landsat_attempts'/datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
   archive.mkdir(parents=True,exist_ok=False)
   for p in existing.values():
    p.rename(archive/p.name)
   print(f'E01: preserved {len(existing)} prior scene files in {archive.relative_to(self.data)}')

  outfiles=[]
  for year,scenes in picks.items():
   for n,item in enumerate(scenes,1):
    assets=item['assets']
    for band,key in (('SR_B4','red'),('SR_B5','nir08'),('QA_PIXEL','qa_pixel')):
     url=assets[key].get('href') or ''
     if not url.startswith('https://') or 'blob.core.windows.net' not in url:
      raise ValueError(f'Scene {item["id"]} lacks a usable unsigned HTTPS Azure {key} asset')
     # Never persist temporary SAS tokens, signed URLs or sensitive errors.
     signed_response=jget('https://planetarycomputer.microsoft.com/api/sas/v1/sign?'+urlencode({'href':url}))
     signed=signed_response.get('href')
     if not isinstance(signed,str) or not signed.startswith(url.split('?')[0]+'?'):
      raise ValueError('Planetary Computer failed to sign a Landsat asset URL')
     dest=self.out/f'E01_{year}_{n}_{band}.tif'
     tmp=dest.with_name('.partial-'+dest.name)
     try:
      with rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR'):
       with rasterio.open(signed) as ds:
        if ds.crs is None or ds.count!=1:
         raise ValueError(f'Landsat {item["id"]} {key} is not a single georeferenced band')
        bounds=transform_bounds('EPSG:4326',ds.crs,*HARRISBURG)
        requested=from_bounds(*bounds,transform=ds.transform).round_offsets().round_lengths()
        try:
         window=requested.intersection(Window(0,0,ds.width,ds.height))
        except WindowError:
         raise ValueError(f'STAC footprint and raster disagree: {item["id"]} does not overlap Harrisburg') from None
        if window.width<5 or window.height<5:
         raise ValueError(f'Scene {item["id"]} has too little Harrisburg raster coverage')
        data=ds.read(1,window=window)
        profile=ds.profile.copy()
        profile.update(count=1,height=data.shape[0],width=data.shape[1],
                       transform=window_transform(window,ds.transform),compress='deflate')
        with rasterio.open(tmp,'w',**profile) as target:target.write(data,1)
      tmp.replace(dest)
     except (OSError,RuntimeError) as exc:
      raise ValueError(f'Signed Landsat raster read failed for {year} scene {n} band {band}; '
                       'check provider availability (signed URL suppressed)') from None
     finally:
      tmp.unlink(missing_ok=True)
     outfiles.append(dest)

  self.records['E01']={'status':'downloaded_unreviewed',
    'scene_ids':scene_ids,
    'files':[{'path':str(p.relative_to(self.data)),'sha256':sha(p),
              'bytes':p.stat().st_size} for p in outfiles],
    'search_endpoints':search_urls,
    'scene_dates':{str(year):[(x.get('properties') or {}).get('datetime') for x in scenes]
                   for year,scenes in picks.items()},
    'cloud_cover_scene_pct':{str(year):[(x.get('properties') or {}).get('eo:cloud_cover') for x in scenes]
                              for year,scenes in picks.items()},
    'notes':'Four Landsat-8 C2 L2 scenes, each STAC footprint covers >=99.5% of Harrisburg. '
            'Real red/NIR/QA assets; cloud fraction within AOI, seasonal compatibility and co-registration require review.',
    'distribution':base+'/collections/landsat-c2-l2','captured_utc':now()}
  self.save()
 def nlcd(self):
  """NLCD must be explicitly imported from official MRLC area-of-interest download.

  The former Stanford COG mirror returned 403; an HTTP error cannot be
  treated as missing land cover or silently replaced by a different product.
  """
  self.status('E02','manual_required',
    'Annual NLCD 2020 and 2024 land-cover GeoTIFFs: visit https://www.mrlc.gov/viewer/ , select Collection 1 matching release and clip the SAME Harrisburg AOI for both years. Download both via the official portal; then import each file using --source E02 --file and --name E02_NLCD_2020_harrisburg.tif or E02_NLCD_2024_harrisburg.tif. Manual imports must preserve both years, same CRS and resolution.')
  print('E02: MRLC AOI export required (original automated COG server returned 403).')
 def fetch(self,sid):
  meth={'N05':lambda:self.parcels('N05'),'N06':lambda:self.parcels('N06'),
        'P02':self.svi,'H01':self.dem,'H02':self.wbd,'E01':self.stac,'E02':self.nlcd,
        'D01':self.flood,'D02':self.nfhl}
  if sid not in meth:
   self.status(sid,'manual_required',MANUAL.get(sid,'No validated automated acquisition'))
   print(f'{sid}: manual acquisition still needed: {MANUAL.get(sid)}');return 'manual_required'
  try:
   meth[sid]()
   state=self.records.get(sid,{}).get('status','unknown')
   print(f'{sid}: {state}');return state
  except Exception as exc:
   self.status(sid,'failed',f'{type(exc).__name__}: {exc}')
   print(f'{sid}: FAILED {type(exc).__name__}: {exc}',file=sys.stderr)
   return 'failed'
 def import_source(self,sid,source,provenance,filename=None):
  """Register user-selected, legitimate external GIS files into ignored data/additional.

  This does not declare them scientifically eligible or license-approved.
  """
  source=Path(source).resolve()
  if not source.is_file() or source.stat().st_size<100:raise ValueError('Manual file missing or suspiciously small')
  if not provenance.strip() or not provenance.startswith('https://'):
   raise ValueError('A real original HTTPS source URL is required for manual imports')
  name=filename or f'{sid}_manual_{source.name}'
  if Path(name).name!=name or '/' in name or '..' in name:
   raise ValueError('Unsafe imported filename')
  if source.suffix.lower() not in ('.csv','.zip','.gpkg','.geojson','.tif','.tiff'):
   raise ValueError('Only supported GIS source formats can be imported')
  if source.suffix.lower()=='.zip':
   with zipfile.ZipFile(source) as z:
    if z.testzip():raise ValueError('Imported ZIP failed CRC check')
  if source.suffix.lower() in ('.gpkg','.geojson'):
   import geopandas as gpd
   f=gpd.read_file(source,rows=5)
   if f.empty or f.crs is None:raise ValueError('Manual vector has no features or missing CRS')
  if source.suffix.lower() in ('.tif','.tiff'):
   import rasterio
   with rasterio.open(source) as src:
    if not src.crs or not src.width or not src.height:raise ValueError('Raster missing georeference')
  dest=self.out/name
  if dest.exists():
   if sha(dest)!=sha(source):raise ValueError('Refusing to overwrite existing manual source')
  else:shutil.copy2(source,dest)
  if sid=='E02':
   if name not in ('E02_NLCD_2020_harrisburg.tif','E02_NLCD_2024_harrisburg.tif'):
    raise ValueError('E02 requires --name E02_NLCD_2020_harrisburg.tif or E02_NLCD_2024_harrisburg.tif')
   prior=self.records.get('E02',{}).get('files',[])
   existing={f['path']:f for f in prior}
   existing[str(dest.relative_to(self.data))]={'path':str(dest.relative_to(self.data)),
      'sha256':sha(dest),'bytes':dest.stat().st_size,'source_url':provenance}
   self.records['E02']={'status':'downloaded_unreviewed' if len(existing)==2 else 'partial_manual_import',
       'files':list(existing.values()),'captured_utc':now(),
       'notes':'Operator-selected official MRLC Annual NLCD 2020/2024; same AOI and version must be checked; never treated as independent labels.'}
   self.save()
  else:
   self.register(sid,dest,provenance,'Explicitly operator-selected manual source; check study-area/time/field eligibility independently')
  return dest

 def verify(self):
  fail=0
  for sid,r in sorted(self.records.items()):
   if r.get('status')!='downloaded_unreviewed':continue
   if 'path' in r:
    files=[r]
   elif 'files' in r:
    files=r['files']
   else:
    continue  # N05/N06 tracked in original source manifest
   for x in files:
    p=self.data/x['path'];ok=p.is_file() and sha(p)==x['sha256']
    print('OK ' if ok else 'BAD',sid,p.name)
    fail+=not ok
  return fail

def test_suite():
 import unittest
 class Tests(unittest.TestCase):
  def test_select_scenes_rejects_partial_footprints(self):
   from shapely.geometry import mapping,box
   def feature(code, footprint, cloud):
    return {'id':code,'geometry':mapping(box(*footprint)),
      'properties':{'datetime':'2020-07-11T00:00:00Z','eo:cloud_cover':cloud},
      'assets':{'red':{},'nir08':{},'qa_pixel':{}}}
   bbox=HARRISBURG
   items=[
    feature('LC08_L2SP_015033_20200711_02_T1',(-77.4,39.6,-76.85,40.22),0),
    feature('LC08_L2SP_015032_20200711_02_T1',(-77.3,39.8,-76.4,40.7),12),
    feature('LC08_L2SP_015032_20200727_02_T1',(-77.3,39.8,-76.4,40.7),18)]
   selected=Fetch.choose_pc_scenes(items,bbox,2020)
   self.assertEqual(len(selected),2)
   self.assertEqual([x['id'] for x in selected],
     ['LC08_L2SP_015032_20200711_02_T1','LC08_L2SP_015032_20200727_02_T1'])
   with self.assertRaises(ValueError):Fetch.choose_pc_scenes(items[:2],bbox,2020)
  def test_landsat_id_normalization(self):
   self.assertEqual(Fetch.planetary_item_id('LC08_L2SP_015033_20200830_20200906_02_T1_SR'),
                    'LC08_L2SP_015033_20200830_02_T1')
   self.assertEqual(Fetch.planetary_item_id('LC08_L2SP_015033_20200830_20200906_02_T1'),
                    'LC08_L2SP_015033_20200830_02_T1')
   self.assertEqual(Fetch.planetary_item_id('LC08_L2SP_015033_20200830_02_T1'),
                    'LC08_L2SP_015033_20200830_02_T1')
   with self.assertRaises(ValueError):Fetch.planetary_item_id('invalid')
  def test_fema_query_adaptively_splits_large_responses(self):
   from unittest.mock import patch
   from urllib.parse import parse_qs,urlsplit
   from shapely.geometry import mapping,box
   queried=[]
   def stub(url,limit=25):
    if url.endswith('/0?f=json'):
     return {'geometryType':'esriGeometryPolygon','fields':[
       {'name':'OBJECTID'},{'name':'DFIRM_ID'},{'name':'FLD_ZONE'}]}
    params=parse_qs(urlsplit(url).query)
    if params.get('returnIdsOnly')==['true']:
     return {'objectIds':[1,2,3],'objectIdFieldName':'OBJECTID'}
    if 'objectIds' in params:
     ids=[int(x) for x in params['objectIds'][0].split(',')]
     queried.append(len(ids))
     if len(ids)>1:raise ValueError('Response exceeds limit 70 MiB')
     return {'type':'FeatureCollection','features':[{
       'type':'Feature','properties':{'OBJECTID':ids[0],'FLD_ZONE':'AE','DFIRM_ID':'test'},
       'geometry':mapping(box(-76.5,40.0,-76.49,40.01))}]}
    raise AssertionError('Unexpected mock endpoint: '+url)
   with tempfile.TemporaryDirectory() as td,patch(__name__+'.jget',side_effect=stub):
    f=Fetch(Path(td))
    f.arcgis('D02','https://example.org/MapServer',[0],LANCASTER)
    self.assertEqual(f.records['D02']['metadata']['features'],3)
    self.assertIn(3,queried)
    self.assertEqual(queried.count(1),3)
  def test_catalog(self):self.assertEqual(len(SOURCES),11)
  def test_urls(self):
   self.assertTrue(all(v.startswith('https://') for v in MANUAL.values()))
  def test_manifest_and_verification(self):
   with tempfile.TemporaryDirectory() as td:
    p=Path(td);q=p/'a.csv';q.write_text('foo\nbar\n');f=Fetch(p)
    f.register('P02',q,'https://example.org/a.csv')
    self.assertEqual(f.verify(),0)
    q.write_text('different')
    self.assertEqual(f.verify(),1)
  def test_no_empty(self):
   with tempfile.TemporaryDirectory() as td:
    f=Fetch(Path(td));p=Path(td)/'f';p.write_text('')
    with self.assertRaises(ValueError):f.register('H02',p,'https://example.org')
  def test_cdc_svi_source_and_provenance(self):
   from unittest.mock import patch
   from urllib.parse import parse_qs, urlsplit
   features=[{'attributes':{'FIPS':f'36005{i:06d}','ST_ABBR':'NY','STCNTY':'36005',
                            'RPL_THEMES':0.5,'RPL_THEME1':0.3}} for i in range(3001)]
   def fake_json(url,limit=25):
    if '?f=json' in url and '/query?' not in url:
     return {'geometryType':'esriGeometryPolygon',
             'fields':[{'name':name} for name in ('FIPS','ST_ABBR','RPL_THEMES')]}
    q=parse_qs(urlsplit(url).query)
    if 'returnIdsOnly' in q:return {'objectIds':list(range(3001))}
    return {'features':[features[int(i)] for i in q['objectIds'][0].split(',')]}
   with tempfile.TemporaryDirectory() as td, patch.object(sys.modules[__name__], 'jget',fake_json):
    obj=Fetch(Path(td))
    obj.svi()
    self.assertEqual(obj.records['P02']['metadata']['ranking_universe'],'United States')
  def test_nlcd_manual_status(self):
   with tempfile.TemporaryDirectory() as td:
    f=Fetch(Path(td));f.nlcd()
    self.assertEqual(f.records['E02']['status'],'manual_required')
 suite=unittest.defaultTestLoader.loadTestsFromTestCase(Tests)
 return unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful()

def main(argv=None):
 a=argparse.ArgumentParser(description=__doc__)
 a.add_argument('command',choices=['list','fetch','verify','self-test','import'])
 a.add_argument('--source',action='append',choices=sorted(SOURCES))
 a.add_argument('--all',action='store_true')
 a.add_argument('--data',type=Path,default=DATA)
 a.add_argument('--file',type=Path,help='Existing GIS file for the import command')
 a.add_argument('--url',help='Original official HTTPS source URL for imported file')
 a.add_argument('--name',help='Optional exact destination filename (must match fixture requirements if used)')
 o=a.parse_args(argv)
 if o.command=='list':
  for k,v in SOURCES.items():print(f'{k}: {v}')
  return 0
 if o.command=='self-test':return 0 if test_suite() else 1
 f=Fetch(o.data)
 if o.command=='verify':return 0 if f.verify()==0 else 1
 if o.command=='import':
  if not o.source or len(o.source)!=1 or not o.file or not o.url:
   a.error('import requires exactly one --source, --file and --url')
  dest=f.import_source(o.source[0],o.file,o.url,o.name)
  print('Imported, NOT benchmark-approved:',dest);return 0
 selected=sorted(SOURCES) if o.all else (o.source or [])
 if not selected:a.error('fetch requires --source ID or --all')
 result={}
 for sid in selected:result[sid]=f.fetch(sid)
 print('RESULT:',json.dumps(result,indent=2))
 print('Acquisition records:',f.manifest)
 return 0 if all(v!='failed' for v in result.values()) else 1
if __name__=='__main__':raise SystemExit(main())
