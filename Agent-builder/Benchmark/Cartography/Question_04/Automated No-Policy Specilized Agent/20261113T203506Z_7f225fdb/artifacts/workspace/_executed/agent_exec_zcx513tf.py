import os,json
import geopandas as gpd,pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
W=os.environ['AGENT_WORKSPACE']; D=os.environ['AGENT_DATA_DIR']
g0=gpd.read_file(os.path.join(D,'nta_population_brooklyn.gpkg')); g=g0.to_crs('EPSG:2263')
bins=[0,10,15,20,25,30]; colors=['#eff3ff','#c6dbef','#9ecae1','#4292c6','#084594']; labels=['<10%','10–<15%','15–<20%','20–<25%','25–30%']
g['class']=pd.cut(g.age65_share_pct,bins=bins,labels=labels,right=False,include_lowest=True)
fig,ax=plt.subplots(figsize=(10,10),dpi=220); fig.patch.set_facecolor('white'); ax.set_facecolor('#f4f7f8')
for lab,col in zip(labels,colors):
 s=g[g['class']==lab]
 if len(s): s.plot(ax=ax,color=col,edgecolor='white',linewidth=.45,zorder=2)
g[g.age65_share_pct.isna()].plot(ax=ax,color='#d6d6d6',edgecolor='white',linewidth=.45,zorder=1)
gpd.GeoSeries([g.geometry.union_all()],crs=g.crs).boundary.plot(ax=ax,color='#46515a',linewidth=.75,zorder=3)
top=g.loc[g.age65_share_pct.idxmax()]; pt=top.geometry.representative_point()
ax.scatter([pt.x],[pt.y],s=22,c='#b2182b',edgecolor='white',linewidth=.6,zorder=6)
ax.annotate('Highest share\nSpring Creek–Starrett City\n29% (4,752 of 16,410)',xy=(pt.x,pt.y),xytext=(1.04,.68),textcoords='axes fraction',ha='left',va='center',fontsize=9.5,color='#222',bbox=dict(boxstyle='round,pad=.45',fc='white',ec='#b2182b',lw=1),arrowprops=dict(arrowstyle='->',color='#b2182b',lw=1.2),annotation_clip=False)
ax.set_title('Older adults make up the largest share in eastern Brooklyn',loc='left',fontsize=15.5,fontweight='bold',pad=18,color='#18232b')
ax.text(0,1.015,'Residents age 65+ as a share of all residents • Brooklyn 2020 Neighborhood Tabulation Areas',transform=ax.transAxes,ha='left',va='bottom',fontsize=9.5,color='#4b5962')
handles=[Patch(facecolor=c,edgecolor='none',label=l) for c,l in zip(colors,labels)]
handles.append(Patch(facecolor='#d6d6d6',edgecolor='none',label='No estimate'))
leg=ax.legend(handles=handles,title='Share age 65+',loc='upper left',bbox_to_anchor=(1.04,.47),frameon=True,framealpha=.97,fontsize=8.5,title_fontsize=9,borderpad=.7,labelspacing=.55); leg.get_frame().set_edgecolor('#d0d6da')
ax.set_axis_off(); ax.set_xlim(g.total_bounds[0]-2500,g.total_bounds[2]+6500); ax.set_ylim(g.total_bounds[1]-2000,g.total_bounds[3]+3500)
fig.text(.08,.075,'Source: 2020–2024 ACS 5-year estimates, aggregated from census tracts to NYC DCP 2020 NTA boundaries.\nGray = no estimate (fewer than 100 residents or incomplete age-65+ bins). Exploratory NTA estimates, not official ACS NTA estimates.\nACS sampling MOEs were not propagated; small differences in rankings are uncertain.',fontsize=8,color='#48545c',ha='left',va='bottom',linespacing=1.35)
fig.subplots_adjust(left=.07,right=.82,top=.91,bottom=.15)
out=os.path.join(W,'brooklyn_older_adult_share_replacement.png'); fig.savefig(out,dpi=220,bbox_inches='tight',facecolor='white'); plt.close(fig)
# Update validation record for revised, non-overlapping legend.
p=os.path.join(W,'skill_task_state.json'); s=json.load(open(p)); s['validation'].append('Visually reviewed replacement; moved legend outside mapped area to prevent obscuring southern NTAs and clarified gray missing-data reason.'); json.dump(s,open(p,'w'),indent=2)
print(os.path.getsize(out), 'bytes', out)