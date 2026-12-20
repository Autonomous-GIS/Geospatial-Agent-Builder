#!/usr/bin/env python3
"""Center-cell developed-land summary and tract-to-county reconciliation.

Input: landcover_pa.tif (categorical NLCD-like codes), tracts_pa.gpkg,
counties.geojson. Set AGENT_DATA_DIR and AGENT_WORKSPACE, or pass --data-dir /
--output-dir. Developed is defined as classes 21-24; land excludes class 11
(open water). Validity comes from raster mask/nodata, not from a numeric zero.
Each raster cell is assigned by its center to at most one polygon (rasterize
tracts with deterministic GEOID order); areas are pixel counts times projected
cell area. This is a center-cell estimate, not fractional boundary overlay.
"""
import argparse, csv, json, os
from collections import Counter
import numpy as np
import fiona
import rasterio
from rasterio.features import rasterize, geometry_window
from rasterio.enums import MergeAlg
from rasterio.windows import transform as window_transform
from pyproj import Transformer
from shapely.geometry import shape, mapping
from shapely.ops import transform as geom_transform, unary_union

DEVELOPED = {21, 22, 23, 24}
OPEN_WATER = 11
SQM_PER_HECTARE = 10_000.0
SQM_PER_KM2 = 1_000_000.0
SQM_PER_ACRE = 4046.8564224

