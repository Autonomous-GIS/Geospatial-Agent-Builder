import os,pathlib
p=pathlib.Path(os.environ['AGENT_WORKSPACE'])/'tiled_roads.py'
s=p.read_text()
s=s.replace('''    direct_records,audit=aggregate_records(direct,county,ox,oy,args.tile_m,ncol,nrow,set(reference_tiles))
    direct_aggs,direct_ids=aggregate(direct_records)
    tiled_ref,_=aggregate([r for r in tiled_records if r[1] in set(reference_tiles)])
''','''    direct_records,audit=aggregate_records(direct,county,ox,oy,args.tile_m,ncol,nrow)
    direct_aggs,direct_ids=aggregate(direct_records)
    if tiled_ids != direct_ids:
        missing=sorted(direct_ids-tiled_ids)[:10]; extra=sorted(tiled_ids-direct_ids)[:10]
        raise AssertionError(f"Full direct/tiled FID mismatch; missing={missing}, extra={extra}")
    full_keys=set(tiled_aggs)|set(direct_aggs)
    full_count_bad=sum(tiled_aggs.get(k,(0,0.0))[0] != direct_aggs.get(k,(0,0.0))[0] for k in full_keys)
    full_length_bad=sum(abs(tiled_aggs.get(k,(0,0.0))[1]-direct_aggs.get(k,(0,0.0))[1]) > 1e-6 for k in full_keys)
    tiled_ref={k:v for k,v in tiled_aggs.items() if k[0] in set(reference_tiles)}
    direct_ref={k:v for k,v in direct_aggs.items() if k[0] in set(reference_tiles)}
''')
s=s.replace('''    keys=sorted(set(tiled_ref)|set(direct_aggs)); rows=[]
    for tid,mtfcc,rttyp in keys:
        tc,tl=tiled_ref.get((tid,mtfcc,rttyp),(0,0.0)); dc,dl=direct_aggs.get((tid,mtfcc,rttyp),(0,0.0))
''','''    keys=sorted(set(tiled_ref)|set(direct_ref)); rows=[]
    for tid,mtfcc,rttyp in keys:
        tc,tl=tiled_ref.get((tid,mtfcc,rttyp),(0,0.0)); dc,dl=direct_ref.get((tid,mtfcc,rttyp),(0,0.0))
''')
s=s.replace('''    if count_bad or length_bad: raise AssertionError(f"Validation mismatch: {count_bad} count groups, {length_bad} length groups")
''','''    if count_bad or length_bad or full_count_bad or full_length_bad:
        raise AssertionError(f"Validation mismatch: reference={count_bad}/{length_bad}, full={full_count_bad}/{full_length_bad} count/length groups")
''')
s=s.replace('''        "length_mismatch_groups_over_1e-6_m":length_bad,
''','''        "length_mismatch_groups_over_1e-6_m":length_bad,"full_count_mismatch_groups":full_count_bad,
        "full_length_mismatch_groups_over_1e-6_m":full_length_bad,"direct_output_feature_ids_match_tiled":tiled_ids==direct_ids,
''')
s=s.replace('''- Independent direct reference phase read all **{len(direct):,}** county-geoid records without tile bbox, clipped each to county, then retained records owned by five nonempty reference tiles: `{', '.join(reference_tiles)}`. Measurements grouped by the same category and ownership rule, from the untiled full-subset read.
''','''- Independent direct phase read all **{len(direct):,}** county-geoid records without tile bbox and clipped them to county. Numeric comparison is reported for five nonempty reference tiles: `{', '.join(reference_tiles)}`. As an additional completeness gate, source-FID sets and all tile/category grouped counts and lengths were compared over the entire direct population.
''')
s=s.replace('''- Outputs checked for unique tiled source FIDs and grouped counts/lengths to tolerance. Elapsed **{elapsed:.1f} s**.''','''- Full-population check: tiled/direct source-FID sets match (**{len(tiled_ids):,}** each); full-tile count mismatch groups **{full_count_bad}**, length mismatch groups >1e-6 m **{full_length_bad}**. Outputs checked for unique tiled source FIDs and grouped counts/lengths to tolerance. Elapsed **{elapsed:.1f} s**.''')
s=s.replace('''- Comparison rows cover the selected reference tiles. The direct pass reads the full county-geoid subset, but no direct-vs-tiled numerical claim is made for unlisted tile groups.
''','''- `tiling_comparison.csv` contains only the selected reference tiles, while the script additionally performs and enforces a full-population grouped comparison and FID-set equality against the untiled direct pass.
''')
p.write_text(s)
compile(s,str(p),'exec')
print('patched',len(s))