import geopandas as gpd, pandas as pd, numpy as np, os, textwrap
from pathlib import Path
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
root=Path(os.getenv('AGENT_WORKSPACE')); dat=Path(os.getenv('AGENT_DATA_DIR'))
gdf=gpd.read_file(dat/'nta_population_brooklyn.gpkg')
pr=gdf.to_crs('EPSG:2263').sort_values('ntaname').reset_index(drop=True)
pr['map_id']=np.arange(1,len(pr)+1)
valid=pr.age65_share_pct.notna()
bins=[0,10,15,20,25,100]
colors=['#f1f7fb','#c6dbef','#6baed6','#2171b5','#08306b']
labels=['<10%','10–<15%','15–<20%','20–<25%','≥25%']
pr['band']=pd.cut(pr.age65_share_pct,bins=bins,labels=labels,right=False,include_lowest=True)
fig=plt.figure(figsize=(18,12),facecolor='#fbfcfe')
ax=fig.add_axes([.035,.135,.51,.735])
for lab,col in zip(labels,colors):
 s=pr[pr.band==lab]
 if not s.empty: s.plot(ax=ax,color=col,edgecolor='#fff',linewidth=.65,zorder=2)
pr[~valid].plot(ax=ax,color='#d7dbe0',edgecolor='#fff',linewidth=.65,zorder=1)
pr.boundary.plot(ax=ax,color='#617080',linewidth=.45,zorder=3)
for _,r in pr.iterrows():
 pt=r.geometry.representative_point()
 ax.text(pt.x,pt.y,f"{int(r.map_id):02d}",ha='center',va='center',fontsize=5.6,color='#17283a',zorder=4,
         bbox=dict(boxstyle='round,pad=0.08',facecolor='#ffffff',edgecolor='none',alpha=.78))
ax.set_aspect('equal'); ax.set_axis_off(); ax.margins(.02)
fig.text(.04,.956,'OLDER RESIDENTS ACROSS BROOKLYN',fontsize=20,weight='bold',color='#12233a')
fig.text(.04,.923,'Share of residents age 65+ by 2020 Neighborhood Tabulation Area',fontsize=11,color='#41556b')
fig.text(.04,.898,'ACS 2020–2024 5-year estimates · share of estimated residents · NTA IDs link map to index',fontsize=9,color='#536577')
# map key/class legend beneath/above map bottom
fig.text(.055,.112,'SHARE AGE 65+',fontsize=8,weight='bold',color='#25384d')
for j,(lab,col) in enumerate(zip(labels,colors)):
 x=.16+j*.072
 fig.add_artist(plt.Rectangle((x,.105),.018,.018,transform=fig.transFigure,facecolor=col,edgecolor='#788594',lw=.3))
 fig.text(x+.021,.114,lab,fontsize=7.3,color='#34495e',va='center')
x=.16+len(labels)*.072
fig.add_artist(plt.Rectangle((x,.105),.018,.018,transform=fig.transFigure,facecolor='#d7dbe0',edgecolor='#788594',lw=.3))
fig.text(x+.021,.114,'No estimate',fontsize=7.3,color='#34495e',va='center')
# table index on right: two columns 35 rows
fig.text(.57,.87,'NEIGHBORHOOD INDEX',fontsize=10,weight='bold',color='#12233a')
fig.text(.57,.848,'Map number · neighborhood · estimated share of residents 65+',fontsize=8,color='#536577')
# positions two columns each approx 3.9 width
for col_i, (start,end) in enumerate([(0,35),(35,69)]):
 x0=.57+col_i*.205
 # header
 fig.text(x0,.819,'ID',fontsize=6.8,weight='bold',color='#536577')
 fig.text(x0+.028,.819,'NEIGHBORHOOD',fontsize=6.8,weight='bold',color='#536577')
 fig.text(x0+.165,.819,'65+',fontsize=6.8,weight='bold',color='#536577')
 rows=pr.iloc[start:end]
 for row_j,(_,r) in enumerate(rows.iterrows()):
  y=.798-row_j*.0188
  fig.text(x0,y,f"{int(r.map_id):02d}",fontsize=6.15,color='#536577',va='center')
  name=r.ntaname
  # Minor abbreviation solely for fitting in index; complete names retained in companion CSV
  name=name.replace('Manhattan Beach-Gerritsen Beach','Manhattan Bch–Gerritsen Bch').replace('Carroll Gardens-Cobble Hill-Gowanus-Red Hook','Carroll Gardens–Cobble Hill–Gowanus–Red Hook').replace('Downtown Brooklyn-DUMBO-Boerum Hill','Downtown Brooklyn–DUMBO–Boerum Hill').replace('Sheepshead Bay-Manhattan Beach-Gerritsen Beach','Sheepshead Bay–Manhattan Bch–Gerritsen Bch')
  name=name.replace('-', '–')
  val='—' if pd.isna(r.age65_share_pct) else f"{r.age65_share_pct:.1f}%"
  fig.text(x0+.028,y,name,fontsize=6.0,color='#25384d',va='center')
  fig.text(x0+.165,y,val,fontsize=6.0,color='#25384d',va='center')
# right-side note near bottom under 35 rows
fig.text(.57,.125,'METHOD & LIMITATION',fontsize=7.6,weight='bold',color='#12233a')
fig.text(.57,.105,'Derived by aggregating tract ACS estimates to 2020 NTAs using NYC DCP tract-to-NTA assignment. Exploratory—not an official NTA ACS statistic. ACS margins of error were not propagated; 15/69 NTAs have no estimate (not zero). Validate tract coverage and estimates before policy use.',fontsize=6.6,color='#3d4d5e',wrap=True)
fig.text(.04,.062,'Sources: U.S. Census Bureau, ACS 2020–2024 5-year (Table B01001); NYC Department of City Planning, 2020 NTA boundaries and tract–NTA assignment.',fontsize=7,color='#536577')
fig.text(.04,.043,'Projection: NAD83 / New York Long Island (EPSG:2263). Classes: fixed percentage bands shown above. Full source names and supplied values in accompanying CSV.',fontsize=7,color='#536577')
png=root/'brooklyn_age65_share_briefing.png'; pdf=root/'brooklyn_age65_share_briefing.pdf'
fig.savefig(png,dpi=300,facecolor=fig.get_facecolor(),bbox_inches='tight')
fig.savefig(pdf,facecolor=fig.get_facecolor(),bbox_inches='tight')
plt.close(fig)
# CSV with explicit ID; preserve original spelling
orig=gdf.sort_values('ntaname').reset_index(drop=True)
orig.insert(0,'map_id',np.arange(1,len(orig)+1))
orig[['map_id','nta2020','ntaname','age65_count_estimate','total_population_estimate','age65_share_pct','geography_support']].to_csv(root/'brooklyn_age65_share_data.csv',index=False)
print('written',png.stat().st_size,pdf.stat().st_size)
print('IDs',len(pr),'missing',int(pr.age65_share_pct.isna().sum()))
