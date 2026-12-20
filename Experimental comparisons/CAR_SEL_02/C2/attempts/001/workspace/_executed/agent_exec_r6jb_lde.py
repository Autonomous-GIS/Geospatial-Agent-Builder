import os, json, platform
from pathlib import Path
import pandas as pd, geopandas as gpd, matplotlib
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap, BoundaryNorm
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
import numpy as np

root=Path(os.environ['AGENT_DATA_DIR']); out=Path(os.environ['AGENT_WORKSPACE']); out.mkdir(parents=True,exist_ok=True)
h=pd.read_csv(root/'hospitals.csv')
pop=pd.read_csv(root/'county_population.csv')
counties=gpd.read_file(root/'counties.geojson')
# Texas subset; IDs and statuses remain source-record values.
tx=h.loc[h['state'].eq('TX')].copy()
tx['county_fips']=tx['county_fips'].astype(str).str.zfill(5)
tx['hospital_id']=tx['hospital_id'].astype(str)
# audit counts and coordinate checks
valid_coord=tx['longitude'].between(-180,180)&tx['latitude'].between(-90,90)&tx['longitude'].notna()&tx['latitude'].notna()
state_window=tx['longitude'].between(-107,-93)&tx['latitude'].between(25,37)
assert valid_coord.all() and state_window.all()
assert tx['hospital_id'].is_unique
assert set(tx['status'].dropna().unique()) <= {'OPEN','CLOSED'}
# Match the complete Texas county set using padded 5-digit FIPS.
pop_tx=pop.loc[pop['state_name'].eq('Texas')].copy()
pop_tx['GEOID']=pop_tx['GEOID'].astype(str).str.zfill(5)
county_tx=counties.loc[counties['STATEFP'].astype(str).str.zfill(2).eq('48')].copy()
county_tx['GEOID']=county_tx['GEOID'].astype(str).str.zfill(5)
assert pop_tx.GEOID.is_unique and county_tx.GEOID.is_unique
assert len(pop_tx)==254 and len(county_tx)==254
assert set(pop_tx.GEOID)==set(county_tx.GEOID)
# Every TX row's county ID should have a corresponding boundary/population record.
assert set(tx.county_fips).issubset(set(pop_tx.GEOID))
stat=tx.groupby(['county_fips','status']).size().unstack(fill_value=0)
for status in ['OPEN','CLOSED']:
    if status not in stat: stat[status]=0
stat=stat[['OPEN','CLOSED']].rename(columns={'OPEN':'open_records','CLOSED':'closed_records'})
stat['all_records']=stat.sum(axis=1)
values=pop_tx[['GEOID','county_fips','county_name','population_2024']].merge(stat,left_on='GEOID',right_index=True,how='left')
values[['open_records','closed_records','all_records']]=values[['open_records','closed_records','all_records']].fillna(0).astype(int)
values['open_records_per_100k']=values.open_records/values.population_2024*100000
assert values.population_2024.gt(0).all() and len(values)==254
assert int(values.open_records.sum())==int((tx.status=='OPEN').sum())
assert int(values.closed_records.sum())==int((tx.status=='CLOSED').sum())
# Join data to matching boundary geometries, then project for the Texas-wide display.
mapdf=county_tx.merge(values,left_on='GEOID',right_on='GEOID',how='left',validate='one_to_one')
assert mapdf.open_records.notna().all()
crs_display='EPSG:3083' # Texas Centric Albers Equal Area; suitable state-scale display.
mapdf=mapdf.to_crs(crs_display)
points=gpd.GeoDataFrame(tx,geometry=gpd.points_from_xy(tx.longitude,tx.latitude),crs='EPSG:4326').to_crs(crs_display)
# CSV: keep numeric FIPS as zero-padded string for stable joinability.
csvcols=['GEOID','county_name','population_2024','open_records','closed_records','all_records','open_records_per_100k']
values[csvcols].sort_values('GEOID').to_csv(out/'mapped_values.csv',index=False,float_format='%.6f')

# Shared extent / clean cartographic framing.
minx,miny,maxx,maxy=mapdf.total_bounds
padx=(maxx-minx)*0.035; pady=(maxy-miny)*0.035
extent=(minx-padx,maxx+padx,miny-pady,maxy+pady)
county_fill='#f3f5f7'; county_edge='#c3cbd2'; state_edge='#34495e'

