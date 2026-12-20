import os, geopandas as gpd, matplotlib.pyplot as plt
from matplotlib.patches import Patch
W=os.environ['AGENT_WORKSPACE']; D=os.environ['AGENT_DATA_DIR']; g=gpd.read_file(D+'/park_property_area_nta.gpkg').to_crs(2263); g['cov_pct']=g.park_property_fraction*100
C=['#d9d9d9','#f7fbff','#c6dbef','#6baed6','#2171b5']; L=['0% (none mapped)','>0–1%','>1–3%','>3–10%','>10%']
def pct(x): return f'{x:.3f}%' if x<0.01 else f'{x:.2f}%'
fig=plt.figure(figsize=(14,10),facecolor='white'); fig.suptitle('Mapped park-property coverage by neighborhood',fontsize=19,fontweight='bold',y=.975)
fig.text(.5,.936,'Brooklyn and Queens • percent of neighborhood land area mapped as park property • same classes and map scale',ha='center',fontsize=11)
fig.legend(handles=[Patch(facecolor=c,edgecolor='white',label=l) for c,l in zip(C,L)],loc='upper center',bbox_to_anchor=(.5,.914),ncol=5,frameon=False,fontsize=9.2,title='Mapped park-property share',title_fontsize=9.5)
for ax,b,loc in [(fig.add_axes([.045,.285,.43,.54]),'Brooklyn',.045),(fig.add_axes([.525,.285,.43,.54]),'Queens',.525)]:
 d=g[g.boroname==b]; ax.set_facecolor('#f6f6f6'); d[d.cov_pct==0].plot(ax=ax,color=C[0],edgecolor='white',linewidth=.28)
 for lo,hi,col in [(0,1,C[1]),(1,3,C[2]),(3,10,C[3])]:
  q=d[(d.cov_pct>lo)&(d.cov_pct<=hi)]
  if len(q):q.plot(ax=ax,color=col,edgecolor='white',linewidth=.28)
 q=d[d.cov_pct>10]
 if len(q):q.plot(ax=ax,color=C[4],edgecolor='white',linewidth=.28)
 d.boundary.plot(ax=ax,color='#777777',linewidth=.18)
 bb=d.total_bounds; cx=(bb[0]+bb[2])/2; cy=(bb[1]+bb[3])/2; span=19*5280
 ax.set_xlim(cx-span/2,cx+span/2);ax.set_ylim(cy-span/2,cy+span/2);ax.set_aspect('equal');ax.set_axis_off();ax.set_title(b,fontsize=15,fontweight='bold',pad=5)
 valid=d[d.total_population_estimate.notna()&(d.total_population_estimate>=1000)]; med=valid.park_property_fraction.median()*100
 fig.text(loc,.253,f'{len(d)} NTAs • inhabited-NTA median: {med:.2f}% • {sum(valid.park_property_fraction<.01)} inhabited NTAs below 1%',fontsize=10.2,fontweight='bold',ha='left')
 ranked=valid.sort_values('park_property_fraction').head(5)
 txt='Lowest among NTAs with population estimate ≥1,000 (coverage; estimated residents):\n'+'\n'.join(f'• {r.ntaname}: {pct(r.cov_pct)} ({r.total_population_estimate:,.0f})' for _,r in ranked.iterrows())
 fig.text(loc,.235,txt,fontsize=9.0,ha='left',va='top',linespacing=1.32)
fig.text(.5,.079,'Area coverage is not distance, entry, usable facilities, or resident-level access. Zero means no park property mapped in the supplied layer.',ha='center',fontsize=8.7)
fig.text(.5,.052,'Source: supplied park_property_area_nta.gpkg; park-layer source/date not documented. Projected to NAD83 / NY Long Island (EPSG:2263).',ha='center',fontsize=8.2)
fig.text(.5,.03,'ACS 2020–2024 population estimates appear for some NTAs; blanks are missing/not applicable, not zero. Coverage percentages use supplied park_property_fraction.',ha='center',fontsize=8.2)
p= W+'/brooklyn_queens_park_property_coverage.png';fig.savefig(p,dpi=220,bbox_inches='tight');plt.close(fig)
print('refreshed',p)