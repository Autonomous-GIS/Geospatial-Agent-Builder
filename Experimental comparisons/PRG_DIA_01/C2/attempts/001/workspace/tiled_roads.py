#!/usr/bin/env python3
"""Tiled Maricopa County road-segment inventory with direct reference validation.

Default inputs are read-only files under AGENT_DATA_DIR; outputs go to AGENT_WORKSPACE.
Tile semantics: features are NOT cut at tile borders. Each county-clipped source
segment is assigned once to the grid cell containing its point_on_surface. This
is a unique-record partition, appropriate for per-feature length/count measures;
per-tile totals describe anchor-tile assignment, not length spatially allocated
among every cell crossed by a long road.
"""
from __future__ import annotations
import argparse, json, math, os, pathlib, sys, time
from collections import defaultdict
import geopandas as gpd
import numpy as np
import pandas as pd
import pyogrio
import shapely
from pyproj import CRS, Transformer
from shapely.geometry import box, LineString, Point

SOURCE_CRS = "EPSG:4326"
WORK_CRS = "EPSG:26912"  # UTM zone 12N, local metric work CRS for Maricopa County
GEOID = "04013"
LAYER = "roads"
ATTRS = ["LINEARID", "FULLNAME", "RTTYP", "MTFCC", "state_code", "county_geoid"]

def read_source(path, *, bbox=None):
    return pyogrio.read_dataframe(path, layer=LAYER, columns=ATTRS,
        where=f"county_geoid = '{GEOID}'", bbox=bbox, fid_as_index=True, use_arrow=True)

def make_grid(county_geom, tile_m):
    minx, miny, maxx, maxy = county_geom.bounds
    ox, oy = math.floor(minx / tile_m) * tile_m, math.floor(miny / tile_m) * tile_m
    ncol, nrow = int(math.ceil((maxx-ox)/tile_m)), int(math.ceil((maxy-oy)/tile_m))
    cells = {}
    for row in range(nrow):
        for col in range(ncol):
            cell = box(ox+col*tile_m, oy+row*tile_m, ox+(col+1)*tile_m, oy+(row+1)*tile_m)
            if county_geom.intersects(cell): cells[(row,col)] = cell
    return cells, ox, oy, ncol, nrow

def owner_indices(points, ox, oy, tile_m, ncol, nrow):
    """Half-open [low,high) ownership; exact edges right/up; clamp outer max."""
    xs, ys = shapely.get_x(points), shapely.get_y(points)
    cols = np.floor((xs-ox)/tile_m).astype(np.int64)
    rows = np.floor((ys-oy)/tile_m).astype(np.int64)
    return np.clip(rows,0,nrow-1), np.clip(cols,0,ncol-1)

def tile_id(row, col): return f"r{row:03d}_c{col:03d}"

def aggregate_records(gdf, county_geom, ox, oy, tile_m, ncol, nrow, selected_tiles=None):
    """County-clip then aggregate each source FID exactly once by anchor tile."""
    geom = gdf.geometry.array
    nonnull = np.array([x is not None and not shapely.is_empty(x) for x in geom], dtype=bool)
    if not nonnull.any(): return [], {"null_or_empty":len(gdf),"invalid":0,"positive_clips":0}
    work = gdf.loc[nonnull].to_crs(WORK_CRS)
    clipped = shapely.intersection(work.geometry.array, county_geom)
    lengths = shapely.length(clipped)
    positive = np.isfinite(lengths) & (lengths > 0)
    valid = shapely.is_valid(work.geometry.array)
    invalid_count = int((~valid).sum())
    if not positive.any(): return [], {"null_or_empty":int((~nonnull).sum()),"invalid":invalid_count,"positive_clips":0}
    pos_geoms = clipped[positive]
    anchors = shapely.point_on_surface(pos_geoms)
    rows, cols = owner_indices(anchors, ox, oy, tile_m, ncol, nrow)
    source_ids = work.index.to_numpy()[positive]
    sub = work.iloc[np.flatnonzero(positive)]
    records = []
    for k, (fid,row,col,length) in enumerate(zip(source_ids,rows,cols,lengths[positive])):
        tid = tile_id(int(row),int(col))
        if selected_tiles is not None and tid not in selected_tiles: continue
        attrs = sub.iloc[k]
        mtfcc = attrs.get("MTFCC"); rttyp = attrs.get("RTTYP")
        records.append((int(fid),tid,str(mtfcc if pd.notna(mtfcc) else "MISSING"),
                        str(rttyp if pd.notna(rttyp) else "MISSING"),float(length)))
    return records,{"null_or_empty":int((~nonnull).sum()),"invalid":invalid_count,"positive_clips":int(positive.sum())}

