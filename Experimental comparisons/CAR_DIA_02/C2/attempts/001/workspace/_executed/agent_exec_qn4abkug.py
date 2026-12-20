import geopandas as gpd, pandas as pd, numpy as np, matplotlib.pyplot as plt
from matplotlib.patches import Patch
from matplotlib.colors import ListedColormap
from pathlib import Path
import os
root=Path(os.environ['AGENT_DATA_DIR']); work=Path(os.environ['AGENT_WORKSPACE'])
tr=gpd.read_file(root/'tracts_az.gpkg',layer='tracts',where="STATEFP='04' AND COUNTYFP='005'")
data=pd.read_csv(work/'tract_road_values.csv',dtype={'GEOID':str})
mapdf=tr.merge(data,on='GEOID',how='left',validate='one_to_one')
colors=['#eff3ff','#bdd7e7','#6baed6','#3182bd','#08519c']
fig,axes=plt.subplots(1,2,figsize=(14.4,9.0),constrained_layout=False); fig.patch.set_facecolor('white')
for ax,field,qfield,title,unit,fmt in [
 (axes[0],'road_length_km_per_land_km2','density_quintile','Mapped road-feature density','km line length per km² land',lambda x:f'{x:.2f}'),
 (axes[1],'road_length_km','total_length_quintile','Total mapped road-feature length','km line length',lambda x:f'{x:,.1f}')]:
 mapdf.plot(column=qfield,categorical=True,cmap=ListedColormap(colors),ax=ax,linewidth=.5,edgecolor='#f8f8f8',legend=False)
 mapdf.boundary.plot(ax=ax,color='#8b9299',linewidth=.35,zorder=3)
 ax.set_aspect('equal'); ax.set_axis_off(); ax.set_title(title,fontsize=15,fontweight='bold',loc='left',pad=10)
 handles=[]
 for i in range(1,6):
  v=mapdf.loc[mapdf[qfield]==i,field]
  handles.append(Patch(facecolor=colors[i-1],edgecolor='#777777',linewidth=.3,label=f'Q{i}: {fmt(v.min())}–{fmt(v.max())}'))
 ax.legend(handles=handles,title=f'Quintile range\n({unit})',loc='lower left',frameon=True,framealpha=.96,facecolor='white',edgecolor='#dddddd',fontsize=9,title_fontsize=9)
 ax.text(.01,.98,'Lower density' if qfield=='density_quintile' else 'Fewer total km',transform=ax.transAxes,va='top',ha='left',fontsize=9,color='#333',bbox=dict(facecolor='white',alpha=.8,edgecolor='none',pad=2))
fig.suptitle('Coconino County, Arizona | road infrastructure by census tract',x=.5,y=.975,fontsize=19,fontweight='bold')
fig.text(.5,.925,'39 tracts • road-feature line length clipped to tracts • separate tract quintiles in each panel',ha='center',fontsize=11,color='#444')
fig.text(.5,.035,'Density = mapped line km / Census land km². Total = mapped line km. Quintile colors are ranks, not comparable values across panels.\nSource: user-supplied Arizona tract and road GeoPackages; source vintage unspecified. EPSG:26912 for lengths.',ha='center',fontsize=9,color='#4b4b4b')
fig.subplots_adjust(left=.035,right=.97,top=.88,bottom=.12,wspace=.06)
fig.savefig(work/'coconino_road_map.png',dpi=220,bbox_inches='tight',facecolor='white'); plt.close(fig)
print('re-rendered')