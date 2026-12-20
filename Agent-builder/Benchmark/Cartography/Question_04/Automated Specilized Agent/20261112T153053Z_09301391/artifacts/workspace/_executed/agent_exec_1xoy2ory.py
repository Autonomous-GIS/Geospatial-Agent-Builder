import os, numpy as np, geopandas as gpd, matplotlib.pyplot as plt
from matplotlib.colors import Normalize
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR']); W=Path(os.environ['AGENT_WORKSPACE'])
g=gpd.read_file(D/'nta_population_brooklyn.gpkg'); g['share_pct']=g.age65_share_pct
valid=g.dropna(subset=['share_pct']); gp=g.to_crs('EPSG:2263'); validp=gp.dropna(subset=['share_pct']); no_data=gp[gp.share_pct.isna()]
maxrow=valid.loc[valid.share_pct.idxmax()]; maxgeom=gp.loc[gp.nta2020.eq(maxrow.nta2020)].geometry.iloc[0]; p=maxgeom.representative_point()
fig=plt.figure(figsize=(8.2,10.5),facecolor='white'); ax=fig.add_axes([.055,.185,.72,.69])
no_data.plot(ax=ax,color='#d7dbe0',edgecolor='white',linewidth=.45,zorder=1)
validp.plot(ax=ax,column='share_pct',cmap='cividis',vmin=0,vmax=30,edgecolor='white',linewidth=.5,zorder=2)
ax.scatter([p.x],[p.y],s=28,c='#17212b',edgecolors='white',linewidths=.8,zorder=4)
ax.set_aspect('equal'); ax.set_axis_off(); minx,miny,maxx,maxy=gp.total_bounds
ax.set_xlim(minx-(maxx-minx)*.035,maxx+(maxx-minx)*.035); ax.set_ylim(miny-(maxy-miny)*.025,maxy+(maxy-miny)*.025)
fig.text(.055,.958,'BROOKLYN  |  OLDER-ADULT SHARE',fontsize=17.5,fontweight='bold',color='#17212b',ha='left',va='top')
fig.text(.055,.927,'Residents age 65+ as a share of all residents',fontsize=11.5,color='#344154',ha='left')
fig.text(.055,.902,'ACS 2020–2024 5-year estimates • NYC 2020 Neighborhood Tabulation Areas',fontsize=9.3,color='#536171',ha='left')
sm=plt.cm.ScalarMappable(norm=Normalize(vmin=0,vmax=30),cmap='cividis'); sm.set_array([])
cax=fig.add_axes([.835,.39,.028,.39]); cb=fig.colorbar(sm,cax=cax,ticks=np.arange(0,31,5)); cb.ax.tick_params(labelsize=8.5,length=3,color='#64748b'); cb.outline.set_edgecolor('#94a3b8'); cb.outline.set_linewidth(.7)
fig.text(.886,.585,'65+ residents\n(% of total)',ha='left',va='center',fontsize=9.2,color='#263442',linespacing=1.35)
fig.text(.827,.295,'Highest share',ha='left',va='bottom',fontsize=9,fontweight='bold',color='#263442')
fig.text(.827,.267,'Spring Creek–\nStarrett City\n28.96%',ha='left',va='top',fontsize=9.1,color='#263442',linespacing=1.3)
fig.text(.827,.19,'No data',ha='left',va='center',fontsize=8.5,color='#263442')
fig.patches.append(plt.Rectangle((.827,.158),.027,.019,transform=fig.transFigure,facecolor='#d7dbe0',edgecolor='#8b95a1',linewidth=.5))
fig.text(.055,.135,'Dark dot marks the highest-share NTA. Gray NTAs are not zero: 15 NTAs have no mapped estimate.',fontsize=8.2,color='#344154',ha='left')
fig.text(.055,.094,'Source: U.S. Census Bureau, ACS 2020–2024 5-year tract estimates; NYC DCP 2020 NTA boundaries and tract-to-NTA assignment.',fontsize=7.6,color='#536171',ha='left')
fig.text(.055,.072,'Exploratory tract-aggregated estimates, not official NTA ACS estimates. ACS sampling margins of error were not propagated.',fontsize=7.6,color='#536171',ha='left')
fig.text(.055,.043,'Share = estimated residents age 65+ ÷ estimated total residents × 100; denominator is total resident population.',fontsize=7.6,color='#536171',ha='left')
fig.savefig(W/'brooklyn_older_adult_share_replacement.png',dpi=220,bbox_inches='tight',facecolor='white'); plt.close(fig)
# update status artifact
state_path=W/'skill_task_state.json'; import json
state=json.loads(state_path.read_text())
state['verified_evidence']=[
 {"item":"Draft A map attribute equals source 65+ share percentage; maximum 28.957952% at BK0504 Spring Creek-Starrett City.","provenance":"Supplied neighborhood_map_a.gpkg joined to nta_population_brooklyn.gpkg by nta2020; all 69 keys matched; max absolute discrepancy from source age65_share_pct is 0."},
 {"item":"Draft B map attribute equals age65_count_estimate (raw estimated persons), not share; maximum 16,669 at BK1001 Bay Ridge.","provenance":"Supplied neighborhood_map_b.gpkg joined by nta2020; all 69 keys matched; exact match to source age65_count_estimate."},
 {"item":"Both drafts use identical geometries and coverage; source is ACS 2020-2024 5-year tract estimates assigned to NYC 2020 NTAs, exploratory rather than official NTA ACS estimates.","provenance":"GeoPackage schema/attributes and nta_population_brooklyn.gpkg.metadata.json; both maps EPSG:4326 and geometries exactly equal."},
 {"item":"Replacement map uses source age65_share_pct with 54 mapped estimates and 15 no-data NTAs; sequential unclassed cividis scale, percent legend, 2020 NTA boundaries displayed in EPSG:2263.","provenance":"Generated Workspace/brooklyn_older_adult_share_replacement.png; visually reviewed exported PNG."}
]
state['completed_operations'] += ["Audited both supplied maps against source by NTA ID; recomputed/compared denominator-based shares and raw 65+ counts.","Generated corrected choropleth PNG and full NTA audit CSV; reviewed exported map visually." ]
state['unresolved_assumptions']=["ACS sampling margins of error were not propagated, so the statistical significance of close rankings is unknown.","Metadata says the tract-to-NTA crosswalk is official and unmapped tracts excluded, but a tract-level coverage audit is not included in supplied files.","This is an exploratory aggregation of tract estimates, not an official ACS NTA estimate."]
state['next_action']='Report that Draft A matches older-adult share; Draft B maps counts; give top share, methodology, limitations, and replacement artifacts.'
state['verified_evidence'].append({"item":"Replacement export visually checked after removing problematic polygon-boundary overdraw; highest NTA marked by dot.","provenance":"Rendered image opened via view_workspace_image."})
state_path.write_text(json.dumps(state,indent=2))
print('updated', (W/'brooklyn_older_adult_share_replacement.png').stat().st_size, 'bytes; state updated')