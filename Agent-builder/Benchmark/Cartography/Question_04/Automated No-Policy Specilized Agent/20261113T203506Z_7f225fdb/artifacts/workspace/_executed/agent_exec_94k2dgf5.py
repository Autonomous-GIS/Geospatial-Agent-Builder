import os, json
from datetime import date
import geopandas as gpd, pandas as pd, numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from matplotlib.lines import Line2D
D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE']
g=gpd.read_file(os.path.join(D,'nta_population_brooklyn.gpkg'))
# Join both draft value fields to source attributes and validate semantics.
a=gpd.read_file(os.path.join(D,'neighborhood_map_a.gpkg'))
b=gpd.read_file(os.path.join(D,'neighborhood_map_b.gpkg'))
j=g[['nta2020','ntaname','age65_share_pct','age65_count_estimate','total_population_estimate']].merge(a[['nta2020','older_resident_share']],on='nta2020',suffixes=('','_a')).merge(b[['nta2020','older_resident_share']],on='nta2020',suffixes=('','_b'))
assert np.allclose(j.age65_share_pct,j.older_resident_share_a,equal_nan=True)
assert np.allclose(j.age65_count_estimate,j.older_resident_share_b,equal_nan=True)
# Project for New York City (NAD83 / Long Island, EPSG:2263).
g=g.to_crs('EPSG:2263')
bins=[0,10,15,20,25,30]
colors=['#eff3ff','#c6dbef','#9ecae1','#4292c6','#084594']
labels=['<10%','10–<15%','15–<20%','20–<25%','25–30%']
g['class']=pd.cut(g.age65_share_pct,bins=bins,labels=labels,right=False,include_lowest=True)
fig,ax=plt.subplots(figsize=(10,10),dpi=220)
fig.patch.set_facecolor('white'); ax.set_facecolor('#f4f7f8')
for lab,col in zip(labels,colors):
 s=g[g['class']==lab]
 if len(s): s.plot(ax=ax,color=col,edgecolor='white',linewidth=.45,zorder=2)
