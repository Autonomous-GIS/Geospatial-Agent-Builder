import matplotlib.pyplot as plt, matplotlib as mpl
from matplotlib.patches import Patch
from pathlib import Path
import numpy as np
W=Path(os.environ['AGENT_WORKSPACE'])
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'axes.titlesize':13})
colors=mpl.colormaps['YlGnBu'](np.linspace(.22,.90,5))
fig,axs=plt.subplots(1,2,figsize=(14,9),facecolor='white')
fig.subplots_adjust(left=.045,right=.97,top=.88,bottom=.25,wspace=.11)
entries=[('density_quintile','road_km_per_100_land_km2','Mapped road length density','km road / 100 km² land','Density quintile'),('total_length_quintile','road_length_km','Total mapped road length','km of mapped road within tract','Total-length quintile')]
# Consistent extent and county outline
bounds=t.total_bounds
padx=(bounds[2]-bounds[0])*.035; pady=(bounds[3]-bounds[1])*.025
for ax,(classcol,valcol,title,unit,legend_title) in zip(axs,entries):
    t.plot(column=classcol,ax=ax,categorical=True,cmap=mpl.colors.ListedColormap(colors),vmin=1,vmax=5,
           edgecolor='#f7f8fa',linewidth=.32,legend=False)
    t.boundary.plot(ax=ax,color='#687681',linewidth=.35,zorder=3)
    ax.set_xlim(bounds[0]-padx,bounds[2]+padx); ax.set_ylim(bounds[1]-pady,bounds[3]+pady)
    ax.set_aspect('equal'); ax.set_axis_off()
    ax.set_title(title,loc='left',fontweight='bold',pad=9,color='#142d3a')
    # Top-three tract labels for the metric shown
    top=t.nlargest(3,valcol)
    top.boundary.plot(ax=ax,color='#b54b30',linewidth=1.15,zorder=4)
    for _,q in top.iterrows():
        p=q.geometry.representative_point()
        ax.annotate(str(q['NAME']),xy=(p.x,p.y),xytext=(3,3),textcoords='offset points',fontsize=7.5,
                    color='#172b36',fontweight='bold',zorder=5,
                    bbox=dict(boxstyle='round,pad=.18',fc='white',ec='#b54b30',lw=.55,alpha=.93))
    # North indicator
    ax.annotate('N',xy=(.94,.94),xytext=(.94,.87),xycoords='axes fraction',ha='center',va='center',
                fontsize=9,fontweight='bold',arrowprops=dict(arrowstyle='-|>',color='#263c48',lw=1.2),color='#263c48')
    # empirical quintile ranges; show observed min-to-max values for each class
    groups=t.groupby(classcol)[valcol]
    patches=[]
    for k in range(1,6):
        s=groups.get_group(k)
        if valcol=='road_length_km':
            lab=f'{s.min():,.0f}–{s.max():,.0f}'
        else:
            lab=f'{s.min():,.0f}–{s.max():,.0f}'
        patches.append(Patch(facecolor=colors[k-1],edgecolor='none',label=lab))
    pos=0.265 if ax is axs[0] else 0.73
    fig.legend(handles=patches,title=legend_title+' · observed range',loc='lower center',bbox_to_anchor=(pos,.145),
               ncol=5,frameon=False,fontsize=8,title_fontsize=8,handlelength=1.35,columnspacing=.9)
fig.suptitle('Mapped road infrastructure across Coconino County census tracts',x=.045,y=.965,ha='left',
             fontsize=19,fontweight='bold',color='#112b38')
fig.text(.045,.914,'Two lenses tell different stories: land-area density highlights the Flagstaff urban core; total length is driven by vast rural tracts.',
         ha='left',fontsize=10.5,color='#344c58')
fig.text(.045,.085,'Five equal-count quantiles per panel (class ranges shown; breaks calculated separately). Red outlines/labels mark each panel’s top three tracts.',
         ha='left',fontsize=8.5,color='#344c58')
fig.text(.045,.052,'Road lines tagged to Coconino County (county_geoid 04005) were clipped to tract polygons; lengths measured in EPSG:26912. Density denominator: Census ALAND.',
         ha='left',fontsize=8.1,color='#344c58')
fig.text(.045,.024,'Source: supplied Arizona tract and roads GeoPackages. Quintiles are relative, not a shared numeric scale; see tract_road_values.csv and map_review.md.',
         ha='left',fontsize=8.1,color='#344c58')
fig.savefig(W/'coconino_road_map.png',dpi=240,bbox_inches='tight',facecolor='white')
plt.close(fig)
print('saved', (W/'coconino_road_map.png').stat().st_size)
