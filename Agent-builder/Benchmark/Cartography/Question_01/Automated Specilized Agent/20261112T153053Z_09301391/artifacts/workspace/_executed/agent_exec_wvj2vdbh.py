import os, json, textwrap, math
import numpy as np, geopandas as gpd, pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from matplotlib.lines import Line2D
from shapely.ops import unary_union

workspace=os.environ['AGENT_WORKSPACE']; data_dir=os.environ['AGENT_DATA_DIR']
os.makedirs(workspace,exist_ok=True)
source=os.path.join(data_dir,'nta_population_brooklyn.gpkg')
meta=json.load(open(source+'.metadata.json'))
gdf=gpd.read_file(source)

# Validation/reconciliation before mapping
assert gdf['nta2020'].is_unique and len(gdf)==69
assert gdf.crs.to_epsg()==4326
assert gdf.geometry.notna().all() and not gdf.geometry.is_empty.any() and gdf.geometry.is_valid.all()
valid=gdf.age65_share_pct.notna()
recalc=(gdf.loc[valid,'age65_count_estimate']/gdf.loc[valid,'total_population_estimate']*100)
maxerr=float((recalc-gdf.loc[valid,'age65_share_pct']).abs().max())
assert maxerr < 1e-8
assert (gdf.loc[valid,'total_population_estimate']>0).all()
assert ((gdf.loc[valid,'age65_share_pct']>=0)&(gdf.loc[valid,'age65_share_pct']<=100)).all()

# Reproject with local suitable State Plane CRS for NYC display.
mapdf=gdf.to_crs('EPSG:2263')
valid_map=mapdf[mapdf.age65_share_pct.notna()].copy()
missing_map=mapdf[mapdf.age65_share_pct.isna()].copy()
# Fixed 5 percentage-point equal intervals, with a closed upper bound in final class.
bins=np.array([0,5,10,15,20,25,30.0])
labels=['0–<5%','5–<10%','10–<15%','15–<20%','20–<25%','25–30%']
valid_map['class']=pd.cut(valid_map.age65_share_pct,bins=bins,labels=labels,right=False,include_lowest=True)
colors=['#f7fbff','#deebf7','#c6dbef','#9ecae1','#4292c6','#084594']
assert valid_map['class'].notna().all()
assert valid_map.age65_share_pct.max() < 30

# Create briefing map
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10})
fig=plt.figure(figsize=(14,10),facecolor='#fbfcfe')
fig.text(.055,.945,'OLDER RESIDENTS ACROSS BROOKLYN',fontsize=21,fontweight='bold',color='#14283f',ha='left')
fig.text(.056,.908,'Share of residents aged 65 or older · NYC 2020 Neighborhood Tabulation Areas',fontsize=11.5,color='#43566c',ha='left')
fig.text(.945,.943,'BRIEFING MAP  |  EXPLORATORY',fontsize=9,fontweight='bold',color='#8b4b22',ha='right',bbox=dict(boxstyle='round,pad=.42',fc='#fff2e7',ec='#e8c3a8'))
fig.add_artist(Line2D([.055,.945],[.885,.885],transform=fig.transFigure,color='#d5dde6',lw=1.1))

ax=fig.add_axes([.055,.205,.60,.655])
ax.set_facecolor('#fbfcfe')
missing_map.plot(ax=ax,color='#e5e8eb',edgecolor='white',linewidth=.48,hatch='///',zorder=1)
for lab,col in zip(labels,colors):
    sub=valid_map[valid_map['class']==lab]
    if len(sub):
        sub.plot(ax=ax,color=col,edgecolor='white',linewidth=.48,zorder=2)
# Outline of full NTA footprint for crisp borough edge.
mapdf.geometry.boundary.plot(ax=ax,color='#64748b',linewidth=.55,zorder=3)
ax.set_aspect('equal'); ax.set_axis_off()
minx,miny,maxx,maxy=mapdf.total_bounds
padx=(maxx-minx)*.045; pady=(maxy-miny)*.035
ax.set_xlim(minx-padx,maxx+padx); ax.set_ylim(miny-pady,maxy+pady)
ax.set_title('Brooklyn',loc='left',fontsize=12,fontweight='bold',color='#354b63',pad=8)

