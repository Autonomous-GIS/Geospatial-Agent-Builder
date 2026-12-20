import os, json
import pandas as pd, geopandas as gpd
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from matplotlib.colors import BoundaryNorm

D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE']
h=pd.read_csv(os.path.join(D,'hospitals.csv'))
pop=pd.read_csv(os.path.join(D,'county_population.csv'),dtype={'GEOID':str})
counties=gpd.read_file(os.path.join(D,'counties.geojson'))
# Explicitly limit records and county/pops to Texas. Retain all recorded statuses.
tx=h.loc[h.state.eq('TX')].copy()
tx['GEOID']=tx['county_fips'].astype('int64').astype(str).str.zfill(5)
tx['status']=tx['status'].fillna('UNKNOWN').str.upper()
txpop=pop.loc[pop.state_name.eq('Texas')].copy()
txcounties=counties.loc[counties['STATEFP'].astype(str).str.zfill(2).eq('48')].copy()
txcounties['GEOID']=txcounties['GEOID'].astype(str).str.zfill(5)

# Build full county table from population data, retaining zero-count counties.
all_counts=tx.groupby('GEOID').size().rename('recorded_hospital_count')
open_counts=tx.loc[tx.status.eq('OPEN')].groupby('GEOID').size().rename('records_marked_open')
closed_counts=tx.loc[tx.status.eq('CLOSED')].groupby('GEOID').size().rename('records_marked_closed')
values=txpop[['GEOID','county_name','population_2024']].merge(all_counts,on='GEOID',how='left').merge(open_counts,on='GEOID',how='left').merge(closed_counts,on='GEOID',how='left')
for c in ['recorded_hospital_count','records_marked_open','records_marked_closed']:
    values[c]=values[c].fillna(0).astype(int)
values['recorded_hospitals_per_100k']=values.recorded_hospital_count / values.population_2024 * 100000
values=values.rename(columns={'GEOID':'county_fips_5digit','county_name':'county','population_2024':'population_2024'})
values=values.sort_values('county_fips_5digit')
values.to_csv(os.path.join(W,'mapped_values.csv'),index=False,float_format='%.4f')

# Project data in Texas-centred Albers for display.
crs='EPSG:3083'
ct=txcounties.merge(values,left_on='GEOID',right_on='county_fips_5digit',how='left',validate='one_to_one').to_crs(crs)
pts=gpd.GeoDataFrame(tx,geometry=gpd.points_from_xy(tx.longitude,tx.latitude),crs='EPSG:4326').to_crs(crs)
assert len(tx)==798 and len(ct)==254 and int(values.recorded_hospital_count.sum())==len(tx)
assert tx[['longitude','latitude']].notna().all().all() and tx.longitude.between(-180,180).all() and tx.latitude.between(-90,90).all()
assert values.population_2024.gt(0).all() and len(values)==254

# Shared map styling
plt.rcParams.update({'font.family':'DejaVu Sans','axes.titleweight':'bold'})
fig,ax=plt.subplots(figsize=(10,8.4),facecolor='white')
ct.boundary.plot(ax=ax,color='#cbd3d8',linewidth=.35,zorder=1)
opened=pts.loc[pts.status.eq('OPEN')]
closed=pts.loc[pts.status.eq('CLOSED')]
unknown=pts.loc[~pts.status.isin(['OPEN','CLOSED'])]
opened.plot(ax=ax,markersize=8.5,color='#126782',alpha=.72,edgecolor='white',linewidth=.18,zorder=3)
closed.plot(ax=ax,markersize=23,marker='x',color='#d45a31',linewidth=1.15,zorder=4)
if len(unknown): unknown.plot(ax=ax,markersize=14,marker='^',color='#6f4e7c',zorder=5)
ax.set_axis_off()
ax.set_title('Recorded hospital locations in Texas',loc='left',fontsize=19,pad=18,color='#172b3a')
ax.text(0,1.005,'798 source records • 739 marked OPEN • 59 marked CLOSED',transform=ax.transAxes,ha='left',va='bottom',fontsize=10.5,color='#405563')
legend=[Line2D([0],[0],marker='o',color='none',markerfacecolor='#126782',markeredgecolor='white',markersize=8,label='Marked OPEN'),Line2D([0],[0],marker='x',color='#d45a31',linestyle='none',markersize=8,label='Marked CLOSED')]
if len(unknown): legend.append(Line2D([0],[0],marker='^',color='none',markerfacecolor='#6f4e7c',markersize=7,label='Other / unknown status'))
ax.legend(handles=legend,loc='lower left',frameon=True,framealpha=.96,facecolor='white',edgecolor='#d5dde2',fontsize=9,title='Source status',title_fontsize=9)
ax.text(0,-.035,'Locations plotted from source coordinates; markers may overlap. A recorded site does not confirm current operation or service availability.',transform=ax.transAxes,ha='left',va='top',fontsize=8,color='#536671')
ax.text(1,-.035,'Sources: hospitals.csv • Texas county boundaries: counties.geojson',transform=ax.transAxes,ha='right',va='top',fontsize=8,color='#536671')
ax.set_xlim(ct.total_bounds[0]-35000,ct.total_bounds[2]+35000);ax.set_ylim(ct.total_bounds[1]-35000,ct.total_bounds[3]+35000)
fig.subplots_adjust(left=.035,right=.98,top=.91,bottom=.11)
fig.savefig(os.path.join(W,'texas_hospital_locations.png'),dpi=220,bbox_inches='tight',facecolor='white');plt.close(fig)

