import os, pandas as pd, numpy as np, scipy.stats as st, subprocess, sys, json
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE']); d=Path(os.environ['AGENT_DATA_DIR'])
# Validate delivered artifact presence, csv accounting, formulas, correlation, note length.
f={x:(w/x).exists() for x in ['tract_results.csv','decision_note.md','analysis.py']}
df=pd.read_csv(w/'tract_results.csv',dtype={'GEOID':str})
paired=df[['poverty_rate_est_pct','developed_share_valid_land_pct']].dropna()
calc=st.spearmanr(paired.iloc[:,0],paired.iloc[:,1])
print('files',f,'csv rows/unique',len(df),df.GEOID.nunique(),'paired',len(paired),'rho/p',calc.statistic,calc.pvalue)
print('keys',df.acs_match.value_counts().to_dict(),df.cover_match.value_counts().to_dict())
print('valid land share max arithmetic diff',np.nanmax(abs(df.developed_share_valid_land_pct-100*df.developed_pixel_count/df.valid_land_pixel_count_excl_water)))
print('coverage min median max',df.raster_coverage_pct.min(),df.raster_coverage_pct.median(),df.raster_coverage_pct.max())
note=(w/'decision_note.md').read_text(); print('note words',len(note.split()),'script bytes',(w/'analysis.py').stat().st_size)
# Check published central claim is same from re-execution
r=subprocess.run([sys.executable,str(w/'analysis.py')],capture_output=True,text=True,env=os.environ.copy(),timeout=180)
print('rerun exit',r.returncode,'stdout',r.stdout.strip(),'stderr',r.stderr[:500])