# Legend as clearly labeled discrete equal-interval classes.
legax=fig.add_axes([.075,.142,.56,.045]); legax.axis('off')
for i,(lab,col) in enumerate(zip(labels,colors)):
    x=i/6
    legax.add_patch(plt.Rectangle((x,.30),.11,.42,facecolor=col,edgecolor='#c7d0da',linewidth=.4,transform=legax.transAxes))
    legax.text(x+.13,.5,lab,ha='left',va='center',fontsize=8.4,color='#26394d',transform=legax.transAxes)
# Small no-estimate key below legend
fig.text(.078,.111,'///',fontsize=10,fontweight='bold',color='#64748b',ha='left',va='center')
fig.text(.103,.111,'No valid estimate (not zero)',fontsize=8.6,color='#43566c',ha='left',va='center')
fig.text(.655,.111,'Each class spans 5 percentage points.',fontsize=8.1,color='#627184',ha='right',va='center')

# Right column
sx=.695
fig.text(sx,.837,'THE SHARE',fontsize=9,fontweight='bold',color='#63758a',ha='left')
fig.text(sx,.794,'65+ residents ÷ all residents',fontsize=12,fontweight='bold',color='#18314b',ha='left')
fig.text(sx,.765,'Estimated population share (%)',fontsize=9.5,color='#51657b',ha='left')

fig.text(sx,.711,'HIGHEST SHARES',fontsize=9,fontweight='bold',color='#63758a',ha='left')
high=valid_map.nlargest(5,'age65_share_pct').sort_values('age65_share_pct',ascending=False)
y=.675
for _,r in high.iterrows():
    name=textwrap.fill(r.ntaname,width=31)
    fig.text(sx,y,name,fontsize=8.9,color='#26394d',ha='left',va='top',linespacing=1.12)
    fig.text(.946,y,f"{r.age65_share_pct:.1f}%",fontsize=9.2,fontweight='bold',color='#18314b',ha='right',va='top')
    nlines=len(name.splitlines())
    y-=.039*nlines+.010

fig.add_artist(Line2D([sx,.945],[y-.003,y-.003],transform=fig.transFigure,color='#d5dde6',lw=.8))
y-=.031
fig.text(sx,y,'LOWEST SHARES',fontsize=9,fontweight='bold',color='#63758a',ha='left'); y-=.036
low=valid_map.nsmallest(5,'age65_share_pct').sort_values('age65_share_pct')
for _,r in low.iterrows():
    name=textwrap.fill(r.ntaname,width=31)
    fig.text(sx,y,name,fontsize=8.9,color='#26394d',ha='left',va='top',linespacing=1.12)
    fig.text(.946,y,f"{r.age65_share_pct:.1f}%",fontsize=9.2,fontweight='bold',color='#18314b',ha='right',va='top')
    y-=.039*len(name.splitlines())+.010

# Read-through/caveat panel
panel_y=.246
fig.add_artist(plt.Rectangle((sx,panel_y),.25,.125,transform=fig.transFigure,facecolor='#f0f4f8',edgecolor='none',zorder=0))
fig.text(sx+.012,panel_y+.099,'HOW TO READ',fontsize=8.7,fontweight='bold',color='#354b63',ha='left',va='top')
reading=('54 of 69 Brooklyn NTAs have estimates. Gray hatched areas lack a valid estimate; they are not mapped as zero. Higher share means a larger fraction of residents are 65+, not a larger count.')
fig.text(sx+.012,panel_y+.078,textwrap.fill(reading,width=44),fontsize=8.0,color='#43566c',ha='left',va='top',linespacing=1.2)

# Source / methodology / limitations footer
fig.add_artist(Line2D([.055,.945],[.088,.088],transform=fig.transFigure,color='#d5dde6',lw=.9))
source_note=('Source: U.S. Census Bureau, 2020–2024 ACS 5-year tract estimates; NYC Department of City Planning, 2020 NTA boundaries and tract-to-NTA assignment. '
             'Prepared from the supplied Brooklyn NTA population dataset. Estimates are aggregated from census tracts to NTAs; they are not official NTA-level ACS estimates. '
             'ACS margins of error were not propagated, so small differences may be statistically uncertain. Exploratory briefing draft; independent statistical review is advised before policy or program decisions.')
