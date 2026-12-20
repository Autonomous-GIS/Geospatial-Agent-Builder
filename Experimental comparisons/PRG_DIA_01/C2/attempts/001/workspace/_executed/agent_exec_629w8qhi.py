import os,pathlib,subprocess,pandas as pd,json
ws=pathlib.Path(os.environ['AGENT_WORKSPACE']); script=ws/'tiled_roads.py'
s=script.read_text()
s=s.replace('''    comparison=pd.DataFrame(rows); csv_path=outdir/"tiling_comparison.csv"
    comparison.to_csv(csv_path,index=False,float_format="%.12g")
''','''    comparison=pd.DataFrame(rows); csv_path=outdir/"tiling_comparison.csv"
    comparison.to_csv(csv_path,index=False,float_format="%.12g")
    inventory_rows=[{"tile_id":k[0],"MTFCC":k[1],"RTTYP":k[2],
                      "segment_count":int(v[0]),"clipped_length_m":float(v[1])}
                     for k,v in sorted(tiled_aggs.items())]
    inventory_path=outdir/"road_inventory_by_tile.csv"
    pd.DataFrame(inventory_rows).to_csv(inventory_path,index=False,float_format="%.12g")
''')
s=s.replace('''- Classification: `MTFCC` × `RTTYP`; missing values encoded as `MISSING`.
''','''- Classification: `MTFCC` × `RTTYP`; missing values encoded as `MISSING`. The full tiled inventory is written to `road_inventory_by_tile.csv` with one tile/category row, positive-length source segment count and summed county-clipped length.
''')
s=s.replace('''    print(json.dumps({"summary":summary,"comparison_csv":str(csv_path),"diagnostics":str(outdir/"diagnostics.md")},indent=2))
''','''    print(json.dumps({"summary":summary,"inventory_csv":str(inventory_path),"comparison_csv":str(csv_path),"diagnostics":str(outdir/"diagnostics.md")},indent=2))
''')
script.write_text(s)
r=subprocess.run(['python',str(script)],capture_output=True,text=True,timeout=1200)
print('exit',r.returncode,'stderr',r.stderr[-1000:])
if r.returncode==0:
 out=json.loads(r.stdout); print(json.dumps(out['summary'],indent=2)); inv=pd.read_csv(ws/'road_inventory_by_tile.csv'); cmp=pd.read_csv(ws/'tiling_comparison.csv')
 print('inventory rows',len(inv),'count sum',int(inv.segment_count.sum()),'compare rows',len(cmp),'csv nulls',int(cmp.isna().sum().sum()))
 print('files',[(n,(ws/n).stat().st_size) for n in ['tiled_roads.py','tiling_comparison.csv','diagnostics.md','road_inventory_by_tile.csv']])
