import geopandas as gpd,pandas as pd,os,shapely
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR']);r=gpd.read_file(D/'roads_wa.gpkg',layer='roads'); a=pd.read_csv(Path(os.environ['AGENT_WORKSPACE'])/'audit.csv',dtype={'LINEARID':str})
ids=a.loc[a.linearid_n_source>1,'LINEARID'].tolist(); other=r[(r.LINEARID.astype(str).isin(ids))&(r.county_geoid!='53033')]; z=r[r.LINEARID.astype(str).isin(ids)]
print('king repeat IDs',len(ids),'other rows',len(other),'unique IDs',other.LINEARID.nunique())
checks=[]
for _,zz in z.groupby('LINEARID'):
 checks.append(len(zz)==2 and zz.geometry.iloc[0].equals(zz.geometry.iloc[1]))
print('exact same geom fraction',sum(checks),len(checks))
print('shared other counties',other.county_geoid.value_counts().to_dict())
# county duplicate IDs counts all rows
cnt=r.groupby('LINEARID').size(); print('state repeated IDs',sum(cnt>1),'rows total in repeats',sum(cnt[cnt>1]))
