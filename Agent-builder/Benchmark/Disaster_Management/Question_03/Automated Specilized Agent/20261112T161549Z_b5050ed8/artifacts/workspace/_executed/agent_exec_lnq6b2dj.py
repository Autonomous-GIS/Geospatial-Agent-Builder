import os,warnings
os.environ['PROJ_DATA']='/usr/share/proj'; os.environ['PROJ_LIB']='/usr/share/proj'
warnings.filterwarnings('ignore')
import geopandas as gpd, pandas as pd, numpy as np, matplotlib.pyplot as plt, matplotlib.patches as mpatches
from matplotlib.lines import Line2D
from matplotlib.backends.backend_pdf import PdfPages
from pyproj import datadir
datadir.set_data_dir('/usr/share/proj')
W=os.environ['AGENT_WORKSPACE'];D=os.environ['AGENT_DATA_DIR']
foot=gpd.read_file(os.path.join(D,'ida_2021_lancaster_footprint.gpkg')).to_crs(26918)
tract=gpd.read_file(os.path.join(D,'lancaster_2020_population_tracts.gpkg')).to_crs(26918)
sch=gpd.read_file(os.path.join(D,'schools_lancaster_2021.gpkg')).to_crs(26918)
fu=foot.geometry.union_all()
tract['pop2020']=pd.to_numeric(tract.P1_001N);tract['tract_area_km2']=tract.area/1e6;tract['footprint_km2']=tract.geometry.intersection(fu).area/1e6;tract['fraction']=tract.footprint_km2/tract.tract_area_km2;tract['estimated_pop']=tract.pop2020*tract.fraction
inter=tract[tract.footprint_km2>0].sort_values('estimated_pop',ascending=False).copy()
school_d=sch.geometry.distance(fu);school_hit=sch.geometry.intersects(fu); nearest_i=school_d.idxmin(); nearest_name=sch.loc[nearest_i,'NAME']; nearest_dist=school_d.min()
foot_km2=fu.area/1e6; total_est=inter.estimated_pop.sum(); hit_n=int(school_hit.sum())
def tract_color(v):
 if v<=0:return '#e7edf2'
 if v<=50:return '#f6c85f'
 if v<=150:return '#ef8a47'
 return '#cd3f3e'
