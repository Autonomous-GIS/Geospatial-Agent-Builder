import os, geopandas as gpd, pandas as pd, matplotlib.pyplot as plt, numpy as np
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE']
fp=gpd.read_file(os.path.join(D,'ida_2021_lancaster_footprint.gpkg')).to_crs(26918)
tracts=gpd.read_file(os.path.join(D,'lancaster_2020_population_tracts.gpkg')).to_crs(26918)
sch=gpd.read_file(os.path.join(D,'schools_lancaster_2021.gpkg')).to_crs(26918)
u=fp.geometry.union_all()
near=tracts[tracts.intersects(u)].copy(); near['int_km2']=near.geometry.intersection(u).area/1e6; near['frac']=near.geometry.intersection(u).area/near.geometry.area; near['pop_num']=pd.to_numeric(near.P1_001N); near['est']=near.pop_num*near.frac
hits=sch[sch.intersects(u)]
q=pd.read_csv(os.path.join(D,'conestoga_gauge_daily_2021.csv')); q.date=pd.to_datetime(q.date); q=q[q.date.between('2021-08-25','2021-09-10')]
# layout
fig=plt.figure(figsize=(13,9),facecolor='white'); gs=fig.add_gridspec(2,2,height_ratios=[4.2,1.5],width_ratios=[1,0.055],hspace=.24,wspace=.03)
ax=fig.add_subplot(gs[0,0]); cax=fig.add_subplot(gs[0,1]); hx=fig.add_subplot(gs[1,:])
# subset context around map footprint
xmin,ymin,xmax,ymax=fp.total_bounds; pad=1100
ctx=tracts.cx[xmin-pad:xmax+pad,ymin-pad:ymax+pad]
ctx.plot(ax=ax,facecolor='#f3f5f7',edgecolor='#89939d',linewidth=.7,zorder=1)
# schools regional context, dots; footprints overlay
near_s=sch.cx[xmin-pad:xmax+pad,ymin-pad:ymax+pad]
near_s.plot(ax=ax,color='#f1a340',markersize=24,marker='^',edgecolor='#5b4636',linewidth=.4,zorder=3)
fp.plot(ax=ax,column='gridcode',cmap=plt.matplotlib.colors.ListedColormap(['#1676a3']),edgecolor='#083d56',linewidth=.4,alpha=.92,zorder=4)
# annotate intersected tracts with names
for _,r in near.iterrows():
 p=r.geometry.representative_point(); ax.text(p.x,p.y,str(r['NAME_x']),fontsize=7,color='#3f4d58',ha='center',va='center',zorder=2,bbox=dict(facecolor='white',alpha=.55,edgecolor='none',pad=1))
ax.set_xlim(xmin-pad,xmax+pad); ax.set_ylim(ymin-pad,ymax+pad); ax.set_aspect('equal'); ax.set_xlabel('UTM Zone 18N — metres (EPSG:26918)'); ax.set_ylabel(''); ax.set_yticks([]); ax.grid(False)
ax.set_title('Lancaster study area | supplied Ida flood footprint and context',loc='left',fontsize=13,fontweight='bold',pad=10)
ax.legend(handles=[Patch(facecolor='#1676a3',edgecolor='#083d56',label='Supplied mapped footprint (29 polygons)'),Line2D([0],[0],marker='^',color='w',markerfacecolor='#f1a340',markeredgecolor='#5b4636',markersize=8,label='School location (2020–21)')],loc='lower left',frameon=True,fontsize=8)
# scale bar 500m
bar=500; x0=xmin-pad+180; y0=ymin-pad+180
ax.plot([x0,x0+bar],[y0,y0],color='black',lw=3,zorder=5); ax.plot([x0,x0],[y0-25,y0+25],color='black',lw=1); ax.plot([x0+bar,x0+bar],[y0-25,y0+25],color='black',lw=1); ax.text(x0+bar/2,y0+65,'500 m',ha='center',fontsize=8)
# north arrow
ax.annotate('N',xy=(.96,.91),xytext=(.96,.81),xycoords='axes fraction',ha='center',va='center',arrowprops=dict(arrowstyle='-|>',lw=1.5,color='black'),fontsize=10,fontweight='bold')
# gauge plot
hx.plot(q.date,q.discharge_cfs,color='#156082',marker='o',lw=2,ms=4); hx.axvline(pd.Timestamp('2021-09-01'),color='#b33b32',ls='--',lw=1); hx.annotate('Ida period\n1 Sep',xy=(pd.Timestamp('2021-09-01'),3170),xytext=(-14,20),textcoords='offset points',fontsize=8,color='#9a302a',ha='right')
peak=q.loc[q.discharge_cfs.idxmax()]; hx.annotate(f"Daily maximum {peak.discharge_cfs:,.0f} cfs\n{peak.date:%b %d}",xy=(peak.date,peak.discharge_cfs),xytext=(18,-4),textcoords='offset points',fontsize=8,ha='left',va='center')
hx.set_title('Conestoga gauge daily discharge (provided CSV; contextual hydrograph, not local flood depth)',loc='left',fontsize=10,fontweight='bold'); hx.set_ylabel('Discharge (cfs)'); hx.set_xlabel('2021 date'); hx.grid(axis='y',alpha=.25)
fig.suptitle('HURRICANE IDA FLOODING | RETROSPECTIVE INTERNAL SCREENING MAP',x=.06,y=.98,ha='left',fontsize=15,fontweight='bold',color='#17364b')
fig.text(.06,.015,'Footprint area ≈ %.3f km²; 5 census tracts intersect. School point intersections: %d. Footprint source method/accuracy and timestamp not supplied.\nPopulation is not mapped as impacted; tract totals are contextual only. Not an official extent, damage assessment, forecast, or operational map.'%(u.area/1e6,len(hits)),fontsize=8,color='#3b4650')
out=os.path.join(W,'ida_2021_lancaster_incident_map.png'); fig.savefig(out,dpi=200,bbox_inches='tight'); plt.close(fig)
# stats
base=pd.read_csv(os.path.join(D,'conestoga_gauge_daily_2021.csv')); base['date']=pd.to_datetime(base.date)
prev=base[base.date.between('2021-08-25','2021-08-31')].discharge_cfs
stats={'footprint_km2':u.area/1e6,'footprint_polygons':len(fp),'intersected_tracts':len(near),'intersections':near[['GEOID','NAME_y','P1_001N','int_km2','frac','est']].to_dict('records'),'areaweighted_estimate':float(near.est.sum()),'schools_intersecting':len(hits),'school_names':hits.NAME.tolist(),'gauge_peak_cfs':int(peak.discharge_cfs),'gauge_peak_date':peak.date.strftime('%Y-%m-%d'),'gauge_aug25_31_median':float(prev.median()),'gauge_aug25_31_max':int(prev.max()),'gauge_sep1':int(base.loc[base.date.eq('2021-09-01'),'discharge_cfs'].iloc[0]),'gauge_sep3':int(base.loc[base.date.eq('2021-09-03'),'discharge_cfs'].iloc[0])}
print(stats); print(out)