# Map 1: reported facility points; status encoded, no point displacement.
fig,ax=plt.subplots(figsize=(10.2,8.2),facecolor='white')
mapdf.plot(ax=ax,color=county_fill,edgecolor=county_edge,linewidth=.32,zorder=1)
# Status groups, all TX records included; overlapping locations intentionally not jittered.
colors={'OPEN':'#1769aa','CLOSED':'#d05a2a'}
for status, marker, size in [('OPEN','o',15),('CLOSED','X',25)]:
    pts=points[points.status.eq(status)]
    pts.plot(ax=ax,color=colors[status],marker=marker,markersize=size,alpha=.78,
             linewidth=.35,edgecolor='white',zorder=3 if status=='OPEN' else 4)
mapdf.dissolve().boundary.plot(ax=ax,color=state_edge,linewidth=1.0,zorder=2)
ax.set_xlim(extent[0],extent[1]); ax.set_ylim(extent[2],extent[3]); ax.set_aspect('equal'); ax.axis('off')
ax.set_title('Recorded hospital locations in Texas',loc='left',fontsize=19,fontweight='bold',color='#183247',pad=14)
ax.text(0,1.005,'All 798 Texas records shown; status is as coded in the supplied register',transform=ax.transAxes,
        ha='left',va='bottom',fontsize=10.5,color='#455a64')
handles=[Line2D([0],[0],marker='o',color='none',markerfacecolor=colors['OPEN'],markeredgecolor='white',markersize=8,label='OPEN (739)'),
         Line2D([0],[0],marker='X',color='none',markerfacecolor=colors['CLOSED'],markeredgecolor='white',markersize=8,label='CLOSED (59)')]
ax.legend(handles=handles,loc='lower left',frameon=True,framealpha=.97,facecolor='white',edgecolor='#d6dde2',fontsize=10,title='Recorded status',title_fontsize=10)
fig.text(.02,.025,'Source: supplied hospitals.csv. Points are reported coordinates; county context: supplied counties.geojson.\nRecords include multiple facility types and are not a verified complete inventory or evidence of service availability.',fontsize=8.7,color='#53636d',va='bottom')
fig.subplots_adjust(left=.02,right=.98,top=.90,bottom=.12)
fig.savefig(out/'texas_hospital_locations.png',dpi=220,bbox_inches='tight',facecolor='white')
plt.close(fig)

# Map 2: county active-record count, and population-normalized count.
count_bounds=[0,1,2,4,7,18,81]
count_labels=['0','1','2–3','4–6','7–17','18–80']
count_colors=['#f1f3f5','#d7e7f2','#a9cde2','#72add0','#3887b5','#14527a']
rate_bounds=[0,1,3,6,12,25,81]
rate_labels=['0','>0–<1','1–<3','3–<6','6–<12','12–<25','25–81']
rate_colors=['#f1f3f5','#fff0c2','#fdd17e','#f9a25b','#ed6a43','#c93635','#762a4e']
fig,axes=plt.subplots(1,2,figsize=(14.2,8.0),facecolor='white')
for ax,col,bounds,colorset,title,subtitle,labels,unit in [
    (axes[0],'open_records',count_bounds,count_colors,'Open-record count','Count per county',count_labels,'facilities'),
    (axes[1],'open_records_per_100k',rate_bounds,rate_colors,'Open records per 100,000 residents','2024 population denominator',rate_labels,'per 100,000')]:
    cmap=ListedColormap(colorset)
    norm=BoundaryNorm(bounds,cmap.N,clip=True)
    mapdf.plot(ax=ax,column=col,cmap=cmap,norm=norm,edgecolor='white',linewidth=.34,zorder=1)
    mapdf.dissolve().boundary.plot(ax=ax,color=state_edge,linewidth=.9,zorder=2)
    ax.set_xlim(extent[0],extent[1]); ax.set_ylim(extent[2],extent[3]); ax.set_aspect('equal'); ax.axis('off')
    ax.set_title(title,fontsize=14,fontweight='bold',color='#183247',loc='left',pad=6)
    ax.text(0,1.005,subtitle,transform=ax.transAxes,ha='left',va='bottom',fontsize=9,color='#53636d')
    patches=[Patch(facecolor=c,label=l,edgecolor='white') for c,l in zip(colorset,labels)]
    ax.legend(handles=patches,title=unit,loc='lower left',ncol=2,frameon=True,framealpha=.97,
              fontsize=8,title_fontsize=8,borderpad=.55,labelspacing=.35,columnspacing=.85)
