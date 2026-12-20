import os, geopandas as gpd, pandas as pd, numpy as np, matplotlib.pyplot as plt, matplotlib.patches as mpatches, matplotlib.patheffects as pe
from matplotlib.gridspec import GridSpec
from matplotlib.lines import Line2D
from pathlib import Path
W=Path(os.environ['AGENT_WORKSPACE']); D=Path(os.environ['AGENT_DATA_DIR'])
g=gpd.read_file(D/'nta_population_brooklyn.gpkg').to_crs('EPSG:2263')
# Fixed classes chosen for easy public interpretation; thresholds are explicit.
bins=[0,10,15,20,25,np.inf]
colors=['#eff3ff','#c6dbef','#6baed6','#2171b5','#08306b']
labels=['<10%','10–<15%','15–<20%','20–<25%','25%+']
g['brief_class']=pd.cut(g.age65_share_pct,bins=bins,labels=labels,right=False)
valid=g[g.age65_share_pct.notna()].copy(); missing=g[g.age65_share_pct.isna()].copy()
color_for=dict(zip(labels,colors))
fig=plt.figure(figsize=(12.4,10.2),facecolor='white')
# Header is in figure coords; map panel and sidebar below it.
fig.text(.065,.955,'BROOKLYN  |  AGE & PLACE',fontsize=10,fontweight='bold',color='#35566f',va='top',family='DejaVu Sans')
fig.text(.065,.920,'Residents age 65+ are unevenly distributed across Brooklyn',fontsize=20,fontweight='bold',color='#142b3b',va='top',family='DejaVu Sans')
fig.text(.065,.883,'Share of residents aged 65 or older by 2020 Neighborhood Tabulation Area (NTA)  •  ACS 2020–2024',fontsize=10.5,color='#435563',va='top')
# layout map; panel on right
ax=fig.add_axes([.045,.145,.655,.700])
ax.set_facecolor('#eaf2f6')
# fill estimate areas by explicit classes
for label in labels:
 subset=valid[valid.brief_class==label]
 if len(subset): subset.plot(ax=ax,color=color_for[label],edgecolor='white',linewidth=.55,zorder=2)
# Nulls: patterned gray to distinguish from 0
if len(missing):
 missing.plot(ax=ax,color='#dededb',edgecolor='#8c9395',linewidth=.55,hatch='////',zorder=2)
# Borough edge provides visual boundary emphasis
outline=g.geometry.union_all()
gpd.GeoSeries([outline],crs=g.crs).boundary.plot(ax=ax,color='#405260',linewidth=1.15,zorder=3)
# Numbered call-outs for three highest shares; position on each polygon
high=g.loc[valid.nlargest(3,'age65_share_pct').index].sort_values('age65_share_pct',ascending=False)
for i,(_,r) in enumerate(high.iterrows(),start=1):
 pt=r.geometry.representative_point()
 ax.scatter([pt.x],[pt.y],s=190,facecolor='white',edgecolor='#102c40',linewidth=1.4,zorder=6)
 ax.text(pt.x,pt.y,str(i),ha='center',va='center',fontsize=9,fontweight='bold',color='#102c40',zorder=7)
# Extent and scale
xmin,ymin,xmax,ymax=g.total_bounds
padx=(xmax-xmin)*.045; pady=(ymax-ymin)*.035
ax.set_xlim(xmin-padx,xmax+padx); ax.set_ylim(ymin-pady,ymax+pady)
ax.set_aspect('equal'); ax.axis('off')
# scale bar (5 km in US survey feet; projection units are US feet)
bar=5000/0.3048006096012192
sx=xmin+0.07*(xmax-xmin); sy=ymin+0.045*(ymax-ymin)
ax.plot([sx,sx+bar],[sy,sy],color='#162c3a',lw=3.0,solid_capstyle='butt',zorder=8)
ax.plot([sx,sx],[sy-600,sy+600],color='#162c3a',lw=1.5,zorder=8)
ax.plot([sx+bar,sx+bar],[sy-600,sy+600],color='#162c3a',lw=1.5,zorder=8)
ax.text(sx,sy+1500,'5 km',fontsize=8.5,color='#162c3a',ha='left',va='bottom',fontweight='bold',zorder=8,
        path_effects=[pe.withStroke(linewidth=2.5,foreground='white')])
