from pathlib import Path
import os, pandas as pd, geopandas as gpd, matplotlib.pyplot as plt, numpy as np
from matplotlib.colors import Normalize
from matplotlib.cm import ScalarMappable
out=Path(os.environ['AGENT_WORKSPACE']); root=Path(os.environ['AGENT_DATA_DIR'])
annual=pd.read_csv(out/'mapped_sites.csv')
counties=gpd.read_file(root/'counties.geojson'); counties=counties[counties.STATEFP.astype(str).str.zfill(2)=='12'].to_crs('EPSG:3086')
pts=gpd.GeoDataFrame(annual,geometry=gpd.points_from_xy(annual.longitude,annual.latitude),crs='EPSG:4326').to_crs('EPSG:3086')
cmap=plt.get_cmap('YlOrRd'); norm=Normalize(5,10,clip=True); xmin,ymin,xmax,ymax=counties.total_bounds; dx=xmax-xmin;dy=ymax-ymin
for year in [2023,2024]:
 d=pts[pts.year==year];n=len(d);avg=d.annual_mean_pm25_ug_m3.mean();lo=d.annual_mean_pm25_ug_m3.min();hi=d.annual_mean_pm25_ug_m3.max()
 fig=plt.figure(figsize=(8.2,9.4),facecolor='#fbfcfd');ax=fig.add_axes([.075,.17,.85,.63]);ax.set_facecolor('#fbfcfd')
 counties.plot(ax=ax,facecolor='#f0f3f4',edgecolor='#bcc6cb',linewidth=.55,zorder=1)
 d.plot(ax=ax,column='annual_mean_pm25_ug_m3',cmap=cmap,norm=norm,markersize=39,edgecolor='white',linewidth=.8,marker='o',zorder=3)
 ax.set_xlim(xmin-dx*.035,xmax+dx*.035);ax.set_ylim(ymin-dy*.035,ymax+dy*.035);ax.set_aspect('equal');ax.set_axis_off()
 fig.text(.075,.947,'FLORIDA  /  AIR QUALITY',fontsize=10.2,fontweight='bold',color='#586a73',ha='left',va='top')
 fig.text(.075,.912,'PM₂.₅ monitoring observations',fontsize=21,fontweight='bold',color='#182a33',ha='left',va='top')
 fig.text(.075,.875,f'{year} annual mean by monitoring site',fontsize=13,color='#41545e',ha='left',va='top')
 fig.text(.075,.841,f'{n} sites  •  site means {lo:.1f}–{hi:.1f} µg/m³  •  unweighted site average {avg:.1f} µg/m³',fontsize=9.5,color='#586a73',ha='left',va='top')
 sm=ScalarMappable(norm=norm,cmap=cmap);sm.set_array([]);cax=fig.add_axes([.19,.12,.62,.018]);cb=fig.colorbar(sm,cax=cax,orientation='horizontal',ticks=np.arange(5,10.1,1))
 cb.set_label('Annual site mean PM₂.₅ (µg/m³)',fontsize=9,labelpad=5,color='#263942');cb.ax.tick_params(labelsize=8,length=2,color='#65757d',labelcolor='#41545e');cb.outline.set_visible(False)
 fig.text(.075,.065,'Dots mark monitoring sites; county lines provide geographic context. Same color scale on both maps.',fontsize=8.3,color='#52636b',ha='left',va='top')
 fig.text(.075,.041,'Site means average daily site values across observed days; no spatial interpolation. See map_methods.md.',fontsize=8.3,color='#52636b',ha='left',va='top')
 fig.savefig(out/f'fl_pm25_{year}.png',dpi=300,facecolor=fig.get_facecolor());plt.close(fig)
print('Updated both maps')