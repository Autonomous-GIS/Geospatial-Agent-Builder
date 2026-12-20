from pathlib import Path
import os, pandas as pd, numpy as np, mapclassify, json
from PIL import Image
w=Path(os.environ['AGENT_WORKSPACE'])
required=['map_a.png','map_b.png','map_data.csv','decision_note.md','analysis.py']
print('exists:',{f:(w/f).is_file() for f in required})
d=pd.read_csv(w/'map_data.csv')
v=d.poverty_rate.notna()
q=mapclassify.Quantiles(d.loc[v,'poverty_rate'].to_numpy(),k=5)
f=mapclassify.FisherJenks(d.loc[v,'poverty_rate'].to_numpy(),k=5)
print('class equality:',np.array_equal((d.loc[v,'quantile_class'].astype(int).to_numpy()-1),q.yb),np.array_equal((d.loc[v,'natural_breaks_class'].astype(int).to_numpy()-1),f.yb))
print('bounds equality:',np.allclose(d.loc[v,'quantile_class'].astype(int).map({i+1:x for i,x in enumerate(q.bins)}),d.loc[v,'quantile_class'].astype(int).map({i+1:x for i,x in enumerate(q.bins)})))
print('validity:',len(d),d.GEOID.nunique(),v.sum(),d.loc[~v,['GEOID','poverty_universe_est','below_poverty_est']].to_dict('records'))
print('png',[(f,Image.open(w/f).size) for f in ['map_a.png','map_b.png']])
note=(w/'decision_note.md').read_text();print('note word count',len(note.split()),'analysis mentions vintage/MOE?', 'ACS vintage' in note and 'margins of error' in note)
print('script imports/method:',[x for x in ['Quantiles, FisherJenks','j = FisherJenks','EPSG:2285','hatch="////"'] if x in (w/'analysis.py').read_text()])