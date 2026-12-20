import pandas as pd,numpy as np,re,os
import matplotlib.pyplot as plt
p=os.environ['AGENT_DATA_DIR']; w=os.environ['AGENT_WORKSPACE']; a=pd.read_csv(p+'/health_indicator_options.csv',dtype={'tractfips':str}); b=pd.read_csv(p+'/places_nyc_tracts.csv',dtype={'tractfips':str}); d=a.merge(b[['tractfips','countyname','geolocation']],on='tractfips',validate='one_to_one')
coords=d.geolocation.str.extract(r'POINT\s*\(\s*([-\d.]+)\s+([-\d.]+)\s*\)').astype(float); d['lon']=coords[0];d['lat']=coords[1]
assert d[['lon','lat']].notna().all().all()
ca=d.casthma_crudeprev.quantile(.9); cd=d.diabetes_crudeprev.quantile(.9)
d['flag']=np.select([(d.casthma_crudeprev>=ca)&(d.diabetes_crudeprev>=cd),d.casthma_crudeprev>=ca,d.diabetes_crudeprev>=cd],['Both','Asthma only','Diabetes only'],default='Neither')
colors={'Neither':'#d2d2d2','Asthma only':'#2676b8','Diabetes only':'#e07b22','Both':'#b51f32'}
fig,ax=plt.subplots(figsize=(8,9))
for k in ['Neither','Asthma only','Diabetes only','Both']:
 z=d[d.flag==k]; ax.scatter(z.lon,z.lat,s=8 if k=='Neither' else 19,c=colors[k],label=f'{k} (n={len(z)})',alpha=.75 if k=='Neither' else .9,linewidths=0,zorder=1 if k=='Neither' else 2)
for county,g in d.groupby('countyname'):
 label={'Kings':'Brooklyn','New York':'Manhattan','Richmond':'Staten Island'}.get(county,county)
 ax.text(g.lon.mean(),g.lat.mean(),label,ha='center',va='center',fontsize=8,color='#333333',bbox=dict(facecolor='white',alpha=.75,edgecolor='none',pad=1.5),zorder=4)
ax.set_title('NYC tract locations by modeled prevalence priority\nTop decile within NYC; 90th-percentile cutoff, ties included',fontsize=12)
ax.set_xlabel('Longitude');ax.set_ylabel('Latitude');ax.set_aspect('equal',adjustable='datalim'); ax.grid(True,linewidth=.4,alpha=.3)
ax.legend(loc='lower left',frameon=True,fontsize=8,title='Priority class')
fig.text(.01,.01,'Points use supplied tract geolocation; no tract or borough boundary polygons. Estimates are area-level, modeled crude prevalence.',fontsize=8)
fig.tight_layout(rect=[0,.04,1,1]); out=w+'/nyc_asthma_diabetes_priority_points.png';fig.savefig(out,dpi=180,bbox_inches='tight');print(out)
