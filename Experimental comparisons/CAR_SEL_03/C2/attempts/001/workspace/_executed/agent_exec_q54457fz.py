import os, numpy as np, pandas as pd
from pathlib import Path
x=pd.read_csv(Path(os.environ['AGENT_WORKSPACE'])/'map_data.csv'); v=x.below_poverty_est; pos=v>0
q=np.quantile(v,[.2,.4,.6,.8]); alt=pd.cut(v[pos],[-np.inf,*q,np.inf],labels=False,include_lowest=True)
# Quantile classes 0-4 re-index against current positives 1-5
cur=pd.Series(np.where(v[pos].le(150),0,np.where(v[pos].le(300),1,np.where(v[pos].le(520),2,np.where(v[pos].le(875),3,4)))),index=v[pos].index)
print(q,'positive classification agreement',float((alt.astype(int).to_numpy()==cur.to_numpy()).mean()),'n',pos.sum())
print('different values',x.loc[pos & (pd.Series(alt.astype(int).values,index=v[pos].index).reindex(v.index).fillna(-1).astype(int)!=cur.reindex(v.index).fillna(-2).astype(int)), ['GEOID','below_poverty_est','count_class']].to_dict('records')[:10])