g[g.age65_share_pct.isna()].plot(ax=ax,color='#d6d6d6',edgecolor='white',linewidth=.45,zorder=1)
# outline the borough polygon envelope via union
boundary=g.geometry.union_all()
gpd.GeoSeries([boundary],crs=g.crs).boundary.plot(ax=ax,color='#46515a',linewidth=.75,zorder=3)
top=g.loc[g.age65_share_pct.idxmax()]
pt=top.geometry.representative_point()
ax.scatter([pt.x],[pt.y],s=22,c='#b2182b',edgecolor='white',linewidth=.6,zorder=6)
ax.annotate('Highest share\nSpring Creek–Starrett City\n29% (4,752 of 16,410)',xy=(pt.x,pt.y),xytext=(1.04,.68),textcoords='axes fraction',ha='left',va='center',fontsize=9.5,color='#222',bbox=dict(boxstyle='round,pad=.45',fc='white',ec='#b2182b',lw=1),arrowprops=dict(arrowstyle='->',color='#b2182b',lw=1.2),annotation_clip=False)
ax.set_title('Older adults make up the largest share in eastern Brooklyn',loc='left',fontsize=15.5,fontweight='bold',pad=18,color='#18232b')
ax.text(0,1.015,'Residents age 65+ as a share of all residents • Brooklyn 2020 Neighborhood Tabulation Areas',transform=ax.transAxes,ha='left',va='bottom',fontsize=9.5,color='#4b5962')
handles=[Patch(facecolor=c,edgecolor='none',label=l) for c,l in zip(colors,labels)]
handles.append(Patch(facecolor='#d6d6d6',edgecolor='none',label='Not mapped (no/low population or incomplete age bins)'))
leg=ax.legend(handles=handles,title='Share age 65+',loc='lower left',frameon=True,framealpha=.97,fontsize=8.5,title_fontsize=9,borderpad=.7,labelspacing=.55)
leg.get_frame().set_edgecolor('#d0d6da')
ax.set_axis_off()
ax.set_xlim(g.total_bounds[0]-2500,g.total_bounds[2]+6500); ax.set_ylim(g.total_bounds[1]-2000,g.total_bounds[3]+3500)
fig.text(.08,.075,'Source: 2020–2024 ACS 5-year estimates, aggregated from census tracts to NYC DCP 2020 NTA boundaries.\nExploratory NTA estimates, not official ACS NTA estimates; ACS sampling MOEs were not propagated, so small rank differences are uncertain.',fontsize=8,color='#48545c',ha='left',va='bottom',linespacing=1.35)
fig.subplots_adjust(left=.07,right=.82,top=.91,bottom=.15)
out=os.path.join(W,'brooklyn_older_adult_share_replacement.png')
fig.savefig(out,dpi=220,bbox_inches='tight',facecolor='white'); plt.close(fig)
# Output a small audit table for top values.
g0=gpd.read_file(os.path.join(D,'nta_population_brooklyn.gpkg'))
rank=g0.dropna(subset=['age65_share_pct']).sort_values('age65_share_pct',ascending=False).head(10)[['nta2020','ntaname','total_population_estimate','age65_count_estimate','age65_share_pct']]
rank.to_csv(os.path.join(W,'brooklyn_older_adult_share_top10.csv'),index=False)
state={"objective":"Resolve conflicting Brooklyn older-adult maps and create a defensible replacement showing older-adult share by 2020 NTA.","definitions":{"older_adult":"age 65+","share":"age65_count_estimate / total_population_estimate * 100","geography":"Brooklyn 2020 Neighborhood Tabulation Areas (NTAs)"},"selected_method":"Choropleth of share (not count) using five fixed, interpretable percentage bands (0–<10, 10–<15, 15–<20, 20–<25, 25–30); gray for missing/unreliable geography; EPSG:2263.","inputs":[{"path":"Data/nta_population_brooklyn.gpkg","dates":"ACS 2020–2024 5-year; NYC DCP 2020 NTA boundaries; 2024 TIGER/Line tracts","units":"persons; percentage","provenance":"sidecar metadata identifies Census API, NYC Open Data and NYC DCP tract-to-NTA assignment; coverage 69 NTAs, 54 with mapped share"},{"path":"Data/neighborhood_map_a.gpkg","role":"Draft A mapped field audit"},{"path":"Data/neighborhood_map_b.gpkg","role":"Draft B mapped field audit"}],"verified_evidence":{"draft_A":"older_resident_share values match age65_share_pct (percentage)","draft_B":"older_resident_share values match age65_count_estimate (persons), mislabeled/mapped as share","highest_share":{"NTA":"Spring Creek-Starrett City (BK0504)","age65_count_estimate":4752,"total_population_estimate":16410,"share_pct":28.957952468},"highest_count":{"NTA":"Bay Ridge (BK1001)","age65_count_estimate":16669,"total_population_estimate":84838,"share_pct":19.648035079},"nulls":15,"population_coverage":2631580,"ACS_MOE":"not propagated per metadata"},"artifacts":["Workspace/brooklyn_older_adult_share_replacement.png","Workspace/brooklyn_older_adult_share_top10.csv"],"validation":["Joined both draft layers to source by NTA code; Draft A matches share and Draft B matches count for every feature.","Recomputed age65_count / total population * 100; matches provided share field.","Nulls retained as missing, not zero.","Map uses projected EPSG:2263 and includes source, period, units, classification, missing-data and uncertainty notes."],"unresolved":"ACS uncertainty was not propagated; top point estimate is the highest observed estimate, but statistical separation from the next NTA cannot be established.","status":"completed with uncertainty caveat"}
with open(os.path.join(W,'skill_task_state.json'),'w') as f: json.dump(state,f,indent=2)
print('saved',out,os.path.getsize(out)); print(rank.to_string(index=False))