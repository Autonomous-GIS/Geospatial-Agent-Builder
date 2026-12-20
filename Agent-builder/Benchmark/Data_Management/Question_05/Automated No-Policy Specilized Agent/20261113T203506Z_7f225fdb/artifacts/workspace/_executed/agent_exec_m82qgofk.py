import geopandas as gpd,pandas as pd,os,shapely
from shapely.geometry import Point
base=os.environ['AGENT_DATA_DIR']; df=pd.read_csv(os.path.join(base,'facilities_brooklyn.csv'),low_memory=False); g=gpd.read_file(os.path.join(base,'nta_brooklyn.gpkg'))
# point via supplied lat/lon and classify polygon
pts=[Point(x,y) for x,y in zip(df.longitude,df.latitude)]
pg=g.geometry.tolist(); codes=g.nta2020.tolist()
counts={c:0 for c in codes}; outside=0; mismatches=[]; multiple=0
for i,p in enumerate(pts):
 hits=[codes[j] for j,poly in enumerate(pg) if poly.covers(p)]
 if len(hits)==0: outside+=1
 if len(hits)>1: multiple+=1
 for c in hits: counts[c]+=1
 if hits and df.nta2020.iloc[i] not in hits:
  mismatches.append((i,df.nta2020.iloc[i],hits[0]))
print('boundaries',len(g),'Brooklyn',g.boroname.value_counts().to_dict(),'facility pts',len(df),'outside',outside,'multiple',multiple,'mismatch assigned nta2020',len(mismatches))
print('zero count neighborhoods',[(g.loc[g.nta2020==c,'ntaname'].iloc[0],c) for c,n in counts.items() if n==0])
print('per nta min/max',min(counts.values()),max(counts.values()),'total with points',sum(n>0 for n in counts.values()))
print('mismatch samples',mismatches[:12])
print('zero count list by attrs')
print(g.loc[g.nta2020.map(counts)==0,['nta2020','ntaname']].to_string(index=False))
print('coords range',df.longitude.min(),df.longitude.max(),df.latitude.min(),df.latitude.max())
print('identifiers null/duplicate uid',df.uid.isna().sum(),df.uid.duplicated().sum(),'facility name exact duplicate',df.facname.duplicated().sum(),'coord duplicates',df[['latitude','longitude']].duplicated().sum())
