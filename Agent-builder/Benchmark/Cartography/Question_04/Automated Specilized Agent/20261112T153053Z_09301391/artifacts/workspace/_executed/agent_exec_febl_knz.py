import os, json, numpy as np, pandas as pd, geopandas as gpd, matplotlib.pyplot as plt
from matplotlib.colors import Normalize
from matplotlib.patches import Patch
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR']); W=Path(os.environ['AGENT_WORKSPACE'])
g=gpd.read_file(D/'nta_population_brooklyn.gpkg')
# Verified measure is supplied age65_share_pct (= age65 count / total population * 100 for eligible areas).
g['share_pct']=g['age65_share_pct']
valid=g.dropna(subset=['share_pct']).copy()
# Project for NYC-scale display; this is an appropriate local projected CRS for NYC.
gp=g.to_crs('EPSG:2263')
validp=gp.dropna(subset=['share_pct'])
no_data=gp[gp.share_pct.isna()]
maxrow=valid.loc[valid.share_pct.idxmax()]
maxpoly=gp.loc[gp.nta2020.eq(maxrow.nta2020)]
fig=plt.figure(figsize=(8.2,10.5),facecolor='white')
ax=fig.add_axes([0.055,0.185,0.72,0.69])
# No-data polygons first, then measured NTAs with thin boundaries.
no_data.plot(ax=ax,color='#d7dbe0',edgecolor='white',linewidth=0.45,zorder=1)
validp.plot(ax=ax,column='share_pct',cmap='cividis',vmin=0,vmax=30,edgecolor='white',linewidth=0.5,zorder=2)
maxpoly.boundary.plot(ax=ax,color='#111827',linewidth=1.65,zorder=3)
ax.set_aspect('equal'); ax.set_axis_off()
minx,miny,maxx,maxy=gp.total_bounds
ax.set_xlim(minx-(maxx-minx)*.035,maxx+(maxx-minx)*.035)
ax.set_ylim(miny-(maxy-miny)*.025,maxy+(maxy-miny)*.025)
fig.text(.055,.958,'BROOKLYN  |  OLDER-ADULT SHARE',fontsize=17.5,fontweight='bold',color='#17212b',ha='left',va='top')
fig.text(.055,.927,'Residents age 65+ as a share of all residents',fontsize=11.5,color='#344154',ha='left')
fig.text(.055,.902,'ACS 2020–2024 5-year estimates • NYC 2020 Neighborhood Tabulation Areas',fontsize=9.3,color='#536171',ha='left')
# Continuous scale, with measure and units explicit.
norm=Normalize(vmin=0,vmax=30)
sm=plt.cm.ScalarMappable(norm=norm,cmap='cividis'); sm.set_array([])
cax=fig.add_axes([.835,.39,.028,.39])
cb=fig.colorbar(sm,cax=cax,ticks=np.arange(0,31,5))
cb.ax.tick_params(labelsize=8.5,length=3,color='#64748b')
cb.outline.set_edgecolor('#94a3b8'); cb.outline.set_linewidth(.7)
fig.text(.886,.585,'65+ residents\n(% of total)',ha='left',va='center',fontsize=9.2,color='#263442',linespacing=1.35)
# No-data key and top area summary.
fig.text(.827,.295,'Highest share',ha='left',va='bottom',fontsize=9,fontweight='bold',color='#263442')
fig.text(.827,.267,'Spring Creek–\nStarrett City\n28.96%',ha='left',va='top',fontsize=9.1,color='#263442',linespacing=1.3)
fig.text(.827,.19,'No data',ha='left',va='center',fontsize=8.5,color='#263442')
fig.patches.append(plt.Rectangle((.827,.158),.027,.019,transform=fig.transFigure,facecolor='#d7dbe0',edgecolor='#8b95a1',linewidth=.5))
fig.text(.055,.135,'Dark outline marks the highest-share NTA. Gray NTAs are not zero: 15 NTAs have no mapped estimate.',fontsize=8.2,color='#344154',ha='left')
fig.text(.055,.094,'Source: U.S. Census Bureau, ACS 2020–2024 5-year tract estimates; NYC DCP 2020 NTA boundaries and tract-to-NTA assignment.',fontsize=7.6,color='#536171',ha='left')
fig.text(.055,.072,'Exploratory tract-aggregated estimates, not official NTA ACS estimates. ACS sampling margins of error were not propagated.',fontsize=7.6,color='#536171',ha='left')
fig.text(.055,.043,'Share = estimated residents age 65+ ÷ estimated total residents × 100; denominator is total resident population.',fontsize=7.6,color='#536171',ha='left')
out=W/'brooklyn_older_adult_share_replacement.png'
fig.savefig(out,dpi=220,bbox_inches='tight',facecolor='white')
plt.close(fig)
# Audit table includes all NTAs, preserving no-data as blank rather than zero.
cols=['nta2020','ntaname','total_population_estimate','age65_count_estimate','age65_share_pct','geography_support']
g[cols].sort_values('age65_share_pct',ascending=False,na_position='last').to_csv(W/'brooklyn_older_adult_share_data.csv',index=False)
print('map',out.name,out.stat().st_size,'bytes')
print('projected CRS',gp.crs,'max',maxrow.nta2020,maxrow.ntaname,maxrow.age65_count_estimate,maxrow.total_population_estimate,maxrow.share_pct)
print('n valid',len(valid),'no data',len(no_data),'bounds',gp.total_bounds)