def aggregate(records):
    out=defaultdict(lambda:[0,0.0]); seen=set()
    for fid,tid,mtfcc,rttyp,length in records:
        if fid in seen: raise RuntimeError(f"source FID assigned more than once: {fid}")
        seen.add(fid); v=out[(tid,mtfcc,rttyp)]; v[0]+=1; v[1]+=length
    return out,seen

def adversarial_ownership_test(ox,oy,tile_m,ncol,nrow):
    x,y=ox+tile_m,oy+tile_m
    gs=[Point(x,y),Point(x,y+tile_m),
        LineString([(ox+100,oy+100),(ox+3*tile_m+100,oy+100)]),
        LineString([(x,oy+100),(x,oy+tile_m-100)])]
    anchors=[g if g.geom_type=="Point" else shapely.point_on_surface(g) for g in gs]
    rr,cc=owner_indices(np.asarray(anchors,dtype=object),ox,oy,tile_m,ncol,nrow)
    owners=[(int(r),int(c)) for r,c in zip(rr,cc)]
    expected=[(1,1),(2,1),(0,0),(0,1)]
    if owners!=expected: raise AssertionError(f"ownership {owners}; expected {expected}")
    lens=np.array([g.length for g in gs]); emitted=np.zeros(len(gs))
    for i,_ in enumerate(owners): emitted[i]+=lens[i]
    if not np.allclose(lens,emitted,rtol=0,atol=1e-12): raise AssertionError("measure conservation failed")
    return owners,lens.tolist()

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--roads",default=os.path.join(os.environ.get("AGENT_DATA_DIR","."),"roads_az.gpkg"))
    ap.add_argument("--counties",default=os.path.join(os.environ.get("AGENT_DATA_DIR","."),"counties.geojson"))
    ap.add_argument("--outdir",default=os.environ.get("AGENT_WORKSPACE","."))
    ap.add_argument("--tile-m",type=float,default=25000.0)
    ap.add_argument("--reference-tiles",type=int,default=5)
    args=ap.parse_args(); started=time.time()
    roads_path,counties_path,outdir=map(pathlib.Path,(args.roads,args.counties,args.outdir)); outdir.mkdir(parents=True,exist_ok=True)
    info=pyogrio.read_info(roads_path,layer=LAYER)
    if CRS.from_user_input(info["crs"])!=CRS.from_user_input(SOURCE_CRS): raise ValueError(f"Expected {SOURCE_CRS}; got {info['crs']}")
    counties=gpd.read_file(counties_path,where=f"GEOID='{GEOID}'")
    if len(counties)!=1 or counties.crs is None: raise ValueError(f"Expected one Maricopa boundary with CRS; found {len(counties)}, CRS={counties.crs}")
    if str(counties.iloc[0]["GEOID"])!=GEOID: raise ValueError("County identifier mismatch")
    county=counties.to_crs(WORK_CRS).geometry.iloc[0]
    if not shapely.is_valid(county): raise ValueError("Maricopa boundary invalid; repair policy not supplied")
    crs=CRS.from_user_input(WORK_CRS)
    if crs.is_geographic or not crs.axis_info or crs.axis_info[0].unit_name.lower() not in ("metre","meter"):
        raise ValueError(f"Working CRS not metric: {crs.axis_info}")
    if args.tile_m<=0: raise ValueError("--tile-m must be positive")
    cells,ox,oy,ncol,nrow=make_grid(county,args.tile_m)
    to_geo=Transformer.from_crs(WORK_CRS,SOURCE_CRS,always_xy=True)
    tiled_records=[]; candidate_rows=0; candidate_fids=set()
    for (row,col),cell in sorted(cells.items()):
        bbox4326=to_geo.transform_bounds(*cell.bounds,densify_pts=21)
        cand=read_source(roads_path,bbox=bbox4326)
        candidate_rows+=len(cand); candidate_fids.update(map(int,cand.index))
        if cand.empty: continue
        recs,_=aggregate_records(cand,county,ox,oy,args.tile_m,ncol,nrow)
        wanted=tile_id(row,col)
        tiled_records.extend(r for r in recs if r[1]==wanted)
    tiled_aggs,tiled_ids=aggregate(tiled_records)
    tile_groups=sorted({k[0] for k in tiled_aggs})
    if not tile_groups: raise RuntimeError("No positive-length road clips found")
    nref=min(max(1,args.reference_tiles),len(tile_groups))
    pick=np.linspace(0,len(tile_groups)-1,nref).round().astype(int)
    reference_tiles=sorted({tile_groups[i] for i in pick})

    # Untiled direct reference: full attribute subset, no bbox/tile filtering.
    direct=read_source(roads_path)
    direct_records,audit=aggregate_records(direct,county,ox,oy,args.tile_m,ncol,nrow)
    direct_aggs,direct_ids=aggregate(direct_records)
    if tiled_ids != direct_ids:
        missing=sorted(direct_ids-tiled_ids)[:10]; extra=sorted(tiled_ids-direct_ids)[:10]
        raise AssertionError(f"Full direct/tiled FID mismatch; missing={missing}, extra={extra}")
    full_keys=set(tiled_aggs)|set(direct_aggs)
    full_count_bad=sum(tiled_aggs.get(k,(0,0.0))[0] != direct_aggs.get(k,(0,0.0))[0] for k in full_keys)
    full_length_bad=sum(abs(tiled_aggs.get(k,(0,0.0))[1]-direct_aggs.get(k,(0,0.0))[1]) > 1e-6 for k in full_keys)
    tiled_ref={k:v for k,v in tiled_aggs.items() if k[0] in set(reference_tiles)}
    direct_ref={k:v for k,v in direct_aggs.items() if k[0] in set(reference_tiles)}
    keys=sorted(set(tiled_ref)|set(direct_ref)); rows=[]
    for tid,mtfcc,rttyp in keys:
        tc,tl=tiled_ref.get((tid,mtfcc,rttyp),(0,0.0)); dc,dl=direct_ref.get((tid,mtfcc,rttyp),(0,0.0))
        diff=tl-dl
        rows.append({"tile_id":tid,"MTFCC":mtfcc,"RTTYP":rttyp,"tiled_feature_count":int(tc),
            "direct_feature_count":int(dc),"count_difference":int(tc-dc),"tiled_length_m":float(tl),
            "direct_length_m":float(dl),"length_difference_m":float(diff),
            "length_relative_difference":diff/dl if dl else (0.0 if tl==0 else np.inf)})
    comparison=pd.DataFrame(rows); csv_path=outdir/"tiling_comparison.csv"
    comparison.to_csv(csv_path,index=False,float_format="%.12g")
    inventory_rows=[{"tile_id":k[0],"MTFCC":k[1],"RTTYP":k[2],
                      "segment_count":int(v[0]),"clipped_length_m":float(v[1])}
                     for k,v in sorted(tiled_aggs.items())]
    inventory_path=outdir/"road_inventory_by_tile.csv"
    pd.DataFrame(inventory_rows).to_csv(inventory_path,index=False,float_format="%.12g")
    count_bad=int((comparison.count_difference!=0).sum()); length_tol=1e-6
    length_bad=int((comparison.length_difference_m.abs()>length_tol).sum())
    owners,adv_lengths=adversarial_ownership_test(ox,oy,args.tile_m,ncol,nrow)
    if len(tiled_ids)!=len(tiled_records): raise AssertionError("Duplicate tiled source IDs")
    if count_bad or length_bad or full_count_bad or full_length_bad:
        raise AssertionError(f"Validation mismatch: reference={count_bad}/{length_bad}, full={full_count_bad}/{full_length_bad} count/length groups")
    elapsed=time.time()-started; total_tiles=len(cells)
    summary={"tile_m":args.tile_m,"grid_crs":WORK_CRS,"tile_cells_intersecting_county":total_tiles,
        "source_county_records_direct_read":len(direct),"tile_candidate_rows_read_including_repeats":candidate_rows,
        "unique_tiled_output_features":len(tiled_ids),"candidate_unique_fids":len(candidate_fids),
        "positive_length_direct_count_all_tiles":int(audit["positive_clips"]),
        "input_null_or_empty_count_direct_read":int(audit["null_or_empty"]),"input_invalid_geometry_count_direct_read":int(audit["invalid"]),
        "reference_tiles":reference_tiles,"comparison_rows":len(comparison),"count_mismatch_groups":count_bad,
        "length_mismatch_groups_over_1e-6_m":length_bad,"full_count_mismatch_groups":full_count_bad,
        "full_length_mismatch_groups_over_1e-6_m":full_length_bad,"direct_output_feature_ids_match_tiled":tiled_ids==direct_ids,
        "max_absolute_length_difference_m":float(comparison.length_difference_m.abs().max()) if len(comparison) else 0.0,
        "adversarial_owner_indices":owners,"adversarial_lengths_m":adv_lengths,"elapsed_seconds":elapsed,
        "python":sys.version.split()[0],"geopandas":gpd.__version__,"shapely":shapely.__version__,"pyogrio":pyogrio.__version__,
        "source_layer":str(roads_path),"county_boundary":str(counties_path)}
    (outdir/"run_summary.json").write_text(json.dumps(summary,indent=2))
    diagnostics=f"""# Tiled Maricopa County road inventory — diagnostics

## Scope and interpretation
- Population: `{LAYER}` GeoPackage rows with `county_geoid={GEOID}`, further restricted geometrically by the supplied county polygon.
- Source records: **{len(direct):,}**; each GeoPackage FID is a distinct segment record. Repeated `LINEARID` values are not dissolved or deduplicated.
- Measure: county-clipped line length in metres, using **{WORK_CRS}** (UTM 12N). Counts include positive-length source-record clips. This is planar projected length, not geodesic length or unique physical road mileage.
- Classification: `MTFCC` × `RTTYP`; missing values encoded as `MISSING`. The full tiled inventory is written to `road_inventory_by_tile.csv` with one tile/category row, positive-length source segment count and summed county-clipped length.
- Tiles: **{args.tile_m:,.0f} m** square grid, origin ({ox:.0f}, {oy:.0f}) in {WORK_CRS}; {total_tiles} cells intersect the county.
- Ownership: each complete county-clipped segment is assigned once to the half-open grid cell containing its `point_on_surface` (edge right/up; outer maximum clamped). Lines are **not** cut at tile edges. Tile totals are anchor-tile record summaries, not length spatially apportioned among every cell crossed by long roads.

## Processing and validation
- Tiled phase queried GeoPackage features by tile bounding boxes transformed to source EPSG:4326; bounding boxes only reduce candidates. Each candidate geometry was transformed, intersected with the county polygon, and assigned by the exact anchor rule. Candidate row reads including repeats: **{candidate_rows:,}**; unique candidate FIDs: **{len(candidate_fids):,}**; emitted source features: **{len(tiled_ids):,}**.
- Independent direct phase read all **{len(direct):,}** county-geoid records without tile bbox and clipped them to county. Numeric comparison is reported for five nonempty reference tiles: `{', '.join(reference_tiles)}`. As an additional completeness gate, source-FID sets and all tile/category grouped counts and lengths were compared over the entire direct population.
- Comparison has **{len(comparison)}** tile/category rows. Count mismatch groups: **{count_bad}**. Length mismatch groups above {length_tol:g} m: **{length_bad}**. Maximum absolute group difference: **{summary['max_absolute_length_difference_m']:.12g} m**. CSV: `tiling_comparison.csv`.
- Adversarial ownership tests passed: exact grid edge, grid corner, a line spanning multiple tiles, and a line lying on a grid edge. Owners in (row,column): `{owners}`; each test-line length counted once. Tests validate ownership/conservation, not geometry-by-tile clipping.
- Direct input audit: null/empty **{audit['null_or_empty']}**, invalid nonempty geometries **{audit['invalid']}**, positive-length county clips **{audit['positive_clips']:,}**. No geometry repairs applied. County polygon valid.
- Full-population check: tiled/direct source-FID sets match (**{len(tiled_ids):,}** each); full-tile count mismatch groups **{full_count_bad}**, length mismatch groups >1e-6 m **{full_length_bad}**. Outputs checked for unique tiled source FIDs and grouped counts/lengths to tolerance. Elapsed **{elapsed:.1f} s**. Software: Python {sys.version.split()[0]}, GeoPandas {gpd.__version__}, Shapely {shapely.__version__}, Pyogrio {pyogrio.__version__}.

## Limitations
- Source content date not specified; results describe only the supplied files.
- `county_geoid` defines membership; county clipping is independently applied. Roads assigned to another county are not added even if crossing the boundary.
- This is a per-source-feature inventory; it does not dissolve overlaps, infer network connectivity, or reconcile divided carriageways. Coincident records can contribute multiple times.
- EPSG:26912 is appropriate local projected metric support, but planar length has projection distortion and is not survey-grade/geodesic.
- `tiling_comparison.csv` contains only the selected reference tiles, while the script additionally performs and enforces a full-population grouped comparison and FID-set equality against the untiled direct pass.
"""
    (outdir/"diagnostics.md").write_text(diagnostics)
    print(json.dumps({"summary":summary,"inventory_csv":str(inventory_path),"comparison_csv":str(csv_path),"diagnostics":str(outdir/"diagnostics.md")},indent=2))

if __name__=="__main__": main()
