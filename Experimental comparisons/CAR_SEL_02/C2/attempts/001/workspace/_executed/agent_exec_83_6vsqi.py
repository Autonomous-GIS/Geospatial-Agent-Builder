import os,json
from pathlib import Path
import pandas as pd, geopandas as gpd, matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap, BoundaryNorm
from matplotlib.patches import Patch
out=Path(os.environ['AGENT_WORKSPACE']); root=Path(os.environ['AGENT_DATA_DIR'])
vals=pd.read_csv(out/'mapped_values.csv',dtype={'GEOID':str})
c=gpd.read_file(root/'counties.geojson'); c=c[c.STATEFP.astype(str).str.zfill(2).eq('48')].copy(); c['GEOID']=c.GEOID.astype(str).str.zfill(5)
g=c.merge(vals,on='GEOID',validate='one_to_one').to_crs('EPSG:3083')
g['rate_class']=0
r=g.open_records_per_100k
conditions=[(r==0),((r>0)&(r<1)),((r>=1)&(r<3)),((r>=3)&(r<6)),((r>=6)&(r<12)),((r>=12)&(r<25)),(r>=25)]
g['rate_class']=__import__('numpy').select(conditions,[0,1,2,3,4,5,6],default=-1).astype(int)
assert (g.rate_class>=0).all() and g.rate_class.nunique()==7
# Verify categories semantically
labels=['0','>0–<1','1–<3','3–<6','6–<12','12–<25','25–81']
colors=['#f1f3f5','#fff0c2','#fdd17e','#f9a25b','#ed6a43','#c93635','#762a4e']
print('rate class counts',g.rate_class.value_counts().sort_index().to_dict())
# Same designed layout, categorical values ensure zero receives its own class.
minx,miny,maxx,maxy=g.total_bounds; padx=(maxx-minx)*.035; pady=(maxy-miny)*.035
ext=(minx-padx,maxx+padx,miny-pady,maxy+pady)
count_bounds=[0,1,2,4,7,18,81]; count_labels=['0','1','2–3','4–6','7–17','18–80']; count_colors=['#f1f3f5','#d7e7f2','#a9cde2','#72add0','#3887b5','#14527a']
fig,axes=plt.subplots(1,2,figsize=(14.2,8.0),facecolor='white')
for ax,col,cmap,norm,title,subtitle,legend_labels,legend_colors,unit in [
 (axes[0],'open_records',ListedColormap(count_colors),BoundaryNorm(count_bounds,len(count_colors),clip=True),'Open-record count','Count per county',count_labels,count_colors,'facilities'),
 (axes[1],'rate_class',ListedColormap(colors),BoundaryNorm([-0.5,.5,1.5,2.5,3.5,4.5,5.5,6.5],len(colors)),'Open records per 100,000 residents','2024 population denominator',labels,colors,'per 100,000')]:
 g.plot(ax=ax,column=col,cmap=cmap,norm=norm,edgecolor='white',linewidth=.34,zorder=1)
 g.dissolve().boundary.plot(ax=ax,color='#34495e',linewidth=.9,zorder=2)
 ax.set_xlim(ext[0],ext[1]); ax.set_ylim(ext[2],ext[3]); ax.set_aspect('equal'); ax.axis('off')
 ax.set_title(title,fontsize=14,fontweight='bold',color='#183247',loc='left',pad=6)
 ax.text(0,1.005,subtitle,transform=ax.transAxes,ha='left',va='bottom',fontsize=9,color='#53636d')
 patches=[Patch(facecolor=color,label=label,edgecolor='white') for color,label in zip(legend_colors,legend_labels)]
 ax.legend(handles=patches,title=unit,loc='lower left',ncol=2,frameon=True,framealpha=.97,fontsize=8,title_fontsize=8,borderpad=.55,labelspacing=.35,columnspacing=.85)
fig.suptitle('Texas county hospital-record comparison',x=.06,y=.97,ha='left',fontsize=19,fontweight='bold',color='#183247')
fig.text(.06,.925,'Only records marked OPEN are counted; all supplied facility types are retained. The rate is open records ÷ 2024 county population × 100,000.',fontsize=10,color='#455a64')
fig.text(.06,.025,'Sources: supplied hospitals.csv, county_population.csv (2024), and counties.geojson. Counts are registered records, not capacity or access.\nCounty rates can be unstable in sparsely populated counties; cross-border use, completeness, status, and facility eligibility are not independently verified.',fontsize=8.6,color='#53636d',va='bottom')
fig.subplots_adjust(left=.055,right=.97,top=.86,bottom=.16,wspace=.04)
fig.savefig(out/'texas_hospital_comparison.png',dpi=220,bbox_inches='tight',facecolor='white'); plt.close(fig)
state=json.loads((out/'skill_task_state.json').read_text())
state['completed_operations'].append('Corrected rate-panel classification so zero and positive sub-1-per-100k counties occupy separate mapped classes matching the seven legend categories.') if 'completed_operations' in state else None
state['validation']['rate_choropleth_classes']={'categories':['0','>0–<1','1–<3','3–<6','6–<12','12–<25','25–81'],'county_counts':g.rate_class.value_counts().sort_index().tolist(),'legend_and_map_classes_match':True}
state['next_action']='Reinspect corrected comparison image and confirm artifact integrity.'
(out/'skill_task_state.json').write_text(json.dumps(state,indent=2))
print('updated map', (out/'texas_hospital_comparison.png').stat().st_size)
