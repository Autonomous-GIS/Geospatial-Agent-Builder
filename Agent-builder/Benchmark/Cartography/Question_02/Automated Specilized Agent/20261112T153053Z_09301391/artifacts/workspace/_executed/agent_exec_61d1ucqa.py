import os, json, math
import geopandas as gpd, pandas as pd, numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from matplotlib import rcParams
D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE']
os.makedirs(W,exist_ok=True)
x=gpd.read_file(os.path.join(D,'park_property_area_nta.gpkg'))
x=x[x.boroname.isin(['Brooklyn','Queens'])].copy()
for c in ['park_property_fraction','park_property_m2','total_population_estimate']:
 x[c]=pd.to_numeric(x[c],errors='coerce')
labels=['0%','>0–<1%','1–<5%','5–<10%','10–<20%','≥20%']
colors=['#f5f5f2','#e3f0ef','#b7d9d8','#7fbdba','#438f9e','#18536f']
def cat(v):
 if pd.isna(v): return 'No data'
 if v==0: return labels[0]
 if v<.01:return labels[1]
 if v<.05:return labels[2]
 if v<.10:return labels[3]
 if v<.20:return labels[4]
 return labels[5]
x['coverage_class']=x.park_property_fraction.map(cat)
color_map=dict(zip(labels,colors)); color_map['No data']='#bdbdbd'
# Map data validation and comparable population comparison
checks={}
for borough in ['Brooklyn','Queens']:
 g=x[x.boroname==borough]
 pop=g[g.total_population_estimate.ge(100)]
 pfile=gpd.read_file(os.path.join(D,'nta_population_'+borough.lower()+'.gpkg'))
 j=g[['nta2020','total_population_estimate']].merge(pfile[['nta2020','total_population_estimate']],on='nta2020',suffixes=('_map','_source'),how='outer',indicator=True)
 checks[borough]={'nta_features':int(len(g)),'valid_geometries':int(g.geometry.is_valid.sum()),'missing_park_fraction':int(g.park_property_fraction.isna().sum()),'fractions_outside_0_1':int((~g.park_property_fraction.between(0,1)).sum()),'population_join_both':int((j._merge=='both').sum()),'population_mismatches':int((j.total_population_estimate_map.fillna(-999)!=j.total_population_estimate_source.fillna(-999)).sum()),'population_ge_100_count':int(len(pop)),'below_5pct_count_ge100':int((pop.park_property_fraction<.05).sum()),'below_1pct_count_ge100':int((pop.park_property_fraction<.01).sum()),'median_coverage_pop_ge100_pct':float(pop.park_property_fraction.median()*100)}
# output complete neighborhood table
cols=['boroname','nta2020','ntaname','park_property_fraction','park_property_m2','total_population_estimate','coverage_class']
out=x[cols].copy();out['park_property_share_pct']=out.pop('park_property_fraction')*100
out=out.drop(columns=['coverage_class']).merge(x[['nta2020','coverage_class']],on='nta2020',how='left')
out=out.sort_values(['boroname','park_property_share_pct'])
csvpath=os.path.join(W,'park_property_coverage_by_neighborhood.csv');out.to_csv(csvpath,index=False)
# Figure: two aligned thematic maps, same categories/colors and legend
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9})
fig=plt.figure(figsize=(13.5,9.4),facecolor='white')
fig.text(.055,.965,'Mapped park-property coverage',fontsize=22,fontweight='bold',color='#17333c',ha='left',va='top')
fig.text(.055,.925,'Share of neighborhood (NYC 2020 NTA) area recorded as park property  •  common classes and colors',fontsize=11,color='#425960',ha='left',va='top')
fig.text(.055,.895,'Brooklyn and Queens shown separately; park-property layer has no reference date stated in the supplied file.',fontsize=9,color='#53666b',ha='left',va='top')
ax1=fig.add_axes([.055,.382,.42,.485]); ax2=fig.add_axes([.525,.382,.42,.485])
for ax,borough in [(ax1,'Brooklyn'),(ax2,'Queens')]:
 g=x[x.boroname==borough].copy()
 g['_color']=g.coverage_class.map(color_map)
 g.plot(ax=ax,color=g['_color'],edgecolor='#ffffff',linewidth=.36, antialiased=True)
 # dark outer edge from union of the neighborhood geometries
 try:
  outline=g.geometry.unary_union
  gpd.GeoSeries([outline],crs=g.crs).boundary.plot(ax=ax,color='#50666c',linewidth=.8)
 except Exception: pass
 minx,miny,maxx,maxy=g.total_bounds
 padx=(maxx-minx)*.055; pady=(maxy-miny)*.045
 ax.set_xlim(minx-padx,maxx+padx); ax.set_ylim(miny-pady,maxy+pady)
 ax.set_aspect('equal',adjustable='box');ax.set_axis_off()
 ax.set_title(borough,loc='left',fontsize=15,fontweight='bold',color='#17333c',pad=8)
 # Subtle count annotation
 pop=g[g.total_population_estimate.ge(100)]
 n=int((pop.park_property_fraction<.05).sum())
 ax.text(.01,.015,f'{n} of {len(pop)} neighborhoods with ≥100 estimated residents are below 5%',transform=ax.transAxes,fontsize=8.5,color='#3e555b',ha='left',va='bottom',bbox=dict(facecolor='white',edgecolor='none',alpha=.86,pad=3))
