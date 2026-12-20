import os,json, numpy as np,pandas as pd, geopandas as gpd, matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE']; os.makedirs(W,exist_ok=True)
h=pd.read_csv(D+'/hospitals.csv'); pop=pd.read_csv(D+'/county_population.csv')
tx=h[h.state.astype(str).str.upper().eq('TX')].copy()
# Harmonize county identifiers to five-character Texas FIPS.
tx['county_fips5']=tx['county_fips'].astype('Int64').astype(str).str.zfill(5)
pop_tx=pop[pop.state_fips.astype(int).eq(48)].copy(); pop_tx['county_fips5']=pop_tx.GEOID.astype(str).str.zfill(5)
counts=tx.groupby('county_fips5').size()
vals=pop_tx.merge(counts.rename('hospital_count'),left_on='county_fips5',right_index=True,how='left')
vals['hospital_count']=vals.hospital_count.fillna(0).astype(int)
vals['hospitals_per_100k']=vals.hospital_count/vals.population_2024*100000
# County geometries
with open(D+'/counties.geojson') as f: gj=json.load(f)
features=[f for f in gj['features'] if str(f['properties']['GEOID']).zfill(5).startswith('48')]
gdf=gpd.GeoDataFrame.from_features(features,crs='EPSG:4326')
gdf['GEOID']=gdf['GEOID'].astype(str).str.zfill(5)
gdf=gdf.merge(vals[['county_fips5','hospital_count','hospitals_per_100k']],left_on='GEOID',right_on='county_fips5',how='left')
# palette + styling
bg='#f7f5f0'; ink='#172b3a'; muted='#536878'; line='#ffffff'
colors=['#f2f0ec','#dcebe7','#b9d9d0','#87bdae','#559b8c','#317a70','#174d4d']
bins=[0,2,5,10,20,40,np.inf]
labels=['0','0.1–2','>2–5','>5–10','>10–20','>20–40','>40']
def base(ax):
 ax.set_facecolor(bg); ax.set_xlim(-106.9,-93.3); ax.set_ylim(25.7,36.7); ax.set_aspect('equal'); ax.axis('off')
def heading(fig,title,sub):
 fig.text(.065,.94,title,fontsize=24,fontweight='bold',color=ink,ha='left',va='top')
 fig.text(.065,.895,sub,fontsize=11,color=muted,ha='left',va='top')
# Locations map
fig=plt.figure(figsize=(12,9),facecolor=bg)
heading(fig,'TEXAS  /  RECORDED HOSPITAL LOCATIONS','Every Texas record in the supplied hospital file • locations shown at reported coordinates')
ax=fig.add_axes([.055,.12,.78,.73]); base(ax)
gdf.plot(ax=ax,facecolor='#e9e7e1',edgecolor='#c7c8c4',linewidth=.38,zorder=1)
# all Texas records, including records marked CLOSED; plotted as recorded
ax.scatter(tx.longitude,tx.latitude,s=21,c='#b4483f',edgecolors='white',linewidths=.45,alpha=.88,zorder=3)
fig.text(.855,.77,f'{len(tx):,}',ha='center',fontsize=27,color='#b4483f',fontweight='bold')
fig.text(.855,.73,'recorded\nlocations',ha='center',fontsize=10,color=ink,linespacing=1.35)
fig.text(.855,.62,f"{(tx.status=='OPEN').sum():,} open  ·  {(tx.status=='CLOSED').sum():,} closed",ha='center',fontsize=8.7,color=muted,wrap=True)
fig.text(.065,.065,'Source: hospitals.csv  •  Includes all TX rows (OPEN and CLOSED); overlapping markers may conceal nearby facilities.',fontsize=8.5,color=muted)
fig.savefig(os.path.join(W,'texas_hospital_locations.png'),dpi=200,facecolor=bg,bbox_inches='tight')
plt.close(fig)
# Choropleth with explicit rate classes
fig=plt.figure(figsize=(12,9),facecolor=bg)
heading(fig,'TEXAS  /  HOSPITALS RELATIVE TO POPULATION','County hospital records per 100,000 residents  •  2024 county population')
ax=fig.add_axes([.055,.12,.78,.73]); base(ax)
# classify values: zero separate, then rate cutpoints
edges=[0,2,5,10,20,40]
def color_for(v):
 if v==0:return colors[0]
 if v<=2:return colors[1]
 if v<=5:return colors[2]
 if v<=10:return colors[3]
 if v<=20:return colors[4]
 if v<=40:return colors[5]
 return colors[6]
gdf['fill']=gdf.hospitals_per_100k.map(color_for)
gdf.plot(ax=ax,color=gdf['fill'],edgecolor='white',linewidth=.48,zorder=1)
# Bold state outline for geographic frame
# Draw boundary overlay in dark subtle stroke
boundary=gdf.dissolve()
boundary.boundary.plot(ax=ax,color='#73817f',linewidth=.9,zorder=2)
handles=[Patch(facecolor=c,edgecolor='none',label=l) for c,l in zip(colors,labels)]
leg=ax.legend(handles=handles,title='Hospitals per 100,000',loc='lower left',bbox_to_anchor=(.012,.012),frameon=True,framealpha=.97,facecolor='#fffefa',edgecolor='#dedbd3',fontsize=9,title_fontsize=9,labelspacing=.65,borderpad=.9)
leg.get_title().set_color(ink)
fig.text(.855,.77,f'{len(vals):,}',ha='center',fontsize=27,color=ink,fontweight='bold')
fig.text(.855,.73,'Texas\ncounties',ha='center',fontsize=10,color=ink,linespacing=1.35)
fig.text(.855,.62,f"{(vals.hospital_count==0).sum()} counties\nwith no recorded\nhospital",ha='center',fontsize=9,color=muted,linespacing=1.35)
fig.text(.065,.065,'Rate = all recorded Texas hospital locations (including CLOSED status) ÷ 2024 county population × 100,000. Small-population counties can have high rates.',fontsize=8.5,color=muted)
fig.savefig(os.path.join(W,'texas_hospital_comparison.png'),dpi=200,facecolor=bg,bbox_inches='tight')
plt.close(fig)
# Export full county data
out=vals[['county_fips5','county_name','population_2024','hospital_count','hospitals_per_100k']].copy()
out=out.rename(columns={'county_fips5':'county_fips','county_name':'county','population_2024':'population_2024'})
out['hospitals_per_100k']=out.hospitals_per_100k.round(4)
out=out.sort_values('county_fips')
out.to_csv(os.path.join(W,'mapped_values.csv'),index=False)
print('wrote',[(f,os.path.getsize(os.path.join(W,f))) for f in ['texas_hospital_locations.png','texas_hospital_comparison.png','mapped_values.csv']])
print('rows',len(out),'count sum',out.hospital_count.sum(),'pop sum',out.population_2024.sum(),'missing rates',out.hospitals_per_100k.isna().sum())