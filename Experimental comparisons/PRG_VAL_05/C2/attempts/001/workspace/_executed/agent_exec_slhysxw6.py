import os, sys, json, subprocess
from pathlib import Path
import pandas as pd, geopandas as gpd, fiona
out=Path(os.environ['AGENT_WORKSPACE']); inp=Path(os.environ['AGENT_DATA_DIR'])
print('deliverables',[(n,(out/n).exists(),(out/n).stat().st_size if (out/n).exists() else None) for n in ['results.csv','decision_note.md','analysis.py','test_analysis.py']])
df=pd.read_csv(out/'results.csv')
print('rows/keys',len(df),df.county_geoid.nunique(),df.county_geoid.iloc[0],df.county_geoid.iloc[-1])
print('nulls',int(df.isna().sum().sum()),'finite numerical',bool(df.select_dtypes('number').apply(lambda c: c.map(lambda x: __import__('math').isfinite(x))).all().all()),'negative length',bool((df.mapped_road_km<0).any()))
print('totals',df.mapped_road_km.sum(),df.source_county_geoid_km.sum(),df.source_minus_clipped_km.sum(),df.source_minus_clipped_km.abs().sum())
print('note word count',len((out/'decision_note.md').read_text().split()))
# County validity/overlap
c=gpd.read_file(inp/'counties.geojson'); w=c[c.STATEFP.astype(str).str.zfill(2)=='53'].copy()
print('WA counties',len(w),'valid',bool(w.geometry.is_valid.all()),'empty',int(w.geometry.is_empty.sum()),'CRS',w.crs,'unique GEOID',w.GEOID.nunique())
print('road layers/date metadata')
with fiona.open(inp/'roads_wa.gpkg',layer='roads') as src:
 print('crs',src.crs,'features',len(src),'tags',src.tags())
print('input files',[(p.name,p.stat().st_size) for p in inp.iterdir()])
r=subprocess.run([sys.executable,'-m','pytest','-q','test_analysis.py'],cwd=out,capture_output=True,text=True)
print('pytest',r.returncode,r.stdout.strip(),r.stderr.strip())