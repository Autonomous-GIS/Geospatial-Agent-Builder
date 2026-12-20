import pandas as pd, geopandas as gpd, os, json
from shapely.geometry import Point
base=os.environ['AGENT_DATA_DIR']; d=pd.read_csv(os.path.join(base,'facilities_brooklyn.csv'),low_memory=False); g=gpd.read_file(os.path.join(base,'nta_brooklyn.gpkg'))
polys=list(g.geometry); codes=list(g.nta2020)
inside=[]; assigned_hit=[]; matched=[]; nonnull_out=[]
for i,r in d.iterrows():
 p=Point(float(r.longitude),float(r.latitude))
 hits=[codes[j] for j,poly in enumerate(polys) if poly.covers(p)] if (r.latitude!=0 and r.longitude!=0) else []
 inside.append(bool(hits)); assigned_hit.append(bool(hits) and r.nta2020 in hits); matched.append(hits[0] if hits else None)
 if r.nta2020 not in (None,'') and not hits: nonnull_out.append(i)
print('total',len(d),'zero coords',int(((d.latitude==0)&(d.longitude==0)).sum()),'inside',sum(inside),'outside valid',int((~pd.Series(inside) & (d.longitude!=0)).sum()),'valid assigned nta but no polygon',len(nonnull_out),'within but mismatch',sum(bool(inside[i]) and d.nta2020.iloc[i]!=matched[i] for i in range(len(d))))
print('unassigned NTA',d.nta2020.isna().sum(),'assigned not in boundary code rows',int(d.nta2020.isin(set(d.nta2020.dropna())-set(g.nta2020)).sum()))
print('outside valid nta values',d.loc[nonnull_out,'nta2020'].value_counts(dropna=False).to_dict())
print('all boundary coverage',sum(n>0 for n in {c:sum(x==c for x in matched) for c in codes}.values()))
print('groups distribution public etc', d.facgroup.nunique(), 'types',d.factype.nunique(),'source',d.datasource.nunique())
print('ntu mismatch rows', d.loc[[bool(inside[i]) and d.nta2020.iloc[i]!=matched[i] for i in range(len(d))],['uid','facname','nta2020']].assign(spatial=pd.Series(matched,index=d.index)).to_dict('records'))
