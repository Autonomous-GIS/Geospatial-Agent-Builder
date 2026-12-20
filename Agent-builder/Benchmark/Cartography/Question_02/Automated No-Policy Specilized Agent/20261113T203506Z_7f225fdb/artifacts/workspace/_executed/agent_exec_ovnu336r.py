import os, geopandas as gpd, pandas as pd, numpy as np, matplotlib.pyplot as plt
from matplotlib.patches import Patch
from matplotlib.colors import ListedColormap
D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE']; os.makedirs(W,exist_ok=True)
g=gpd.read_file(D+'/park_property_area_nta.gpkg').to_crs('EPSG:2263')
# Neighborhood groups; exact same classes in both panels.
breaks=[0,0.01,0.03,0.10,1.000001]
colors=['#d9d9d9','#f7fbff','#c6dbef','#6baed6','#2171b5']
labels=['0% (none mapped)','>0–<1%','1–<3%','3–<10%','≥10%']
g['cov_pct']=g.park_property_fraction*100
# map in miles to make common extent straightforward
fig=plt.figure(figsize=(14,10),facecolor='white')
fig.suptitle('Mapped park-property coverage by neighborhood',fontsize=19,fontweight='bold',y=.975)
fig.text(.5,.935,'Brooklyn and Queens • percent of neighborhood land area mapped as park property • same classes and map scale',ha='center',fontsize=11)
# exact same size extent in both maps, projected NYC State Plane feet
panel_w=0.43; panel_h=0.60; bottom=.285; top=.885
ax1=fig.add_axes([.045,bottom,panel_w,panel_h]); ax2=fig.add_axes([.525,bottom,panel_w,panel_h])
for ax,borough in [(ax1,'Brooklyn'),(ax2,'Queens')]:
 d=g[g.boroname==borough].copy()
 # draw categories with zeros separated
 zero=d[d.cov_pct==0]; ax.set_facecolor('#f6f6f6')
 if len(zero): zero.plot(ax=ax,color=colors[0],edgecolor='white',linewidth=.28)
 for lo,hi,col in [(0,1,colors[1]),(1,3,colors[2]),(3,10,colors[3]),(10,101,colors[4])]:
  part=d[(d.cov_pct>lo)&(d.cov_pct<hi if hi!=101 else d.cov_pct<=hi)]
  if len(part): part.plot(ax=ax,color=col,edgecolor='white',linewidth=.28)
 d.boundary.plot(ax=ax,color='#777777',linewidth=.18)
 # Common square window, identical scale across panels
 cx=(d.total_bounds[0]+d.total_bounds[2])/2; cy=(d.total_bounds[1]+d.total_bounds[3])/2
 span=19*5280
 ax.set_xlim(cx-span/2,cx+span/2); ax.set_ylim(cy-span/2,cy+span/2)
 ax.set_aspect('equal'); ax.set_axis_off()
 ax.set_title(borough,fontsize=15,fontweight='bold',pad=6)
 # geographic extent edge as no frame (no decorative north arrow)
 # borough summary and ranked inhabited lows
 valid=d[d.total_population_estimate.notna() & (d.total_population_estimate>=1000)]
 ranked=valid.sort_values('park_property_fraction').head(5)
 med=valid.park_property_fraction.median()*100
 fig.text((.045 if borough=='Brooklyn' else .525),.253,
          f'{len(d)} NTAs • inhabited-NTA median: {med:.2f}% • {sum(valid.park_property_fraction<.01)} inhabited NTAs below 1%',
          fontsize=10.3,fontweight='bold',ha='left')
 lowtxt='Lowest among NTAs with population estimate ≥1,000 (coverage; estimated residents):\n'
 lowtxt += '\n'.join(f"• {r.ntaname}: {r.cov_pct:.2f}% ({r.total_population_estimate:,.0f})" for _,r in ranked.iterrows())
 fig.text((.045 if borough=='Brooklyn' else .525),.235,lowtxt,fontsize=9.2,ha='left',va='top',linespacing=1.38)
# shared legend
handles=[Patch(facecolor=c,edgecolor='white',label=l) for c,l in zip(colors,labels)]
fig.legend(handles=handles,loc='lower center',bbox_to_anchor=(.5,.125),ncol=5,frameon=False,fontsize=9.5,title='Mapped park-property share',title_fontsize=10)
fig.text(.5,.087,'Coverage is area-based, not a measure of distance, entry, usable facilities, or resident-level access. Zero means no park property mapped in the supplied layer.',ha='center',fontsize=9)
fig.text(.5,.059,'Source: supplied park_property_area_nta.gpkg; neighborhood boundaries/coverage as supplied. Park-layer date and source not documented in accompanying files. Projected to NAD83 / NY Long Island (EPSG:2263).',ha='center',fontsize=8.3)
fig.text(.5,.036,'ACS 2020–2024 population estimates are available for some NTAs in supplied data; blanks are missing/not applicable, not zero. Percentages use the supplied park_property_fraction field.',ha='center',fontsize=8.3)
png=os.path.join(W,'brooklyn_queens_park_property_coverage.png'); fig.savefig(png,dpi=220,bbox_inches='tight'); plt.close(fig)
# table for all neighborhoods, preserving supplied fields
out=g[g.boroname.isin(['Brooklyn','Queens'])][['boroname','nta2020','ntaname','park_property_fraction','cov_pct','park_property_m2','total_population_estimate']].sort_values(['boroname','park_property_fraction'])
csv=os.path.join(W,'brooklyn_queens_park_coverage_ranked.csv'); out.to_csv(csv,index=False)
print(png,os.path.getsize(png)); print(csv,os.path.getsize(csv)); print('map rows',len(out))