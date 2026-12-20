import pandas as pd, geopandas as gpd, os, numpy as np
b=os.environ['AGENT_DATA_DIR']; tr=gpd.read_file(b+'/tracts_wa.gpkg'); tr['GEOID']=tr.GEOID.astype(str).str.zfill(11); king=tr[(tr.STATEFP=='53')&(tr.COUNTYFP=='033')].copy().to_crs(32610); king['GEOID']=king.GEOID.astype(str).str.zfill(11)
a=pd.read_csv(b+'/acs_wa.csv',dtype={'GEOID':str}); a['GEOID']=a.GEOID.str.zfill(11); p=king[['GEOID']].merge(a[['GEOID','total_population_est']],on='GEOID').total_population_est
h=pd.read_csv(b+'/hospitals.csv'); op=h[h.status=='OPEN']; print('open all',len(op),'WA',sum(op.state=='WA'),'coords invalid',op[['latitude','longitude']].isna().any(axis=1).sum())
print('King status/type',h[(h.state=='WA')&(h.county=='King')].status.value_counts().to_dict(),h[(h.state=='WA')&(h.county=='King')&(h.status=='OPEN')].type.value_counts().to_dict())
