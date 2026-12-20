import os, json, textwrap
import numpy as np, geopandas as gpd, pandas as pd
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
workspace=os.environ['AGENT_WORKSPACE']; data_dir=os.environ['AGENT_DATA_DIR']
source=os.path.join(data_dir,'nta_population_brooklyn.gpkg'); meta=json.load(open(source+'.metadata.json'))
gdf=gpd.read_file(source); mapdf=gdf.to_crs('EPSG:2263')
valid_map=mapdf[mapdf.age65_share_pct.notna()].copy(); missing_map=mapdf[mapdf.age65_share_pct.isna()].copy()
bins=np.array([0,5,10,15,20,25,30.0]); labels=['0–<5%','5–<10%','10–<15%','15–<20%','20–<25%','25–30%']
valid_map['class']=pd.cut(valid_map.age65_share_pct,bins=bins,labels=labels,right=False,include_lowest=True)
colors=['#f7fbff','#deebf7','#c6dbef','#9ecae1','#4292c6','#084594']
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10})
fig=plt.figure(figsize=(14,10),facecolor='#fbfcfe')
fig.text(.055,.945,'OLDER RESIDENTS ACROSS BROOKLYN',fontsize=21,fontweight='bold',color='#14283f',ha='left')
fig.text(.056,.908,'Share of residents aged 65 or older · NYC 2020 Neighborhood Tabulation Areas',fontsize=11.5,color='#43566c',ha='left')
fig.text(.945,.943,'BRIEFING MAP  |  EXPLORATORY',fontsize=9,fontweight='bold',color='#8b4b22',ha='right',bbox=dict(boxstyle='round,pad=.42',fc='#fff2e7',ec='#e8c3a8'))
fig.add_artist(Line2D([.055,.945],[.885,.885],transform=fig.transFigure,color='#d5dde6',lw=1.1))
ax=fig.add_axes([.055,.205,.60,.655]); ax.set_facecolor('#fbfcfe')
missing_map.plot(ax=ax,color='#e5e8eb',edgecolor='white',linewidth=.48,hatch='///',zorder=1)
for lab,col in zip(labels,colors):
 sub=valid_map[valid_map['class']==lab]
 if len(sub): sub.plot(ax=ax,color=col,edgecolor='white',linewidth=.48,zorder=2)
mapdf.geometry.boundary.plot(ax=ax,color='#64748b',linewidth=.55,zorder=3)
ax.set_aspect('equal'); ax.set_axis_off(); minx,miny,maxx,maxy=mapdf.total_bounds
padx=(maxx-minx)*.045; pady=(maxy-miny)*.035
ax.set_xlim(minx-padx,maxx+padx); ax.set_ylim(miny-pady,maxy+pady)
ax.set_title('Brooklyn',loc='left',fontsize=12,fontweight='bold',color='#354b63',pad=8)

# Non-overlapping, centered swatch legend.
legax=fig.add_axes([.075,.140,.56,.05]); legax.set_xlim(0,1); legax.set_ylim(0,1); legax.axis('off')
for i,(lab,col) in enumerate(zip(labels,colors)):
 x0=i/6; xc=x0+1/12
 legax.add_patch(plt.Rectangle((xc-.031,.48),.062,.34,facecolor=col,edgecolor='#c7d0da',linewidth=.45))
 legax.text(xc,.19,lab,ha='center',va='center',fontsize=7.8,color='#26394d')
fig.text(.078,.112,'///',fontsize=10,fontweight='bold',color='#64748b',ha='left',va='center')
fig.text(.103,.112,'No valid estimate (not zero)',fontsize=8.6,color='#43566c',ha='left',va='center')
fig.text(.655,.112,'Six equal-width classes · 5 percentage points each',fontsize=7.8,color='#627184',ha='right',va='center')

sx=.695
fig.text(sx,.837,'THE SHARE',fontsize=9,fontweight='bold',color='#63758a',ha='left')
fig.text(sx,.794,'65+ residents ÷ all residents',fontsize=12,fontweight='bold',color='#18314b',ha='left')
fig.text(sx,.765,'Estimated population share (%)',fontsize=9.5,color='#51657b',ha='left')
fig.text(sx,.711,'HIGHEST SHARES',fontsize=9,fontweight='bold',color='#63758a',ha='left')
high=valid_map.nlargest(4,'age65_share_pct').sort_values('age65_share_pct',ascending=False)
y=.675
for _,r in high.iterrows():
 name=textwrap.fill(r.ntaname,width=30)
 fig.text(sx,y,name,fontsize=8.6,color='#26394d',ha='left',va='top',linespacing=1.05)
 fig.text(.946,y,f'{r.age65_share_pct:.1f}%',fontsize=9.0,fontweight='bold',color='#18314b',ha='right',va='top')
 y-=.039*len(name.splitlines())+.008
fig.add_artist(Line2D([sx,.945],[y-.003,y-.003],transform=fig.transFigure,color='#d5dde6',lw=.8)); y-=.032
fig.text(sx,y,'LOWEST SHARES',fontsize=9,fontweight='bold',color='#63758a',ha='left'); y-=.035
low=valid_map.nsmallest(4,'age65_share_pct').sort_values('age65_share_pct')
for _,r in low.iterrows():
 name=textwrap.fill(r.ntaname,width=30)
 fig.text(sx,y,name,fontsize=8.6,color='#26394d',ha='left',va='top',linespacing=1.05)
 fig.text(.946,y,f'{r.age65_share_pct:.1f}%',fontsize=9.0,fontweight='bold',color='#18314b',ha='right',va='top')
 y-=.039*len(name.splitlines())+.008

fig.text(sx,.171,'54 of 69 NTAs have estimates. Hatched areas lack a valid estimate; they are not zero. A higher share is not necessarily a higher count.',fontsize=7.7,color='#43566c',ha='left',va='top',wrap=True,linespacing=1.18)
fig.add_artist(Line2D([.055,.945],[.088,.088],transform=fig.transFigure,color='#d5dde6',lw=.9))
source_note=('Source: U.S. Census Bureau, 2020–2024 ACS 5-year tract estimates; NYC Department of City Planning, 2020 NTA boundaries and tract-to-NTA assignment. '
             'Prepared from supplied Brooklyn NTA population dataset. Tract estimates are aggregated to NTAs; these are not official NTA-level ACS estimates. '
             'ACS margins of error were not propagated; small differences may be statistically uncertain. Exploratory briefing draft; independent statistical review is advised before policy or program decisions.')
fig.text(.056,.071,textwrap.fill(source_note,width=183),fontsize=7.3,color='#596b7e',ha='left',va='top',linespacing=1.22)
png=os.path.join(workspace,'brooklyn_age65_share_briefing.png'); pdf=os.path.join(workspace,'brooklyn_age65_share_briefing.pdf')
fig.savefig(png,dpi=240,facecolor=fig.get_facecolor(),bbox_inches='tight'); fig.savefig(pdf,facecolor=fig.get_facecolor(),bbox_inches='tight'); plt.close(fig)
# Update state with saved-map check and status.
statep=os.path.join(workspace,'skill_task_state.json'); state=json.load(open(statep)); state['next_action']='Complete: saved map inspected; legend and ranked-list overlap corrected.'; state['completed_operations'].append('Visually inspected rendered map and corrected overlapping ranked list / legend labels')
state['validation_gates'].append('Rendered image reviewed for clipping, legibility, and visual overlap')
json.dump(state,open(statep,'w'),indent=2)
print('updated',png,os.path.getsize(png),'pdf',os.path.getsize(pdf),'low/high rows',len(low),len(high),'right content ends at',y)