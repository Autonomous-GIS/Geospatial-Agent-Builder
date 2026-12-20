import os, geopandas as gpd, pandas as pd, numpy as np
from collections import Counter
base=os.environ['AGENT_DATA_DIR']
n=gpd.read_file(os.path.join(base,'nta_brooklyn.gpkg')); s=gpd.read_file(os.path.join(base,'schools_brooklyn.gpkg')); a=gpd.read_file(os.path.join(base,'school_summary_a.gpkg')); b=gpd.read_file(os.path.join(base,'school_summary_b.gpkg'))
# assign exactly one using strict within
rec=[]
for _,r in s.iterrows():
 hit=n.loc[n.geometry.contains(r.geometry),'nta2020'].iloc[0]
 rec.append((r.ATS, hit))
calc=pd.DataFrame(rec,columns=['ATS','nta2020']).groupby('nta2020').size().rename('record_count').reset_index()
d=n[['nta2020','ntaname']].merge(a[['nta2020','school_count']].rename(columns={'school_count':'A'}),on='nta2020').merge(b[['nta2020','school_count']].rename(columns={'school_count':'B'}),on='nta2020').merge(calc,on='nta2020',how='left').fillna({'record_count':0})
d[['A','B','record_count']]=d[['A','B','record_count']].astype(int)
print('A equal direct all?',(d.A==d.record_count).all(),'n mismatches',sum(d.A!=d.record_count))
print('all B-A equals indicator A>0?',(d.B-d.A== (d.A>0).astype(int)).all())
print('A=0 count',sum(d.A==0),'B unchanged count',sum(d.B==d.A),'A positive but B same',sum((d.A>0)&(d.B==d.A)))
print('max mismatch B vs direct', (d.B-d.record_count).max(), 'min', (d.B-d.record_count).min())
print('geometry valid NTA',n.geometry.is_valid.all(),'summary geometry equal by corresponding nta: A', (n.set_index('nta2020').geometry.equals(a.set_index('nta2020').geometry)).all())
# compare geometries via equals
na=n.set_index('nta2020').geometry; ga=a.set_index('nta2020').geometry; gb=b.set_index('nta2020').geometry
print('A geom exact counts match NTA',sum(na[k].equals(ga[k]) for k in na.index),'B',sum(na[k].equals(gb[k]) for k in na.index))
print('point attributes coordinate differences',((s.geometry.x-s.Longitude).abs().max(),(s.geometry.y-s.Latitude).abs().max()),'all exact?',((s.geometry.x==s.Longitude)&(s.geometry.y==s.Latitude)).all())
print('names of discrepancies:')
print(d.loc[d.B!=d.A,['nta2020','ntaname','A','B','record_count']].to_string(index=False))
