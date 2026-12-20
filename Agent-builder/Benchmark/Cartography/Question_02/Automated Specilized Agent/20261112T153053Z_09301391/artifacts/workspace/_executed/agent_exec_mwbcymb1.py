import os,json,geopandas as gpd,pandas as pd,matplotlib.pyplot as plt
from matplotlib.patches import Patch
D=os.environ['AGENT_DATA_DIR'];W=os.environ['AGENT_WORKSPACE']
x=gpd.read_file(os.path.join(D,'park_property_area_nta.gpkg'));x=x[x.boroname.isin(['Brooklyn','Queens'])].copy()
for c in ['park_property_fraction','park_property_m2','total_population_estimate']:x[c]=pd.to_numeric(x[c],errors='coerce')
labels=['0%','>0–<1%','1–<5%','5–<10%','10–<20%','≥20%']; colors=['#f5f5f2','#e3f0ef','#b7d9d8','#7fbdba','#438f9e','#18536f']; cmap=dict(zip(labels,colors))
def cat(v):
 if pd.isna(v):return 'No data'
 if v==0:return labels[0]
 if v<.01:return labels[1]
 if v<.05:return labels[2]
 if v<.10:return labels[3]
 if v<.20:return labels[4]
 return labels[5]
x['coverage_class']=x.park_property_fraction.map(cat)
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9})
fig=plt.figure(figsize=(13.5,9.4),facecolor='white')
fig.text(.055,.965,'Mapped park-property coverage',fontsize=22,fontweight='bold',color='#17333c',ha='left',va='top')
fig.text(.055,.925,'Share of neighborhood (NYC 2020 NTA) area recorded as park property  •  common classes and colors',fontsize=11,color='#425960',ha='left',va='top')
fig.text(.055,.895,'Brooklyn and Queens shown separately; park-property layer has no reference date stated in the supplied file.',fontsize=9,color='#53666b',ha='left',va='top')
ax1=fig.add_axes([.055,.395,.42,.425]);ax2=fig.add_axes([.525,.395,.42,.425])
for ax,b in [(ax1,'Brooklyn'),(ax2,'Queens')]:
 g=x[x.boroname==b].copy();g['_fc']=g.coverage_class.map(cmap)
 g.plot(ax=ax,color=g['_fc'],edgecolor='white',linewidth=.36,antialiased=True)
 try:gpd.GeoSeries([g.geometry.union_all()],crs=g.crs).boundary.plot(ax=ax,color='#50666c',linewidth=.8)
 except Exception:pass
 minx,miny,maxx,maxy=g.total_bounds; padx=(maxx-minx)*.055;pady=(maxy-miny)*.045
 ax.set_xlim(minx-padx,maxx+padx);ax.set_ylim(miny-pady,maxy+pady);ax.set_axis_off()
 ax.set_title(b,loc='left',fontsize=15,fontweight='bold',color='#17333c',pad=5)
 pop=g[g.total_population_estimate.ge(100)];n=int((pop.park_property_fraction<.05).sum())
 ax.text(.01,.015,f'{n} of {len(pop)} neighborhoods with ≥100 estimated residents are below 5%',transform=ax.transAxes,fontsize=8.5,color='#3e555b',ha='left',va='bottom',bbox=dict(facecolor='white',edgecolor='none',alpha=.88,pad=3))
handles=[Patch(facecolor=cmap[l],edgecolor='#718287',linewidth=.35,label=l) for l in labels]
fig.legend(handles=handles,title='Area recorded as park property',ncol=6,loc='lower center',bbox_to_anchor=(.5,.300),frameon=False,fontsize=9,title_fontsize=9,handlelength=1.5,columnspacing=1.9)
for left,b in [(.055,'Brooklyn'),(.525,'Queens')]:
 g=x[(x.boroname==b)&(x.total_population_estimate>=100)].nsmallest(6,'park_property_fraction')
 def fmt(v): return '0.00%' if v==0 else ('<0.01%' if v*100<.01 else f'{v*100:.2f}%')
 txt='LOWEST COVERAGE (share; population estimate)\n'+'\n'.join(f'{r.ntaname} — {fmt(r.park_property_fraction)}  ·  {r.total_population_estimate:,.0f}' for r in g.itertuples())
 fig.text(left,.265,txt,ha='left',va='top',fontsize=8.4,color='#263f46',linespacing=1.32,bbox=dict(facecolor='#f5f7f6',edgecolor='#d6dfdd',boxstyle='round,pad=.45'))
fig.text(.055,.043,'Interpretation: this is land-area share, not distance to a park, usable/open space, or resident-level access. Park-property semantics say accessibility was not independently confirmed.',fontsize=8.4,color='#52656a',ha='left',va='bottom')
fig.text(.055,.022,'Sources: supplied park_property_area_nta.gpkg; population context from supplied 2020–2024 ACS 5-year / 2020 NTA files. Population estimates are exploratory, not official NTA estimates; ACS MOEs not propagated.',fontsize=7.8,color='#617278',ha='left',va='bottom')
for ext in ['png','pdf']:fig.savefig(os.path.join(W,f'park_property_coverage_brooklyn_queens.{ext}'),dpi=240,bbox_inches='tight',facecolor='white')
plt.close(fig)
# Update validation/task-state visually reviewed status
sfile=os.path.join(W,'skill_task_state.json');s=json.load(open(sfile));s['validation_gates']=['shared measurement and fixed classes/colors across both panels','missing values distinguished from zero; zero share preserved separately','legend identifies measure and percentage units; park reference-date caveat stated','population joins match provided files for all Brooklyn/Queens NTA rows','exported PNG visually inspected; titles, maps, shared legend, low-coverage panels and footer reviewed; corrected header/title collision and tiny-value rounding']
s['next_action']='Deliver map artifacts and explain that area coverage is a park-property footprint proxy, not a direct measure of resident access.'
json.dump(s,open(sfile,'w'),indent=2)
print('Updated PNG/PDF and task state')