#!/usr/bin/env python3
"""Estimate developed-land steepness for King County using supplied rasters.

Inputs are read-only. Output results.csv in AGENT_WORKSPACE (or --output).
Land cover remains categorical and on its supplied 30 m EPSG:5070 grid.
Elevation is bilinearly warped from its geographic grid to that grid; a Horn
3x3 derivative is calculated using 30 m horizontal spacing. County membership
uses cell-center rasterization. Thresholds are inclusive degrees.
"""
import argparse, csv, json, os
from pathlib import Path
import numpy as np
import rasterio
from rasterio.features import geometry_mask, geometry_window
from rasterio.warp import transform_geom, reproject, Resampling
from rasterio.windows import Window
from shapely.geometry import shape
from pyproj import Transformer

THRESHOLDS = (15.0, 30.0)
DEVELOPED = {21, 22, 23, 24}
CELL_M2 = 900.0

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--data-dir',default=os.environ.get('AGENT_DATA_DIR','input'))
    ap.add_argument('--output',default=str(Path(os.environ.get('AGENT_WORKSPACE','.'))/'results.csv'))
    args=ap.parse_args()
    data=Path(args.data_dir)
    with open(data/'counties.geojson',encoding='utf8') as f: gj=json.load(f)
    feats=[x for x in gj['features'] if x.get('properties',{}).get('GEOID')=='53033']
    if len(feats)!=1: raise ValueError(f'Expected one King County WA feature (GEOID 53033), got {len(feats)}')
    feat=feats[0]
    with rasterio.open(data/'landcover_wa.tif') as lc, rasterio.open(data/'elevation_wa.tif') as dem:
        geom=transform_geom('OGC:CRS84',lc.crs,feat['geometry'])
        fullwin=geometry_window(lc,[geom])
        # one-cell halo allows Horn derivatives for cells on the county edge.
        c0=max(0,int(fullwin.col_off)-1); r0=max(0,int(fullwin.row_off)-1)
        c1=min(lc.width,int(fullwin.col_off+fullwin.width)+1)
        r1=min(lc.height,int(fullwin.row_off+fullwin.height)+1)
        win=Window(c0,r0,c1-c0,r1-r0)
        transform=lc.window_transform(win)
        cover=lc.read(1,window=win)
        county=geometry_mask([geom],out_shape=cover.shape,transform=transform,invert=True,all_touched=False)
        # Reproject continuous elevation only; keep categorical cover untouched.
        elev=np.full(cover.shape,np.nan,dtype='float32')
        reproject(source=rasterio.band(dem,1),destination=elev,
                  src_transform=dem.transform,src_crs=dem.crs,src_nodata=dem.nodata,
                  dst_transform=transform,dst_crs=lc.crs,dst_nodata=np.nan,
                  resampling=Resampling.bilinear,num_threads=2)
        valid=np.isfinite(elev)
        # Horn weighted central differences; require all 9 elevation samples valid.
        z=elev.astype('float64',copy=False)
        good=np.zeros(z.shape,dtype=bool)
        slope=np.full(z.shape,np.nan,dtype='float32')
        if z.shape[0]>=3 and z.shape[1]>=3:
            v=np.ones((z.shape[0]-2,z.shape[1]-2),dtype=bool)
            for dr in range(3):
                for dc in range(3): v &= valid[dr:dr+v.shape[0],dc:dc+v.shape[1]]
            a=z[:-2,:-2]; b=z[:-2,1:-1]; c=z[:-2,2:]
            d=z[1:-1,:-2]; f=z[1:-1,2:]
            g=z[2:,:-2]; h=z[2:,1:-1]; i=z[2:,2:]
            dzdx=((c+2*f+i)-(a+2*d+g))/(8.0*30.0)
            dzdy=((g+2*h+i)-(a+2*b+c))/(8.0*30.0)
            s=np.degrees(np.arctan(np.hypot(dzdx,dzdy))).astype('float32')
            target=slope[1:-1,1:-1]; target[v]=s[v]
            good[1:-1,1:-1]=v
        lcvalid=county & (cover != 0)
        dev=lcvalid & np.isin(cover,list(DEVELOPED))
        joint=lcvalid & good
        dev_joint=dev & good
        # Equal-area grid cell count statistics; areas are cell count * 900 m².
        cell_area_km2=CELL_M2/1e6
        to_m=Transformer.from_crs(lc.crs,'EPSG:5070',always_xy=True)
        county_geom=shape(transform_geom('OGC:CRS84','EPSG:5070',feat['geometry']))
        poly_area_km2=county_geom.area/1e6
        # Descriptive thirds across the projected county's east-west extent.
        xmin, _, xmax, _ = county_geom.bounds
        xcentres = transform.c + (np.arange(cover.shape[1]) + 0.5) * transform.a
        sector = np.minimum(2, np.maximum(0, ((xcentres - xmin) / (xmax - xmin) * 3).astype(int)))
        ncounty=int(county.sum()); nlc=int(lcvalid.sum()); nslope=int((county&good).sum())
        njoint=int(joint.sum()); ndev=int(dev.sum()); ndevjoint=int(dev_joint.sum())
        meta={
          'county_polygon_area_km2':poly_area_km2,
          'county_rasterized_area_km2':ncounty*cell_area_km2,
          'landcover_valid_county_area_km2':nlc*cell_area_km2,
          'slope_valid_county_area_km2':nslope*cell_area_km2,
          'joint_valid_area_km2':njoint*cell_area_km2,
          'county_landcover_coverage_pct':100*nlc/ncounty if ncounty else 0,
          'county_slope_coverage_pct':100*nslope/ncounty if ncounty else 0,
          'county_joint_coverage_pct':100*njoint/ncounty if ncounty else 0,
          'developed_area_landcover_valid_km2':ndev*cell_area_km2,
          'developed_area_slope_assessed_km2':ndevjoint*cell_area_km2,
          'developed_slope_coverage_pct':100*ndevjoint/ndev if ndev else 0,
        }
        rows=[]
        for threshold in THRESHOLDS:
            nsteep=int((dev_joint & (slope>=threshold)).sum())
            row={'threshold_deg':threshold,
                 'developed_cells_assessed':ndevjoint,
                 'developed_area_slope_assessed_km2':meta['developed_area_slope_assessed_km2'],
                 'steep_developed_cells':nsteep,
                 'steep_developed_area_km2':nsteep*cell_area_km2,
                 'steep_share_of_assessed_developed_pct':100*nsteep/ndevjoint if ndevjoint else 0,
                 'steep_share_of_all_landcover_valid_developed_pct':100*nsteep/ndev if ndev else 0,
                 'steep_developed_west_third_pct':100*int((dev_joint & (slope>=threshold) & (sector[None,:]==0)).sum())/nsteep if nsteep else 0,
                 'steep_developed_middle_third_pct':100*int((dev_joint & (slope>=threshold) & (sector[None,:]==1)).sum())/nsteep if nsteep else 0,
                 'steep_developed_east_third_pct':100*int((dev_joint & (slope>=threshold) & (sector[None,:]==2)).sum())/nsteep if nsteep else 0,
                 **meta}
            rows.append(row)
    with open(args.output,'w',newline='',encoding='utf8') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0].keys())); writer.writeheader(); writer.writerows(rows)
    print(json.dumps({'output':args.output,'rows':rows},indent=2))

if __name__=='__main__': main()