# shared legend
handles=[Patch(facecolor=color_map[l],edgecolor='#718287',linewidth=.35,label=l) for l in labels]
fig.legend(handles=handles,title='Area recorded as park property',ncol=6,loc='lower center',bbox_to_anchor=(.5,.300),frameon=False,fontsize=9,title_fontsize=9,handlelength=1.5,columnspacing=1.9)
# low-value lists bottom
for left,borough in [(.055,'Brooklyn'),(.525,'Queens')]:
 g=x[(x.boroname==borough)&(x.total_population_estimate>=100)].nsmallest(6,'park_property_fraction')
 txt='LOWEST COVERAGE (share; population estimate)\n'+'\n'.join(f"{r.ntaname} — {100*r.park_property_fraction:.2f}%  ·  {r.total_population_estimate:,.0f}" for r in g.itertuples())
 fig.text(left,.265,txt,ha='left',va='top',fontsize=8.4,color='#263f46',linespacing=1.32, bbox=dict(facecolor='#f5f7f6',edgecolor='#d6dfdd',boxstyle='round,pad=.45'))
fig.text(.055,.043,'Interpretation: this is land-area share, not distance to a park, usable/open space, or resident-level access. Park-property semantics say accessibility was not independently confirmed.',fontsize=8.4,color='#52656a',ha='left',va='bottom')
fig.text(.055,.022,'Sources: supplied park_property_area_nta.gpkg; population context from supplied 2020–2024 ACS 5-year / 2020 NTA files. Population estimates are exploratory, not official NTA estimates; ACS MOEs not propagated.',fontsize=7.8,color='#617278',ha='left',va='bottom')
fig.savefig(os.path.join(W,'park_property_coverage_brooklyn_queens.png'),dpi=240,bbox_inches='tight',facecolor='white')
fig.savefig(os.path.join(W,'park_property_coverage_brooklyn_queens.pdf'),bbox_inches='tight',facecolor='white')
plt.close(fig)
# Bottom 8 lists for precise text, and substantive task record
summary={'objective':'Create directly comparable choropleths of mapped park-property area share for Brooklyn and Queens 2020 NTAs; identify low-coverage neighborhoods and bound claims about residents’ access.','definitions':{'mapped_measure':'park_property_fraction: mapped park-property area / NTA area; shown as percent','population_context':'total_population_estimate from supplied exploratory tract-to-NTA estimates; use >=100 only to separate inhabited neighborhoods from unpopulated/special-purpose units in screening summaries','coverage_screen':'<5% marked as a descriptive screening threshold, not a service standard','geography':'NYC 2020 Neighborhood Tabulation Areas, Brooklyn and Queens','time_support':'park-property layer reference period unspecified; population context ACS 2020–2024 5-year estimates'},'method':'Two-panel choropleth with shared fixed percentage classes (0, >0–<1, 1–<5, 5–<10, 10–<20, >=20), lightness-ordered sequential colors; common legend. Neighborhood area is the mapping unit.','inputs':[{'path':os.path.join(D,'park_property_area_nta.gpkg'),'fields':['boroname','nta2020','ntaname','park_property_m2','park_property_fraction','total_population_estimate','geometry'],'units':'fraction and m²; population persons','provenance':'supplied input; semantics explicitly say property area, not independently confirmed accessible park space'}, {'path':os.path.join(D,'nta_population_brooklyn.gpkg'),'path_queens':os.path.join(D,'nta_population_queens.gpkg'),'metadata':'supplied *.metadata.json; ACS 2020–2024 5-year, NYC DCP 2020 NTA crosswalk; exploratory, MOEs not propagated'}],'verified_evidence':{'checks':checks,'population_join':'All 69 Brooklyn and 82 Queens NTA codes matched the supplied population files, with exact equality of the total-population estimates including nulls.','spatial':'All mapped Brooklyn/Queens geometries valid; no missing/out-of-range park_property_fraction values.','park_values':'Mapped fractions are within [0,1]; park-property coverage values and NTA geometry are carried from the supplied joined dataset.'},'artifacts':[os.path.join(W,'park_property_coverage_brooklyn_queens.png'),os.path.join(W,'park_property_coverage_brooklyn_queens.pdf'),csvpath],'completed_operations':['inspected source columns and metadata','checked unique NTA codes and valid geometries','checked park share coverage domain and population joins','classified both boroughs using common thresholds','created PNG/PDF comparison map and full neighborhood CSV'],'unresolved_assumptions':['park-property layer’s reference date is unspecified','no independent park-accessibility/entrance/network, park quality, open-hours, or resident-level exposure data','no ACS sampling margins of error propagated'],'validation_gates':['common units/classes/colors in both maps','missing values distinguished from zero','legend units and extent/time caveat stated','population joins checked against separate provided inputs','exported map to be visually inspected before delivery'],'next_action':'Visually inspect exported map, then report low areas and limits on access inference.'}
statepath=os.path.join(W,'skill_task_state.json');json.dump(summary,open(statepath,'w'),indent=2)
print(json.dumps({'checks':checks,'bottom8':{b:x[(x.boroname==b)&(x.total_population_estimate>=100)].nsmallest(8,'park_property_fraction')[['ntaname','park_property_fraction','total_population_estimate']].assign(park_property_pct=lambda d:d.park_property_fraction*100).drop(columns='park_property_fraction').to_dict('records') for b in ['Brooklyn','Queens']},'artifacts':[os.path.basename(f) for f in [os.path.join(W,'park_property_coverage_brooklyn_queens.png'),os.path.join(W,'park_property_coverage_brooklyn_queens.pdf'),csvpath,statepath]]},indent=2))