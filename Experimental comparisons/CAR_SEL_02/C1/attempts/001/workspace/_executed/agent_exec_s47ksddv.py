import os, pandas as pd, geopandas as gpd, matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from matplotlib.colors import ListedColormap
D=os.environ['AGENT_DATA_DIR'];W=os.environ['AGENT_WORKSPACE']
h=pd.read_csv(D+'/hospitals.csv'); pop=pd.read_csv(D+'/county_population.csv',dtype={'GEOID':str}); counties=gpd.read_file(D+'/counties.geojson')
tx=h.loc[h.state.eq('TX')].copy();tx['GEOID']=tx.county_fips.astype('int64').astype(str).str.zfill(5);tx['status']=tx.status.fillna('UNKNOWN').str.upper()
tp=pop.loc[pop.state_name.eq('Texas')].copy(); tc=counties.loc[counties.STATEFP.astype(str).str.zfill(2).eq('48')].copy();tc['GEOID']=tc.GEOID.astype(str).str.zfill(5)
counts=tx.groupby('GEOID').size().rename('recorded_hospital_count'); op=tx[tx.status.eq('OPEN')].groupby('GEOID').size().rename('records_marked_open'); cl=tx[tx.status.eq('CLOSED')].groupby('GEOID').size().rename('records_marked_closed')
v=tp[['GEOID','county_name','population_2024']].merge(counts,on='GEOID',how='left').merge(op,on='GEOID',how='left').merge(cl,on='GEOID',how='left')
for c in ['recorded_hospital_count','records_marked_open','records_marked_closed']:v[c]=v[c].fillna(0).astype(int)
v['recorded_hospitals_per_100k']=v.recorded_hospital_count/v.population_2024*100000
v=v.rename(columns={'GEOID':'county_fips_5digit','county_name':'county'}).sort_values('county_fips_5digit')
v.to_csv(W+'/mapped_values.csv',index=False,float_format='%.4f')
ct=tc.merge(v,left_on='GEOID',right_on='county_fips_5digit',validate='one_to_one').to_crs('EPSG:3083')
pts=gpd.GeoDataFrame(tx,geometry=gpd.points_from_xy(tx.longitude,tx.latitude),crs='EPSG:4326').to_crs('EPSG:3083')
assert (len(tx),len(ct),v.recorded_hospital_count.sum())==(798,254,798)
plt.rcParams.update({'font.family':'DejaVu Sans'})
# Facility points map
fig,ax=plt.subplots(figsize=(10,8.4),facecolor='white');ct.boundary.plot(ax=ax,color='#cbd3d8',linewidth=.35,zorder=1)
pts[pts.status.eq('OPEN')].plot(ax=ax,markersize=8.5,color='#126782',alpha=.72,edgecolor='white',linewidth=.18,zorder=3)
pts[pts.status.eq('CLOSED')].plot(ax=ax,markersize=23,marker='x',color='#d45a31',linewidth=1.15,zorder=4)
unknown=pts[~pts.status.isin(['OPEN','CLOSED'])]
if len(unknown):unknown.plot(ax=ax,markersize=14,marker='^',color='#6f4e7c',zorder=5)
ax.set_axis_off();ax.set_title('Recorded hospital locations in Texas',loc='left',fontsize=19,pad=18,color='#172b3a')
ax.text(0,1.005,'798 source records • 739 marked OPEN • 59 marked CLOSED',transform=ax.transAxes,ha='left',va='bottom',fontsize=10.5,color='#405563')
leg=[Line2D([0],[0],marker='o',color='none',markerfacecolor='#126782',markeredgecolor='white',markersize=8,label='Marked OPEN'),Line2D([0],[0],marker='x',color='#d45a31',linestyle='none',markersize=8,label='Marked CLOSED')]
if len(unknown):leg.append(Line2D([0],[0],marker='^',color='none',markerfacecolor='#6f4e7c',markersize=7,label='Other / unknown status'))
ax.legend(handles=leg,loc='lower left',frameon=True,framealpha=.96,facecolor='white',edgecolor='#d5dde2',fontsize=9,title='Source status',title_fontsize=9)
ax.text(0,-.035,'Locations plotted from source coordinates; markers may overlap. A recorded site does not confirm current operation or service availability.',transform=ax.transAxes,ha='left',va='top',fontsize=8,color='#536671')
ax.text(1,-.035,'Sources: hospitals.csv • Texas county boundaries: counties.geojson',transform=ax.transAxes,ha='right',va='top',fontsize=8,color='#536671')
ax.set_xlim(ct.total_bounds[0]-35000,ct.total_bounds[2]+35000);ax.set_ylim(ct.total_bounds[1]-35000,ct.total_bounds[3]+35000)
fig.subplots_adjust(left=.035,right=.98,top=.91,bottom=.11);fig.savefig(W+'/texas_hospital_locations.png',dpi=220,bbox_inches='tight',facecolor='white');plt.close(fig)
# Count rate map: fixed thresholds with a dedicated zero class
rate=ct.recorded_hospitals_per_100k
idx=[]
for a in rate:
    idx.append(0 if a==0 else 1 if a<=2 else 2 if a<=5 else 3 if a<=10 else 4 if a<=20 else 5)