# side panel
panel=fig.add_axes([.725,.156,.235,.685]); panel.axis('off')
panel.text(0,1.0,'BROOKLYN SNAPSHOT',fontsize=9,fontweight='bold',color='#35566f',va='top')
weighted=100*valid.age65_count_estimate.sum()/valid.total_population_estimate.sum()
panel.text(0,.93,f'{weighted:.1f}%',fontsize=29,fontweight='bold',color='#102c40',va='top')
panel.text(0,.865,'population-weighted share\nacross NTAs with estimates',fontsize=10,color='#435563',va='top',linespacing=1.35)
panel.text(0,.765,'HIGHEST ESTIMATED SHARES',fontsize=9,fontweight='bold',color='#35566f',va='top')
# list high NTA names and share; numbered marker connects to map
ys=[.704,.622,.540]
for i,((_,r),y) in enumerate(zip(high.iterrows(),ys),start=1):
 panel.scatter([.035],[y+.004],s=135,facecolor='white',edgecolor='#102c40',linewidth=1.0,transform=panel.transAxes,zorder=2,clip_on=False)
 panel.text(.035,y+.004,str(i),transform=panel.transAxes,ha='center',va='center',fontsize=8,fontweight='bold',color='#102c40',zorder=3)
 panel.text(.095,y+.021,r.ntaname,transform=panel.transAxes,ha='left',va='top',fontsize=9.2,color='#1e313d',fontweight='medium')
 panel.text(.095,y-.010,f'{r.age65_share_pct:.1f}% of {int(r.total_population_estimate):,} residents',transform=panel.transAxes,ha='left',va='top',fontsize=8.4,color='#50616c')
# concise reading note
panel.text(0,.435,'HOW TO READ',fontsize=9,fontweight='bold',color='#35566f',va='top')
panel.text(0,.397,'Darker blue = a higher share. The map compares proportions, not counts.',fontsize=9,color='#435563',va='top',wrap=True,linespacing=1.35)
panel.text(0,.320,'54 of 69 NTAs have an age-share estimate. Hatched areas are unavailable—not zero; most have little or no resident population.',fontsize=8.7,color='#435563',va='top',wrap=True,linespacing=1.35)
panel.text(0,.200,'ESTIMATED SHARE OF RESIDENTS 65+',fontsize=8.5,fontweight='bold',color='#35566f',va='top')
# Legend
for j,(lab,col) in enumerate(zip(labels,colors)):
 y=.161-j*.037
 panel.add_patch(mpatches.Rectangle((0,y-.013),.075,.024,transform=panel.transAxes,facecolor=col,edgecolor='#657681',linewidth=.45,clip_on=False))
 panel.text(.105,y,lab,transform=panel.transAxes,ha='left',va='center',fontsize=8.6,color='#263a47')
# Missing key
panel.add_patch(mpatches.Rectangle((0,.161-5*.037-.013),.075,.024,transform=panel.transAxes,facecolor='#dededb',edgecolor='#8c9395',linewidth=.45,hatch='////',clip_on=False))
panel.text(.105,.161-5*.037,'No estimate',transform=panel.transAxes,ha='left',va='center',fontsize=8.6,color='#263a47')
# footer/source notes
fig.add_artist(Line2D([.06,.95],[.112,.112],transform=fig.transFigure,color='#c5d0d5',lw=.8))
fig.text(.065,.092,'METHOD & LIMITS',fontsize=8,fontweight='bold',color='#35566f',va='top')
fig.text(.065,.070,'Tract-level 2020–2024 ACS 5-year estimates aggregated to NYC 2020 NTAs using NYC DCP tract-to-NTA equivalency. Derived estimates—not official NTA ACS estimates; ACS margins of error are not propagated, so small differences may not be meaningful. NTA boundaries are statistical areas, not necessarily colloquial neighborhood boundaries.',fontsize=7.7,color='#4a5a64',va='top',wrap=True)
fig.text(.065,.032,'Source: bundled dataset metadata cites U.S. Census Bureau ACS and NYC Department of City Planning 2020 NTA boundaries. Projection: NAD83 / NY Long Island (EPSG:2263).',fontsize=7.5,color='#65737a',va='bottom')
# Save vector and high-resolution raster
png=W/'brooklyn_age65_share_nta.png'; pdf=W/'brooklyn_age65_share_nta.pdf'
fig.savefig(png,dpi=300,bbox_inches='tight',facecolor='white')
fig.savefig(pdf,bbox_inches='tight',facecolor='white')
plt.close(fig)
# companion CSV: show rate, estimates, data availability; retaining all source NTAs
out=gpd.read_file(D/'nta_population_brooklyn.gpkg')
out['estimate_status']=np.where(out.age65_share_pct.notna(),'Estimate available','No valid estimate; not zero')
out[['nta2020','ntaname','boroname','total_population_estimate','age65_count_estimate','age65_share_pct','estimate_status','geography_support']].to_csv(W/'brooklyn_age65_share_nta.csv',index=False)
# Update task state
import json
state=json.loads((W/'skill_task_state.json').read_text())
state['artifact_paths']=[str(png),str(pdf),str(W/'brooklyn_age65_share_nta.csv')]
state['completed_operations'] += ['Computed the weighted borough summary for valid NTA estimates (15.45%), selected explicit fixed percentage classes, rendered a sequential choropleth with hatched null areas, highlighted the three highest estimated shares, and exported PNG/PDF plus a neighborhood CSV.']
state['next_action']='Visually inspect exported PNG at briefing scale; adjust if any legibility or layout issues.'
(W/'skill_task_state.json').write_text(json.dumps(state,indent=2))
print('saved',png,pdf)
print('top',high[['ntaname','age65_share_pct','total_population_estimate']].to_dict('records'))
print('counts',valid.brief_class.value_counts().to_dict())