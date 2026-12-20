from pathlib import Path
import os, pandas as pd, geopandas as gpd, numpy as np, subprocess, sys, hashlib
W=Path(os.environ['AGENT_WORKSPACE']); D=Path(os.environ['AGENT_DATA_DIR'])
print('workspace',W)
for name in ['map.png','map_data.csv','decision_note.md','analysis.py']:
 p=W/name; print(name,p.exists(),p.stat().st_size if p.exists() else None)
areas=gpd.read_file(D/'tracts_az.gpkg'); raw=pd.read_csv(D/'acs_az.csv',dtype={'GEOID':'string'}); out=pd.read_csv(W/'map_data.csv',dtype={'GEOID':'string'})
print('inputs',len(areas),areas.crs,'geoids unique',areas.GEOID.is_unique,'valid',areas.geometry.is_valid.all(),'empty',areas.geometry.is_empty.sum())
print('raw rows',len(raw),'ids unique',raw.GEOID.is_unique,'state county unique examples',raw[['state','county']].drop_duplicates().shape[0])
rawp=raw[raw.GEOID.str.startswith('04019')].copy(); ag=areas[areas.GEOID.str.startswith('04019')].copy()
print('pima rows table/geo',len(rawp),len(ag),'id sets equal',set(rawp.GEOID)==set(ag.GEOID))
print('out rows/unique',len(out),out.GEOID.nunique(),'ids exact',set(out.GEOID)==set(rawp.GEOID))
merged=rawp[['GEOID','below_poverty_est','poverty_universe_est','total_population_est']].merge(out,on='GEOID',suffixes=('_src','_out'),validate='one_to_one')
for c in ['below_poverty_est','poverty_universe_est','total_population_est']:
 print(c,'all values equal',np.allclose(merged[c+'_src'],merged[c+'_out'],equal_nan=True))
print('count stats',out.below_poverty_est.describe().to_dict(),'sum',out.below_poverty_est.sum(),'missing',out.below_poverty_est.isna().sum(),'neg',out.below_poverty_est.lt(0).sum(),'fractional',((out.below_poverty_est%1)!=0).sum())
print('classes',out.count_class.value_counts(dropna=False).to_dict())
note=(W/'decision_note.md').read_text(); print('note words',len(note.split()),'contains vintage limitation', 'vintage' in note.lower())
# Execute again and report exit and outputs to verify reproducibility.
r=subprocess.run([sys.executable,str(W/'analysis.py')],capture_output=True,text=True)
print('rerun',r.returncode,r.stdout.strip(),r.stderr[-300:])