# Rate map with fixed, interpretable per-100k classes. Preserve high rates as top-coded visual class.
bins=[0,2,5,10,20,float('inf')]
labels=['0','>0–2','>2–5','>5–10','>10–20','>20']
colors=['#f4f6f5','#d7e9e7','#a8d4ce','#63b8ad','#258b91','#12516d']
# create categorical classes explicitly (zero distinct)
r=ct['recorded_hospitals_per_100k']
classes=pd.cut(r, bins=bins, labels=labels, include_lowest=True, right=True)
# pd.cut first interval covers 0–2; assign zero class separately
class_values=classes.astype('object').to_numpy()
class_values[r.to_numpy()==0]='0'
from matplotlib.colors import ListedColormap
cmap=ListedColormap(colors)
class_to_i={label:i for i,label in enumerate(labels)}
indices=pd.Series(class_values,index=ct.index).map(class_to_i).astype(int)
ct_plot=ct.copy();ct_plot['_class']=indices
fig,ax=plt.subplots(figsize=(10,8.4),facecolor='white')
ct_plot.plot(ax=ax,column='_class',cmap=cmap,vmin=0,vmax=len(colors)-1,linewidth=.32,edgecolor='white',zorder=1)
ct_plot.boundary.plot(ax=ax,color='#aab8bd',linewidth=.25,zorder=2)
ax.set_axis_off()
ax.set_title('Recorded hospitals relative to county population',loc='left',fontsize=18,pad=18,color='#172b3a')
ax.text(0,1.005,'Recorded hospital entries per 100,000 residents • Texas counties • population: 2024',transform=ax.transAxes,ha='left',va='bottom',fontsize=10.2,color='#405563')
handles=[Patch(facecolor=colors[i],edgecolor='white',label=labels[i]) for i in range(len(labels))]
ax.legend(handles=handles,title='Recorded entries per\n100,000 residents',loc='lower left',frameon=True,framealpha=.97,facecolor='white',edgecolor='#d5dde2',fontsize=9,title_fontsize=9,labelspacing=.55)
ax.text(0,-.035,'County rate = all Texas hospital records (including CLOSED listings) ÷ 2024 population × 100,000. Top class is open-ended; high rates in sparsely populated counties can reflect small denominators.',transform=ax.transAxes,ha='left',va='top',fontsize=8,color='#536671',wrap=True)
ax.text(1,-.065,'Sources: hospitals.csv • county_population.csv • counties.geojson',transform=ax.transAxes,ha='right',va='top',fontsize=8,color='#536671')
ax.set_xlim(ct.total_bounds[0]-35000,ct.total_bounds[2]+35000);ax.set_ylim(ct.total_bounds[1]-35000,ct.total_bounds[3]+35000)
fig.subplots_adjust(left=.035,right=.98,top=.91,bottom=.13)
fig.savefig(os.path.join(W,'texas_hospital_comparison.png'),dpi=220,bbox_inches='tight',facecolor='white');plt.close(fig)
print('outputs:')
for f in ['texas_hospital_locations.png','texas_hospital_comparison.png','mapped_values.csv']:
 p=os.path.join(W,f);print(f,os.path.getsize(p))
print('records',len(tx),'counties',len(values),'status',tx.status.value_counts().to_dict(),'total county counts',values.recorded_hospital_count.sum(),'rate min/max',values.recorded_hospitals_per_100k.min(),values.recorded_hospitals_per_100k.max())