fig.suptitle('Texas county hospital-record comparison',x=.06,y=.97,ha='left',fontsize=19,fontweight='bold',color='#183247')
fig.text(.06,.925,'Only records marked OPEN are counted; all supplied facility types are retained. The rate is open records ÷ 2024 county population × 100,000.',fontsize=10,color='#455a64')
fig.text(.06,.025,'Sources: supplied hospitals.csv, county_population.csv (2024), and counties.geojson. Counts are registered records, not capacity or access.\nCounty rates can be unstable in sparsely populated counties; cross-border use, completeness, status, and facility eligibility are not independently verified.',fontsize=8.6,color='#53636d',va='bottom')
fig.subplots_adjust(left=.055,right=.97,top=.86,bottom=.16,wspace=.04)
fig.savefig(out/'texas_hospital_comparison.png',dpi=220,bbox_inches='tight',facecolor='white')
plt.close(fig)

# Save compact inspectable methodology/audit state.
summary={
 'objective':'Create a Texas facility-location map and county maps comparing OPEN hospital-register counts with county population.',
 'definitions':{'location_map':'All records with state=TX (798), symbols separated by supplied status; no records displaced.',
                'county_numerator':'Rows marked OPEN (739), retaining all listed facility types; CLOSED (59) retained only in location map and CSV.',
                'rate':'OPEN records / 2024 county population * 100000; descriptive ratio, not access/capacity.',
                'geography':'254 Texas counties matched by five-digit GEOID/FIPS.'},
 'method':'CSV inspection; validate TX coordinate ranges and unique hospital IDs; aggregate by county FIPS; one-to-one join to county population/boundary; display in EPSG:3083; choropleth intervals fixed to include full observed range.',
 'inputs':{'hospitals.csv':{'records':len(h),'provenance':'user-provided local input; internal source field present but not independently verified'},
           'county_population.csv':{'records':len(pop),'population_year':2024,'provenance':'user-provided local input'},
           'counties.geojson':{'features':len(counties),'crs':str(counties.crs),'provenance':'user-provided local input'}},
 'verified_evidence':{'texas_hospital_records':len(tx),'unique_ids':int(tx.hospital_id.nunique()),'open':int((tx.status=='OPEN').sum()),'closed':int((tx.status=='CLOSED').sum()),
                      'coordinates_within_valid_ranges':bool(valid_coord.all()),'coordinates_within_broad_texas_window':bool(state_window.all()),
                      'county_joined':len(mapdf),'counties_with_zero_open_records':int((values.open_records==0).sum()),
                      'max_open_count':int(values.open_records.max()),'max_rate_per_100k':float(values.open_records_per_100k.max()),
                      'total_tx_population':int(values.population_2024.sum()),'projected_crs':crs_display},
 'artifacts':['texas_hospital_locations.png','texas_hospital_comparison.png','mapped_values.csv'],
 'assumptions_and_limits':['Input records and coordinates are as supplied; no independent source/license/completeness or location validation available offline.',
                           'The register has nine facility types, including long-term care, psychiatric, rehabilitation and other categories; all types retained, so these are register-record measures rather than a narrowly defined acute-care inventory.',
                           'OPEN status is taken literally from the input, not operationally verified.',
                           'Population denominator is supplied 2024 county population; ratios are ecological and do not model cross-county/cross-border care, capacity, travel, need or utilization.',
                           'Location markers may overlap at coincident or near-coincident scales; no displacement applied.'],
 'validation':{'row_totals_reconciled':True,'all_254_counties_have_population_and_geometry':True,'county_ids_cover_all_tx_hospital_rows':True,'all_rates_calculated_from_positive_population':True,'images_saved':True},
 'software':{'pandas':pd.__version__,'geopandas':gpd.__version__,'matplotlib':matplotlib.__version__},
 'next_action':'Visually inspect the two rendered maps and confirm saved artifacts reopen.'}
(out/'skill_task_state.json').write_text(json.dumps(summary,indent=2))
print(json.dumps({'outputs':{f.name:f.stat().st_size for f in [out/'texas_hospital_locations.png',out/'texas_hospital_comparison.png',out/'mapped_values.csv']},'summary':summary['verified_evidence'],'software':summary['software']},indent=2))