ct=ct.copy();ct['_class']=idx
labels=['0','>0–2','>2–5','>5–10','>10–20','>20']; colors=['#f4f6f5','#d7e9e7','#a8d4ce','#63b8ad','#258b91','#12516d']
fig,ax=plt.subplots(figsize=(10,8.4),facecolor='white')
ct.plot(ax=ax,column='_class',cmap=ListedColormap(colors),vmin=0,vmax=5,linewidth=.32,edgecolor='white',zorder=1)
ct.boundary.plot(ax=ax,color='#aab8bd',linewidth=.25,zorder=2)
ax.set_axis_off();ax.set_title('Recorded hospitals relative to county population',loc='left',fontsize=18,pad=18,color='#172b3a')
ax.text(0,1.005,'Recorded hospital entries per 100,000 residents • Texas counties • population: 2024',transform=ax.transAxes,ha='left',va='bottom',fontsize=10.2,color='#405563')
handles=[Patch(facecolor=colors[i],edgecolor='white',label=labels[i]) for i in range(6)]
ax.legend(handles=handles,title='Recorded entries per\n100,000 residents',loc='lower left',frameon=True,framealpha=.97,facecolor='white',edgecolor='#d5dde2',fontsize=9,title_fontsize=9,labelspacing=.55)
ax.text(0,-.035,'County rate = all Texas hospital records (including CLOSED listings) ÷ 2024 population × 100,000. Top class is open-ended; high rates in sparsely populated counties can reflect small denominators.',transform=ax.transAxes,ha='left',va='top',fontsize=8,color='#536671',wrap=True)
ax.text(1,-.065,'Sources: hospitals.csv • county_population.csv • counties.geojson',transform=ax.transAxes,ha='right',va='top',fontsize=8,color='#536671')
ax.set_xlim(ct.total_bounds[0]-35000,ct.total_bounds[2]+35000);ax.set_ylim(ct.total_bounds[1]-35000,ct.total_bounds[3]+35000)
fig.subplots_adjust(left=.035,right=.98,top=.91,bottom=.13);fig.savefig(W+'/texas_hospital_comparison.png',dpi=220,bbox_inches='tight',facecolor='white');plt.close(fig)
print('Generated:')
for f in ['texas_hospital_locations.png','texas_hospital_comparison.png','mapped_values.csv']:
 print(f,os.path.getsize(W+'/'+f))
print('QA',len(tx),len(ct),len(v),int(v.recorded_hospital_count.sum()),int(v.population_2024.sum()),'unknown statuses',int((~tx.status.isin(['OPEN','CLOSED'])).sum()))