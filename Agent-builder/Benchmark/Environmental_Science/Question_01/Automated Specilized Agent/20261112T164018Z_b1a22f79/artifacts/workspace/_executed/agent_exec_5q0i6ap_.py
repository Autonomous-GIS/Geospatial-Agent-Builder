import os,pandas as pd,geopandas as gpd
from shapely.geometry import MultiPoint
D=os.environ['AGENT_DATA_DIR']; e=gpd.read_file(os.path.join(D,'pm25_2024_eligible_monitors.gpkg')); s=gpd.read_file(os.path.join(D,'pm25_screen_grid.gpkg')); c=pd.read_csv(os.path.join(D,'epa_pm25_2024_panjny_candidate_rows.csv')); c['site_key']=c.site_key.astype(str)
nameprefix={'New Jersey':'34','New York':'36','Pennsylvania':'42'}
mm=c[['site_key','State Name']].drop_duplicates()
print('source state code consistency:',{nm:bool(mm.loc[mm['State Name']==nm,'site_key'].str.startswith(pre).all()) for nm,pre in nameprefix.items()})
# Every eligible point has only candidate states matching prefix
ok=[]
for site in e.site_id.astype(str):
 st=mm.loc[mm.site_key==site,'State Name'].dropna().unique(); ok.append(len(st)>0 and len(set(st))==1 and st[0] in nameprefix and site.startswith(nameprefix[st[0]]))
print('eligible site state-codes agree candidate CSV:',sum(ok),'/',len(ok))
h=MultiPoint(list(zip(e.geometry.x,e.geometry.y))).convex_hull
inside=[h.covers(p) for p in s.geometry]
print('lonlat hull screen points inside/outside:',sum(inside),len(inside)-sum(inside))
