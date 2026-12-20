import os,json
from pathlib import Path
import pandas as pd,geopandas as gpd,matplotlib.pyplot as plt
from matplotlib.lines import Line2D
w=Path(os.environ['AGENT_WORKSPACE']);d=Path(os.environ['AGENT_DATA_DIR'])
s=pd.read_csv(w/'mapped_site_values.csv'); c=gpd.read_file(d/'counties.geojson');c['STATEFP']=c.STATEFP.astype(str).str.zfill(2); c=c[c.STATEFP=='53'].to_crs('EPSG:3857')
p=gpd.GeoDataFrame(s,geometry=gpd.points_from_xy(s.longitude,s.latitude),crs='EPSG:4326').to_crs('EPSG:3857')
fig,ax=plt.subplots(figsize=(10,9),constrained_layout=True); fig.patch.set_facecolor('#f7f8fa');ax.set_facecolor('#f7f8fa')
c.plot(ax=ax,facecolor='white',edgecolor='#c4cbd3',linewidth=.65,zorder=1)
norm=plt.Normalize(3.5,8.5,clip=True); cmap=plt.get_cmap('cividis')
for good,mk in [(True,'o'),(False,'^')]:
 g=p[(p.n_unique_dates>=.75*366)==good]; ax.scatter(g.geometry.x,g.geometry.y,c=g.mean_of_poc_means_ug_m3,cmap=cmap,norm=norm,s=100,marker=mk,edgecolors='#202a34',linewidths=.85,zorder=4)
c.dissolve().boundary.plot(ax=ax,color='#66717c',linewidth=1.1,zorder=2)
xmin,ymin,xmax,ymax=c.total_bounds; ax.set_xlim(xmin-18000,xmax+18000);ax.set_ylim(ymin-17000,ymax+85000);ax.set_aspect('equal');ax.axis('off')
ax.set_title('Washington · recorded PM₂.₅ monitoring values, 2024',loc='left',fontsize=17,fontweight='bold',pad=15,color='#1e2a36')
ax.text(.01,.985,'Site mean of 24-hour block-average records · discrete monitor locations',transform=ax.transAxes,va='top',ha='left',fontsize=10.5,color='#46515c')
sm=plt.cm.ScalarMappable(norm=norm,cmap=cmap);sm.set_array([]); cb=fig.colorbar(sm,ax=ax,orientation='vertical',fraction=.035,pad=.015,shrink=.72); cb.set_label('Mean of site POC means (µg/m³)',fontsize=10,labelpad=10);cb.ax.tick_params(labelsize=9)
h=[Line2D([0],[0],marker='o',color='none',markerfacecolor='#8b98a5',markeredgecolor='#202a34',markersize=8,label='≥75% of 2024 dates'),Line2D([0],[0],marker='^',color='none',markerfacecolor='#8b98a5',markeredgecolor='#202a34',markersize=8,label='<75% of 2024 dates')]
ax.legend(handles=h,loc='upper left',bbox_to_anchor=(.015,.88),frameon=True,framealpha=.96,facecolor='white',edgecolor='#d3d9df',fontsize=9,title='Recorded-date coverage',title_fontsize=9)
ax.text(.01,.015,'22 mapped sites · county lines for context. No interpolation; gaps are unsampled, not clean air.',transform=ax.transAxes,ha='left',va='bottom',fontsize=9,color='#46515c')
fig.savefig(w/'wa_monitor_map.png',dpi=240,bbox_inches='tight',facecolor=fig.get_facecolor());plt.close(fig)
# Consistency checks on reopened outputs
csv=pd.read_csv(w/'mapped_site_values.csv'); md=(w/'map_methods.md').read_text()
assert len(csv)==22 and csv.site_key.nunique()==22
assert csv.mean_of_poc_means_ug_m3.between(3.5,8.5).all()
assert csv.n_retained_daily_records.sum()==7711
assert csv.n_unique_dates.min()==73 and csv.n_unique_dates.max()==366
assert 'EPSG:3857' in md and '24 HOUR' in md
im=plt.imread(w/'wa_monitor_map.png'); assert im.ndim==3 and im.shape[0]>1000 and im.shape[1]>1000
st=json.loads((w/'skill_task_state.json').read_text());st['validation_gates']['csv_reopen_schema_check']='passed: 22 unique sites, 7,711 retained records; value and coverage ranges checked';st['validation_gates']['saved_png_visual_inspection']='passed after north-up projection and top-padding/layout revisions';st['next_action']='Complete; artifacts validated.';(w/'skill_task_state.json').write_text(json.dumps(st,indent=2))
print('image dimensions',im.shape,'csv rows',len(csv),'sum records',csv.n_retained_daily_records.sum(),'coverage range',csv.n_unique_dates.min(),csv.n_unique_dates.max())