tract['mapcolor']=tract.estimated_pop.map(tract_color)
fig=plt.figure(figsize=(13.4,8.5),facecolor='white')
fig.text(.06,.955,'HURRICANE IDA (2021)  |  LANCASTER COUNTY, PENNSYLVANIA',fontsize=17,fontweight='bold',color='#17324d')
fig.text(.06,.922,'RETROSPECTIVE INTERNAL INCIDENT MAP  •  Screening from supplied footprint and supporting files',fontsize=10.5,color='#536779')
ax1=fig.add_axes([.055,.18,.48,.68]);ax2=fig.add_axes([.56,.18,.39,.68])
tract.plot(ax=ax1,color='#e7edf2',edgecolor='white',linewidth=.35)
tract[tract.footprint_km2>0].plot(ax=ax1,color=tract.loc[tract.footprint_km2>0,'mapcolor'],edgecolor='#425466',linewidth=.6)
foot.plot(ax=ax1,color='#c92f3d',edgecolor='#7f1720',linewidth=.35,alpha=.92,zorder=5)
sch.plot(ax=ax1,color='#2b6f9c',markersize=8,marker='^',edgecolor='white',linewidth=.25,zorder=4)
ax1.set_title('County context  |  116 census tracts',loc='left',fontsize=11,fontweight='bold',color='#17324d',pad=8);ax1.set_aspect('equal');ax1.set_axis_off()
minx,miny,maxx,maxy=tract.total_bounds;ax1.set_xlim(minx-2500,maxx+2500);ax1.set_ylim(miny-2500,maxy+2500)
fx0,fy0,fx1,fy1=foot.total_bounds;padx=1050;pady=750
ax2.set_xlim(fx0-padx,fx1+padx);ax2.set_ylim(fy0-pady,fy1+pady)
local=tract.cx[fx0-padx:fx1+padx,fy0-pady:fy1+pady]
local.plot(ax=ax2,color='#e7edf2',edgecolor='white',linewidth=.5)
local[local.footprint_km2>0].plot(ax=ax2,color=local.loc[local.footprint_km2>0,'mapcolor'],edgecolor='#425466',linewidth=.65)
foot.plot(ax=ax2,color='#c92f3d',edgecolor='#7f1720',linewidth=.45,alpha=.93,zorder=5)
sch.plot(ax=ax2,color='#2b6f9c',markersize=19,marker='^',edgecolor='white',linewidth=.4,zorder=4)
ax2.set_title('Footprint detail  |  central Lancaster County',loc='left',fontsize=11,fontweight='bold',color='#17324d',pad=8);ax2.set_aspect('equal');ax2.set_axis_off()
x0,x1=ax2.get_xlim();y0,y1=ax2.get_ylim();bx=x0+.1*(x1-x0);by=y0+.055*(y1-y0)
ax2.plot([bx,bx+1000],[by,by],color='#17324d',lw=2.4,zorder=8);ax2.plot([bx,bx],[by-45,by+45],color='#17324d',lw=1.5,zorder=8);ax2.plot([bx+1000,bx+1000],[by-45,by+45],color='#17324d',lw=1.5,zorder=8);ax2.text(bx+500,by+100,'1 km',ha='center',va='bottom',fontsize=8,color='#17324d',fontweight='bold')
handles=[mpatches.Patch(facecolor='#e7edf2',edgecolor='#8897a5',label='No footprint overlap (not absence of impact)'),mpatches.Patch(facecolor='#f6c85f',label='≤50 estimated residents'),mpatches.Patch(facecolor='#ef8a47',label='51–150 estimated residents'),mpatches.Patch(facecolor='#cd3f3e',label='>150 estimated residents'),mpatches.Patch(facecolor='#c92f3d',edgecolor='#7f1720',label='Provided Ida footprint (29 polygons)'),Line2D([0],[0],marker='^',color='w',markerfacecolor='#2b6f9c',markeredgecolor='white',markersize=8,label='School point (2020–21 inventory)')]
fig.legend(handles=handles,loc='lower left',bbox_to_anchor=(.07,.08),ncol=2,frameon=False,fontsize=8.3,handlelength=1.5,columnspacing=1.5)
fig.text(.56,.105,f'Footprint area: {foot_km2:.3f} km²   |   {len(inter)} tracts intersected   |   ~{total_est:.0f} area-weighted residents*',fontsize=9.1,fontweight='bold',color='#17324d')
fig.text(.56,.076,f'No school point intersects; nearest listed point: {nearest_name}, ~{nearest_dist:.0f} m straight-line.',fontsize=8.2,color='#536779')
fig.text(.06,.025,'*Assumes uniform population within each tract; not a count of people inundated or harmed. Footprint source, method, timestamp and observed/modelled status undocumented. Not for operational use.',fontsize=7.8,color='#73343b')
fig.text(.94,.025,'CRS: NAD83 / UTM zone 18N (EPSG:26918)  •  Sources: supplied project files',fontsize=7.0,color='#536779',ha='right')
map_png=os.path.join(W,'ida_2021_lancaster_incident_map.png');map_pdf=os.path.join(W,'ida_2021_lancaster_incident_map.pdf')
fig.savefig(map_png,dpi=220,bbox_inches='tight');fig.savefig(map_pdf,bbox_inches='tight');plt.close(fig)
# gauge chart
q=pd.read_csv(os.path.join(D,'conestoga_gauge_daily_2021.csv'),parse_dates=['date']);window=q[(q.date>='2021-08-28')&(q.date<='2021-09-05')]
fig,ax=plt.subplots(figsize=(7.5,2.5));ax.plot(window.date,window.discharge_cfs,color='#246b8e',marker='o',lw=2,ms=4);ax.axvline(pd.Timestamp('2021-09-02'),color='#c92f3d',ls='--',lw=1);ax.annotate('13,800 cfs\n2 Sep 2021',xy=(pd.Timestamp('2021-09-02'),13800),xytext=(25,2),textcoords='offset points',fontsize=8,color='#8b2530',ha='left',va='bottom',arrowprops={'arrowstyle':'-','color':'#8b2530'});ax.set_ylabel('Daily discharge (cfs)\n(as supplied)',fontsize=8);ax.set_title('Provided Conestoga daily gauge series | 28 Aug–5 Sep 2021',loc='left',fontsize=10,fontweight='bold');ax.grid(axis='y',alpha=.22);ax.spines[['top','right']].set_visible(False);fig.autofmt_xdate(rotation=0);fig.tight_layout();gauge_png=os.path.join(W,'ida_2021_lancaster_gauge_window.png');fig.savefig(gauge_png,dpi=170,bbox_inches='tight');plt.close(fig)
inter[['GEOID','NAMELSAD','pop2020','tract_area_km2','footprint_km2','fraction','estimated_pop']].to_csv(os.path.join(W,'tract_exposure_screening.csv'),index=False)
print('map and chart created; area',foot_km2,'estimate',total_est,'tracts',len(inter),'school hits',hit_n,'nearest',nearest_name,nearest_dist)