import geopandas as gpd, pandas as pd, numpy as np, os, json, textwrap
from pathlib import Path
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

root=Path(os.getenv('AGENT_WORKSPACE')); dat=Path(os.getenv('AGENT_DATA_DIR'))
gdf=gpd.read_file(dat/'nta_population_brooklyn.gpkg')
# Apply a local projection suitable for Brooklyn
pr=gdf.to_crs('EPSG:2263')
valid=pr['age65_share_pct'].notna()
# Fixed, interpretable percentage bands (percentage points)
bins=[0,10,15,20,25,100]
colors=['#f1f7fb','#c6dbef','#6baed6','#2171b5','#08306b']
labels=['<10%','10–<15%','15–<20%','20–<25%','≥25%']
pr['band']=pd.cut(pr['age65_share_pct'],bins=bins,labels=labels,right=False,include_lowest=True)
# prepare layout
plt.rcParams.update({'font.family':'DejaVu Sans'})
fig=plt.figure(figsize=(14,10),facecolor='#fbfcfe')
ax=fig.add_axes([0.045,0.105,0.69,0.78])
# Draw classes in ordered layers
for label,color in zip(labels,colors):
 subset=pr[pr['band']==label]
 if len(subset): subset.plot(ax=ax,color=color,edgecolor='#fff',linewidth=.65,zorder=2)
pr[~valid].plot(ax=ax,color='#d7dbe0',edgecolor='#fff',linewidth=.65,zorder=1)
# borough edge/boundary
pr.boundary.plot(ax=ax,color='#596675',linewidth=.55,zorder=3)
# Label polygons; use wrapped names and conservative text size
for _,r in pr.iterrows():
 pt=r.geometry.representative_point()
 name=r['ntaname'].replace('Manhattan Beach-Gerritsen Beach','Manhattan Bch–Gerritsen Bch').replace('Carroll Gardens-Cobble Hill-Gowanus-Red Hook','Carroll Gardens–Cobble Hill–\nGowanus–Red Hook').replace('Downtown Brooklyn-DUMBO-Boerum Hill','Downtown Brooklyn–DUMBO–\nBoerum Hill').replace('Sheepshead Bay-Manhattan Beach-Gerritsen Beach','Sheepshead Bay–Manhattan Bch–\nGerritsen Bch').replace('Highland Park-Cypress Hills Cemeteries (South)','Highland Park–Cypress Hills\nCemeteries (South)').replace('Coney Island-Sea Gate','Coney Island–Sea Gate')
 if '\n' not in name and len(name)>20:
  name=name.replace('-', '–')
  name=textwrap.fill(name,width=18,break_long_words=False)
 ax.text(pt.x,pt.y,name,ha='center',va='center',fontsize=5.5,color='#18232f',linespacing=0.95,zorder=4,
         path_effects=[])
ax.set_aspect('equal'); ax.set_axis_off()
ax.margins(0.025)
# title/subtitle
fig.text(.05,.952,'OLDER RESIDENTS ACROSS BROOKLYN',fontsize=20,weight='bold',color='#12233a',ha='left')
fig.text(.05,.918,'Share of residents age 65+ by 2020 Neighborhood Tabulation Area',fontsize=11.5,color='#41556b',ha='left')
fig.text(.05,.892,'ACS 2020–2024 5-year estimates  ·  Percent of estimated residents',fontsize=9.5,color='#536577',ha='left')
# side panel
sx=.765
fig.text(sx,.855,'READING THE MAP',fontsize=10,weight='bold',color='#12233a')
# legend
for i,(lab,col) in enumerate(zip(labels,colors)):
 y=.817-i*.038
 fig.add_artist(plt.Rectangle((sx,y-.009),.023,.022,transform=fig.transFigure,facecolor=col,edgecolor='#788594',lw=.35))
 fig.text(sx+.034,y,lab,fontsize=9,color='#25384d',va='center')
y=.817-len(labels)*.038
fig.add_artist(plt.Rectangle((sx,y-.009),.023,.022,transform=fig.transFigure,facecolor='#d7dbe0',edgecolor='#788594',lw=.35))
fig.text(sx+.034,y,'No estimate',fontsize=9,color='#25384d',va='center')
# highlights
v=pr.loc[valid]
hi=v.nlargest(3,'age65_share_pct')[['ntaname','age65_share_pct']]
lo=v.nsmallest(3,'age65_share_pct')[['ntaname','age65_share_pct']]
fig.text(sx,.565,'HIGHEST SHARES',fontsize=9,weight='bold',color='#12233a')
for i,(_,r) in enumerate(hi.iterrows()):
 fig.text(sx,.535-i*.027,f"{r.ntaname}: {r.age65_share_pct:.1f}%",fontsize=8.2,color='#34495e')
fig.text(sx,.425,'LOWEST SHARES',fontsize=9,weight='bold',color='#12233a')
for i,(_,r) in enumerate(lo.iterrows()):
 fig.text(sx,.395-i*.027,f"{r.ntaname}: {r.age65_share_pct:.1f}%",fontsize=8.2,color='#34495e')
fig.text(sx,.275,'54 of 69 NTAs have a value.\nGray means unavailable—not zero.',fontsize=8.4,color='#34495e',linespacing=1.4)
# notes and source
fig.text(.05,.075,'METHOD & LIMITATION',fontsize=8.4,weight='bold',color='#12233a')
fig.text(.05,.052,'Tract-level ACS age estimates aggregated to 2020 NTAs using NYC DCP tract-to-NTA assignment. This is an exploratory derived estimate, not an official NTA ACS statistic; ACS sampling margins of error are not propagated. NTAs without a qualifying estimate are shown as no data. Validate tract coverage and estimates before policy use.',fontsize=7.5,color='#3d4d5e',ha='left',wrap=True)
fig.text(.05,.018,'Sources: U.S. Census Bureau, ACS 2020–2024 5-year (Table B01001); NYC Department of City Planning, 2020 NTA boundaries and tract–NTA assignment. CRS: NAD83 / New York Long Island (EPSG:2263).',fontsize=7.1,color='#536577',ha='left')
# ensure drawn
png=root/'brooklyn_age65_share_briefing.png'; pdf=root/'brooklyn_age65_share_briefing.pdf'
fig.savefig(png,dpi=300,facecolor=fig.get_facecolor(),bbox_inches='tight')
fig.savefig(pdf,facecolor=fig.get_facecolor(),bbox_inches='tight')
plt.close(fig)
# accompanying table with supplied values and nulls
cols=['nta2020','ntaname','age65_count_estimate','total_population_estimate','age65_share_pct','geography_support']
gdf[cols].to_csv(root/'brooklyn_age65_share_data.csv',index=False)
print('outputs',[(p.name,p.stat().st_size) for p in [png,pdf,root/'brooklyn_age65_share_data.csv']])
print('top',hi.to_dict('records'),'bottom',lo.to_dict('records'))
