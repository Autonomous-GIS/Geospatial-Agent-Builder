import os,pandas as pd,geopandas as gpd,matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from matplotlib.colors import ListedColormap
D=os.environ['AGENT_DATA_DIR'];W=os.environ['AGENT_WORKSPACE']
h=pd.read_csv(D+'/hospitals.csv');pop=pd.read_csv(D+'/county_population.csv',dtype={'GEOID':str});b=gpd.read_file(D+'/counties.geojson')
tx=h[h.state.eq('TX')].copy();tx['status']=tx.status.fillna('UNKNOWN').str.upper(); tx['GEOID']=tx.county_fips.astype(int).astype(str).str.zfill(5)
v=pd.read_csv(W+'/mapped_values.csv',dtype={'county_fips_5digit':str});b=b[b.STATEFP.astype(str).str.zfill(2).eq('48')].copy();b['GEOID']=b.GEOID.astype(str).str.zfill(5)
c=b.merge(v,left_on='GEOID',right_on='county_fips_5digit',validate='one_to_one').to_crs('EPSG:3083')
p=gpd.GeoDataFrame(tx,geometry=gpd.points_from_xy(tx.longitude,tx.latitude),crs='EPSG:4326').to_crs('EPSG:3083')
plt.rcParams.update({'font.family':'DejaVu Sans'})
# Locations map, with clear, separate two-line footer
fig,ax=plt.subplots(figsize=(10,8.4),facecolor='white');c.boundary.plot(ax=ax,color='#cbd3d8',linewidth=.35,zorder=1)
p[p.status.eq('OPEN')].plot(ax=ax,markersize=8.5,color='#126782',alpha=.72,edgecolor='white',linewidth=.18,zorder=3)
p[p.status.eq('CLOSED')].plot(ax=ax,markersize=23,marker='x',color='#d45a31',linewidth=1.15,zorder=4)
ax.set_axis_off();ax.set_title('Recorded hospital locations in Texas',loc='left',fontsize=19,pad=18,color='#172b3a')
ax.text(0,1.005,'798 source records • 739 marked OPEN • 59 marked CLOSED',transform=ax.transAxes,ha='left',va='bottom',fontsize=10.5,color='#405563')
leg=[Line2D([0],[0],marker='o',color='none',markerfacecolor='#126782',markeredgecolor='white',markersize=8,label='Marked OPEN'),Line2D([0],[0],marker='x',color='#d45a31',linestyle='none',markersize=8,label='Marked CLOSED')]
ax.legend(handles=leg,loc='lower left',frameon=True,framealpha=.96,facecolor='white',edgecolor='#d5dde2',fontsize=9,title='Source status',title_fontsize=9)
ax.text(0,-.035,'Locations plotted from source coordinates; markers may overlap. Recorded listings do not confirm current operation or service availability.',transform=ax.transAxes,ha='left',va='top',fontsize=8,color='#536671')
ax.text(0,-.075,'Sources: hospitals.csv • counties.geojson',transform=ax.transAxes,ha='left',va='top',fontsize=8,color='#536671')
ax.set_xlim(c.total_bounds[0]-35000,c.total_bounds[2]+35000);ax.set_ylim(c.total_bounds[1]-35000,c.total_bounds[3]+35000)
fig.subplots_adjust(left=.035,right=.98,top=.91,bottom=.16);fig.savefig(W+'/texas_hospital_locations.png',dpi=220,bbox_inches='tight',facecolor='white');plt.close(fig)
# Rate map with separate footer lines
r=c.recorded_hospitals_per_100k;ix=[0 if a==0 else 1 if a<=2 else 2 if a<=5 else 3 if a<=10 else 4 if a<=20 else 5 for a in r];c=c.copy();c['_class']=ix
colors=['#f4f6f5','#d7e9e7','#a8d4ce','#63b8ad','#258b91','#12516d'];labels=['0','>0–2','>2–5','>5–10','>10–20','>20']
fig,ax=plt.subplots(figsize=(10,8.4),facecolor='white');c.plot(ax=ax,column='_class',cmap=ListedColormap(colors),vmin=0,vmax=5,linewidth=.32,edgecolor='white',zorder=1);c.boundary.plot(ax=ax,color='#aab8bd',linewidth=.25,zorder=2)
ax.set_axis_off();ax.set_title('Recorded hospitals relative to county population',loc='left',fontsize=18,pad=18,color='#172b3a')
ax.text(0,1.005,'Recorded hospital entries per 100,000 residents • Texas counties • population: 2024',transform=ax.transAxes,ha='left',va='bottom',fontsize=10.2,color='#405563')
ax.legend(handles=[Patch(facecolor=colors[i],edgecolor='white',label=labels[i]) for i in range(6)],title='Recorded entries per\n100,000 residents',loc='lower left',frameon=True,framealpha=.97,facecolor='white',edgecolor='#d5dde2',fontsize=9,title_fontsize=9,labelspacing=.55)
ax.text(0,-.035,'County rate = all Texas hospital records (including CLOSED listings) ÷ 2024 population × 100,000. Top class is open-ended;',transform=ax.transAxes,ha='left',va='top',fontsize=8,color='#536671')
ax.text(0,-.060,'high rates in sparsely populated counties can reflect small denominators.',transform=ax.transAxes,ha='left',va='top',fontsize=8,color='#536671')
ax.text(0,-.095,'Sources: hospitals.csv • county_population.csv • counties.geojson',transform=ax.transAxes,ha='left',va='top',fontsize=8,color='#536671')
ax.set_xlim(c.total_bounds[0]-35000,c.total_bounds[2]+35000);ax.set_ylim(c.total_bounds[1]-35000,c.total_bounds[3]+35000)
fig.subplots_adjust(left=.035,right=.98,top=.91,bottom=.20);fig.savefig(W+'/texas_hospital_comparison.png',dpi=220,bbox_inches='tight',facecolor='white');plt.close(fig)
print('Updated maps; sizes',*[os.path.getsize(W+'/'+f) for f in ['texas_hospital_locations.png','texas_hospital_comparison.png']])