def projected_features(path, layer=None, predicate=None, target_crs=None):
    with fiona.open(path, layer=layer) as src:
        src_crs = src.crs_wkt or src.crs
        transformer = Transformer.from_crs(src_crs, target_crs, always_xy=True)
        rows=[]
        for feat in src:
            props=dict(feat['properties'])
            if predicate and not predicate(props):
                continue
            g=geom_transform(transformer.transform, shape(feat['geometry']))
            if not g.is_valid:
                raise ValueError(f"Invalid geometry: {props}")
            rows.append((props,g))
    return rows

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--data-dir',default=os.environ.get('AGENT_DATA_DIR','Data'))
    ap.add_argument('--output-dir',default=os.environ.get('AGENT_WORKSPACE','.'))
    args=ap.parse_args()
    raster_path=os.path.join(args.data_dir,'landcover_pa.tif')
    tract_path=os.path.join(args.data_dir,'tracts_pa.gpkg')
    county_path=os.path.join(args.data_dir,'counties.geojson')
    out_csv=os.path.join(args.output_dir,'tract_reconciliation.csv')
    os.makedirs(args.output_dir,exist_ok=True)
    with rasterio.open(raster_path) as ds:
        if ds.count != 1:
            raise ValueError('Expected a single-band land-cover raster')
        target_crs=ds.crs
        county=projected_features(county_path,predicate=lambda p:p.get('GEOID')=='42027',target_crs=target_crs)
        tracts=projected_features(tract_path,layer='tracts',predicate=lambda p:p.get('STATEFP')=='42' and p.get('COUNTYFP')=='027',target_crs=target_crs)
        if len(county)!=1 or not tracts:
            raise ValueError(f'Expected one Centre County geometry and its tracts; got {len(county)}, {len(tracts)}')
        county_props,county_geom=county[0]
        tracts.sort(key=lambda x:x[0]['GEOID'])
        tract_union=unary_union([g for _,g in tracts])
        vector_gap_county=float(county_geom.difference(tract_union).area)
        vector_gap_tract=float(tract_union.difference(county_geom).area)
        # Restrict work to the county geometry's raster window.
        win=geometry_window(ds,[mapping(county_geom)]+[mapping(g) for _,g in tracts])
        win=win.round_offsets().round_lengths()
        win_transform=window_transform(win,ds.transform)
        height,width=int(win.height),int(win.width)
        c_mask=rasterize([(mapping(county_geom),1)],out_shape=(height,width),transform=win_transform,fill=0,dtype='uint8',all_touched=False)>0
        labels=rasterize([(mapping(g),i+1) for i,(_,g) in enumerate(tracts)],out_shape=(height,width),transform=win_transform,fill=0,dtype='int32',all_touched=False)
        # Explicitly detect pixel-center overlap among tract polygons.
        multiplicity=rasterize([(mapping(g),1) for _,g in tracts],out_shape=(height,width),transform=win_transform,fill=0,dtype='uint16',all_touched=False,merge_alg=MergeAlg.add)
        overlap=int(np.count_nonzero(multiplicity>1))
        union=labels>0
        uncovered=int(np.count_nonzero(c_mask & ~union))
        outside=int(np.count_nonzero(union & ~c_mask))
        data=ds.read(1,window=win)
        valid=(ds.read_masks(1,window=win)>0)
        # Ensure raster nodata/mask validity is respected; zero-valued codes are not recoded.
        if ds.nodata is not None:
            valid &= data != ds.nodata
        # Tract estimates use each tract's own polygon support; do not clip them to
        # the separate county polygon, whose boundary may differ.
        ntract=len(tracts)
        counts=np.zeros((ntract,4),dtype=np.int64) # all tract support: valid, land, developed, water
        counts_in_county=np.zeros((ntract,4),dtype=np.int64) # tract cells whose centers also lie in county polygon
        for idx in range(1,ntract+1):
            m=(labels==idx) & valid
            v=data[m]
            counts[idx-1,0]=v.size
            counts[idx-1,3]=np.count_nonzero(v==OPEN_WATER)
            counts[idx-1,2]=np.count_nonzero(np.isin(v,list(DEVELOPED)))
            counts[idx-1,1]=v.size-counts[idx-1,3]
            vc=data[(labels==idx) & c_mask & valid]
            counts_in_county[idx-1]=[vc.size,vc.size-np.count_nonzero(vc==OPEN_WATER),np.count_nonzero(np.isin(vc,list(DEVELOPED))),np.count_nonzero(vc==OPEN_WATER)]
        cv=data[valid & c_mask]
        county_counts=np.array([cv.size, cv.size-np.count_nonzero(cv==OPEN_WATER), np.count_nonzero(np.isin(cv,list(DEVELOPED))),np.count_nonzero(cv==OPEN_WATER)],dtype=np.int64)
        pixel_area=float(abs(ds.transform.a*ds.transform.e-ds.transform.b*ds.transform.d))
        if pixel_area<=0: raise ValueError('Invalid pixel area')
        def record(kind,geoid,name,c):
            valid_n,land_n,dev_n,water_n=map(int,c)
            area_dev=dev_n*pixel_area
            area_land=land_n*pixel_area
            return {'record_type':kind,'GEOID':geoid,'name':name,
              'valid_pixel_count':valid_n,'land_pixel_count':land_n,'open_water_pixel_count':water_n,
              'developed_pixel_count':dev_n,'developed_area_m2':area_dev,
              'developed_area_ha':area_dev/SQM_PER_HECTARE,'developed_area_km2':area_dev/SQM_PER_KM2,
              'developed_area_acres':area_dev/SQM_PER_ACRE,'land_area_km2':area_land/SQM_PER_KM2,
              'developed_pct_of_land':(100*dev_n/land_n if land_n else None)}
        rows=[]
        for (p,_),c in zip(tracts,counts):
            rows.append(record('TRACT',p['GEOID'],p['NAMELSAD'],c))
        tract_sum=counts.sum(axis=0)
        tract_sum_in_county=counts_in_county.sum(axis=0)
        rows.append(record('TRACT_SUM','42027','Sum of full tract footprints',tract_sum))
        rows.append(record('TRACT_SUM_WITHIN_COUNTY','42027','Tract cells with centers inside county footprint',tract_sum_in_county))
        rows.append(record('COUNTY_DIRECT','42027','Direct Centre County footprint',county_counts))
        delta=tract_sum_in_county-county_counts
        diffrow=record('TRACT_SUM_WITHIN_COUNTY_MINUS_COUNTY_DIRECT','42027','Tract sum within county minus direct county',delta)
        diffrow['developed_pct_of_land']=(100*tract_sum_in_county[2]/tract_sum_in_county[1]-100*county_counts[2]/county_counts[1]) if tract_sum_in_county[1] and county_counts[1] else None
        rows.append(diffrow)
        fields=list(rows[0].keys())
        with open(out_csv,'w',newline='',encoding='utf-8') as f:
            w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
        # Compact sidecar processing evidence used by the decision note and audit.
        diagnostics={'raster':os.path.basename(raster_path),'raster_crs':str(ds.crs),'transform':list(ds.transform),
          'raster_nodata':ds.nodata,'pixel_area_m2':pixel_area,'window':{'row_off':int(win.row_off),'col_off':int(win.col_off),'height':height,'width':width},
          'county_geoid':county_props['GEOID'],'tract_count':ntract,'developed_classes':sorted(DEVELOPED),
          'land_definition':'valid land-cover cells except class 11 open water','assignment':'pixel-center point-in-polygon; all_touched=False; tract polygons are not clipped to county polygon',
          'tract_center_overlap_cells':overlap,'county_cells_without_tract_center':uncovered,'tract_center_cells_outside_county':outside,
          'county_minus_tract_union_area_km2':vector_gap_county/1e6,'tract_union_minus_county_area_km2':vector_gap_tract/1e6,'symmetric_difference_area_km2':(vector_gap_county+vector_gap_tract)/1e6,
          'tract_sum_counts':list(map(int,tract_sum)),'tract_sum_within_county_counts':list(map(int,tract_sum_in_county)),'county_direct_counts':list(map(int,county_counts)),
          'difference_counts':list(map(int,delta)),'direct_county_class_histogram':{str(int(k)):int(v) for k,v in zip(*np.unique(cv,return_counts=True))},
          'county_only_class_histogram':{str(int(k)):int(v) for k,v in zip(*np.unique(data[c_mask & ~union & valid],return_counts=True))},
          'tract_only_class_histogram':{str(int(k)):int(v) for k,v in zip(*np.unique(data[union & ~c_mask & valid],return_counts=True))},
          'sources':{'raster':os.path.basename(raster_path),'tracts':os.path.basename(tract_path),'county':os.path.basename(county_path)}}
        with open(os.path.join(args.output_dir,'reconciliation_diagnostics.json'),'w',encoding='utf-8') as f: json.dump(diagnostics,f,indent=2)
        print(json.dumps(diagnostics,indent=2))
if __name__=='__main__': main()