fig.text(.056,.071,textwrap.fill(source_note,width=183),fontsize=7.3,color='#596b7e',ha='left',va='top',linespacing=1.22)

png=os.path.join(workspace,'brooklyn_age65_share_briefing.png')
pdf=os.path.join(workspace,'brooklyn_age65_share_briefing.pdf')
fig.savefig(png,dpi=240,facecolor=fig.get_facecolor(),bbox_inches='tight')
fig.savefig(pdf,facecolor=fig.get_facecolor(),bbox_inches='tight')
plt.close(fig)

# Export review-ready table with calculations plus geometry files for reproducibility.
out=gdf[['nta2020','ntaname','ntatype','total_population_estimate','age65_count_estimate','age65_share_pct','geography_support']].copy()
out['map_class']=pd.cut(out.age65_share_pct,bins=bins,labels=labels,right=False,include_lowest=True).astype('string')
out=out.sort_values('age65_share_pct',ascending=False,na_position='last')
csv=os.path.join(workspace,'brooklyn_age65_share_by_nta.csv'); out.to_csv(csv,index=False)

# Task state / evidence record
state={
 'objective':'Produce a public-briefing map of the share of Brooklyn residents aged 65+ across neighborhoods.',
 'definitions':{'geography':'Brooklyn 2020 NYC Neighborhood Tabulation Areas (NTAs); 69 polygons','measure':'100 * estimated residents age 65+ / estimated total residents','time':'2020–2024 ACS 5-year estimates','spatial_support':'Census tract ACS estimates assigned to NYC 2020 NTAs; not official NTA-level ACS estimates'},
 'selected_method':'Area choropleth of standardized population share; six equal-width 5-percentage-point classes (0–<5 through 25–30); sequential lightness palette; no-estimate polygons hatched gray.',
 'required_inputs':[{'path':source,'provenance':'Supplied reference data','date_units':'2020–2024 ACS 5-year tract estimates; NYC 2020 NTA boundaries; counts in estimated persons, share in percent','metadata_path':source+'.metadata.json','source_urls':meta.get('source_url')}],
 'verified_evidence':{'rows':len(gdf),'unique_nta_ids':int(gdf.nta2020.nunique()),'valid_estimates':int(valid.sum()),'no_valid_estimate':int((~valid).sum()),'geometry_valid':bool(gdf.geometry.is_valid.all()),'crs_input':str(gdf.crs),'display_crs':'EPSG:2263','max_share_recalculation_difference_percentage_points':maxerr,'mapped_share_range_pct':[float(valid_map.age65_share_pct.min()),float(valid_map.age65_share_pct.max())]},
 'artifacts':[png,pdf,csv],
 'completed_operations':['Reconciled percentage field against numerator and denominator','Checked unique NTA keys, valid geometries, missing estimates, and share ranges','Reprojected geometry to EPSG:2263 for display','Created map, data table, and export'],
 'unresolved_assumptions':['ACS sampling margins of error are not propagated in supplied data','Source data metadata labels tract-to-NTA estimates exploratory and recommends independent statistical review before publication','No external source/API verification was possible in this environment; map is explicitly labeled as exploratory'],
 'validation_gates':['Correct numerator/denominator and units','No-estimate remains distinct from zero','All percentages reconcile with source attributes','Map class boundaries and visual order match legend','Source/time/geography/method/limitations stated','Inspect saved rendered image'],
 'next_action':'Inspect the rendered PNG; if legible, deliver with the caveat that estimates require independent review before formal policy use.'
}
statepath=os.path.join(workspace,'skill_task_state.json')
json.dump(state,open(statepath,'w'),indent=2)
print(json.dumps({'png':png,'pdf':pdf,'csv':csv,'rows':len(gdf),'mapped':int(valid.sum()),'missing':int((~valid).sum()),'range':[float(valid_map.age65_share_pct.min()),float(valid_map.age65_share_pct.max())],'max_error':maxerr,'map_bounds':mapdf.total_bounds.tolist(),'state':statepath},indent=2))