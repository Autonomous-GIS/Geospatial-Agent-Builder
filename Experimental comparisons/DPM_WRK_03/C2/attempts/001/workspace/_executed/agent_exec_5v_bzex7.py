import os, pathlib, pandas as pd, geopandas as gpd, json, numpy as np, hashlib, subprocess
root=pathlib.Path(os.environ['AGENT_DATA_DIR']); ws=pathlib.Path(os.environ['AGENT_WORKSPACE'])
df=pd.read_csv(root/'hospitals.csv',dtype={'hospital_id':'string','county_fips':'string'})
a=pd.read_csv(ws/'audit.csv',dtype={'hospital_id':'string','county_fips':'string'})
g=gpd.read_file(ws/'facilities.gpkg',layer='hospitals')
# Independent acceptance/accounting checks from the assigned input files
candidate=(df.state.eq('FL') & df.county.eq('Broward') & df.county_fips.eq('12011'))
exp=candidate & df.status.str.upper().eq('OPEN')
print({'input':len(df),'audit':len(a),'expected_candidate':int(candidate.sum()),'expected_open':int(exp.sum()),'actual_audit_included':int(a.included.sum()),'gpkg_rows':len(g)})
print('ids exact ordered',g.hospital_id.tolist()==df.loc[exp,'hospital_id'].tolist())
print('audit IDs inclusion mismatch',set(a.loc[a.included,'hospital_id']) ^ set(df.loc[exp,'hospital_id']))
print('audit reasons',a.loc[candidate,'decision_reason'].value_counts().to_dict())
print('beds sums',float(df.loc[exp,'beds'].sum()),float(g.beds.sum()),'beds integer-valued',bool(np.equal(g.beds%1,0).all()))
print('source date fields', [c for c in df.columns if any(x in c.lower() for x in ['date','update','year','verified'])])
print('crs geom',g.crs, g.geometry.geom_type.value_counts().to_dict(),'bounds',g.total_bounds)
print('coordinate values equal',np.allclose(g.longitude,g.geometry.x) and np.allclose(g.latitude,g.geometry.y))
print('audit include consistency',bool((a.included == (a.county_match_broward & a.status_is_open)).all()))
print('decision note words',len((ws/'decision_note.md').read_text().split()))
print('artifact sizes',{x:(ws/x).stat().st_size for x in ['facilities.gpkg','audit.csv','decision_note.md','analysis.py']})
# quick county/context plot for visual QC
import matplotlib.pyplot as plt
co=gpd.read_file(root/'counties.geojson'); co=co[co.GEOID.astype(str).eq('12011')]
fig,ax=plt.subplots(figsize=(7,7)); co.boundary.plot(ax=ax,color='black',linewidth=.8); g.plot(ax=ax,color='#bd3028',markersize=18)
ax.set_title('Broward recorded-OPEN hospital points'); ax.set_xlabel('Longitude'); ax.set_ylabel('Latitude'); ax.set_aspect('equal'); fig.tight_layout()
fig.savefig(ws/'_qa_map.png',dpi=140); plt.close(fig)
