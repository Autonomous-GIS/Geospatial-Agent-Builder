import os
from pathlib import Path
import geopandas as gpd, pandas as pd, matplotlib.pyplot as plt, matplotlib as mpl
root=Path(os.environ['AGENT_DATA_DIR']); out=Path(os.environ['AGENT_WORKSPACE'])
tracts=gpd.read_file(root/'tracts_pa.gpkg'); tr=tracts[(tracts.STATEFP=='42')&(tracts.COUNTYFP=='027')].copy(); tr['GEOID']=tr.GEOID.astype(str)
v=pd.read_csv(out/'mapped_values.csv',dtype={'GEOID':str})
pdta=tr.merge(v[['GEOID','poverty_rate_pct','developed_land_share_pct']],on='GEOID',validate='one_to_one').to_crs(5070)
outline=pdta.geometry.union_all()
spec=[('poverty_rate_pct','Estimated population below poverty','Poverty rate among poverty-universe population (%)','Blues','centre_poverty_map.png','Input estimates: acs_pa.csv'),('developed_land_share_pct','Developed-land share','Developed land-cover cells / valid land-cover cells (%)','YlGn','centre_developed_map.png','Input raster: landcover_pa.tif')]
for col,title,subtitle,cmapn,fn,source in spec:
 fig=plt.figure(figsize=(9.2,8.1),facecolor='white')
 ax=fig.add_axes([.055,.145,.89,.72]); ax.set_facecolor('#f4f6f5')
 cmap=mpl.colormaps[cmapn].copy(); cmap.set_bad('#d9d9d9')
 pdta.plot(column=col,ax=ax,cmap=cmap,norm=mpl.colors.Normalize(0,100),edgecolor='white',linewidth=.7,
           missing_kwds={'color':'#d9d9d9','edgecolor':'white','hatch':'///'})
 gpd.GeoSeries([outline],crs=pdta.crs).boundary.plot(ax=ax,color='#27323a',linewidth=1.4,zorder=4)
 mnx,mny,mxx,mxy=pdta.total_bounds; padx=(mxx-mnx)*.035; pady=(mxy-mny)*.035
 ax.set_xlim(mnx-padx,mxx+padx); ax.set_ylim(mny-pady,mxy+pady); ax.set_aspect('equal'); ax.set_axis_off()
 fig.text(.06,.955,title,ha='left',va='top',fontsize=20,fontweight='bold',color='#18232b')
 fig.text(.06,.915,'Centre County, Pennsylvania  |  Census tracts  |  tract estimates',ha='left',va='top',fontsize=10.5,color='#48545d')
 fig.text(.06,.885,subtitle,ha='left',va='top',fontsize=9.3,color='#48545d')
 sm=mpl.cm.ScalarMappable(norm=mpl.colors.Normalize(0,100),cmap=cmap); sm.set_array([])
 cax=fig.add_axes([.19,.095,.62,.016]); cb=fig.colorbar(sm,cax=cax,orientation='horizontal',ticks=[0,20,40,60,80,100]); cb.ax.tick_params(labelsize=8,length=2)
 fig.text(.06,.048,source+'  |  Tract geography: tracts_pa.gpkg  |  CRS: NAD83 / Conus Albers (EPSG:5070)',ha='left',va='bottom',fontsize=7.2,color='#53606a')
 fig.text(.06,.026,'Linear color scale 0–100%; separate legends for distinct measures. Hatched gray = no estimate.',ha='left',va='bottom',fontsize=7.2,color='#53606a')
 fig.savefig(out/fn,dpi=240,bbox_inches='tight',facecolor='white'); plt.close(fig)
# Amend note to remove outdated label claim and describe uncluttered tract boundaries.
p=out/'design_note.txt'; note=p.read_text().replace('Tract names are printed on the maps, and GEOID plus exact mapped values are in mapped_values.csv.','Maps omit tract labels to avoid crowding in the dense State College-area tracts; GEOID, tract name and exact mapped values are in mapped_values.csv. The polygon frame and shared geography support side-by-side location comparison.')
p.write_text(note)
print([(f,(out/f).stat().st_size) for f in ['centre_poverty_map.png','centre_developed_map.png','design_note.txt']])