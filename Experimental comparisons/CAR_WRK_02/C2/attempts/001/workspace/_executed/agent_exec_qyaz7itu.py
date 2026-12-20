import geopandas as gpd, pandas as pd, matplotlib.pyplot as plt, os
from matplotlib.colors import Normalize
from matplotlib.cm import ScalarMappable
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE']); root=Path(os.environ['AGENT_DATA_DIR'])
a=pd.read_csv(ws/'mapped_sites.csv')
counties=gpd.read_file(root/'counties.geojson'); counties['GEOID']=counties.GEOID.astype(str).str.zfill(5)
fc=counties[counties.GEOID.str.startswith('12')].to_crs('EPSG:3086')
pts=gpd.GeoDataFrame(a,geometry=gpd.points_from_xy(a.longitude,a.latitude),crs='EPSG:4326').to_crs('EPSG:3086')
b=fc.total_bounds; xp=(b[2]-b[0])*.035; yp=(b[3]-b[1])*.035
xlim=(b[0]-xp,b[2]+xp); ylim=(b[1]-yp,b[3]+yp)
norm=Normalize(0,10,clip=True); cmap=plt.get_cmap('YlOrRd')
for yr in [2023,2024]:
 sel=pts[pts.year.eq(yr)]
 fig=plt.figure(figsize=(7.4,8.1),facecolor='white')
 ax=fig.add_axes([.045,.135,.91,.635]); ax.set_facecolor('#f7f8fa')
 fc.plot(ax=ax,facecolor='#fbfbfa',edgecolor='#b8c0c8',linewidth=.48,zorder=1)
 fc.dissolve().boundary.plot(ax=ax,color='#65717b',linewidth=1.,zorder=2)
 sel.plot(ax=ax,column='annual_mean_pm25_ug_m3',cmap=cmap,norm=norm,markersize=42,edgecolor='white',linewidth=.8,alpha=.96,zorder=3)
 ax.set_xlim(xlim); ax.set_ylim(ylim); ax.set_aspect('equal'); ax.set_axis_off()
 fig.text(.075,.955,'FLORIDA  •  PM₂.₅ MONITORING',ha='left',va='top',fontsize=10.5,color='#52606b',fontweight='bold')
 fig.text(.075,.912,str(yr),ha='left',va='top',fontsize=25,color='#17232d',fontweight='bold')
 fig.text(.075,.866,'Annual mean of available daily 24-hour observations',ha='left',va='top',fontsize=11.2,color='#303b44')
 fig.text(.075,.832,f'{len(sel)} monitoring sites  ·  {int(sel.valid_days.min())}–{int(sel.valid_days.max())} observed days per site',ha='left',va='top',fontsize=9.2,color='#59656f')
 sm=ScalarMappable(norm=norm,cmap=cmap); sm.set_array([])
 cax=fig.add_axes([.20,.071,.60,.018])
 cb=fig.colorbar(sm,cax=cax,orientation='horizontal',ticks=[0,2,4,6,8,10])
 cb.set_label('Site annual mean PM₂.₅ (µg/m³, LC)',fontsize=9,labelpad=5,color='#303b44')
 cb.ax.xaxis.set_label_position('top')
 cb.ax.tick_params(labelsize=8,length=0,pad=3,colors='#4b5862'); cb.outline.set_visible(False)
 fig.text(.5,.025,'County outlines are geographic reference; point locations may overlap.',ha='center',va='bottom',fontsize=8,color='#65717b')
 fig.savefig(ws/f'fl_pm25_{yr}.png',dpi=220,facecolor='white')
 plt.close(fig)
print('rewritten')