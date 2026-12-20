import os, geopandas as gpd, pandas as pd, numpy as np, mapclassify, matplotlib.pyplot as plt
from matplotlib.patches import Patch
from matplotlib.colors import ListedColormap
root=os.environ['AGENT_DATA_DIR']; out=os.environ['AGENT_WORKSPACE']
g=gpd.read_file(os.path.join(root,'counties.geojson')); d=pd.read_csv(os.path.join(root,'county_population.csv'),dtype={'GEOID':str})
pa=g.loc[g.STATEFP=='42'].merge(d.loc[d.state_name=='Pennsylvania',['GEOID','population_2024']],on='GEOID',how='left',validate='one_to_one')
pa['density_per_sq_mi']=pa.population_2024/pa.CENSUSAREA
q=mapclassify.Quantiles(pa.density_per_sq_mi.to_numpy(),k=5); j=mapclassify.NaturalBreaks(pa.density_per_sq_mi.to_numpy(),k=5)
for name,clf in [('quantile',q),('jenks',j)]: pa[name+'_class']=np.searchsorted(clf.bins,pa.density_per_sq_mi.to_numpy(),side='left')+1
fmt=lambda x:f'{x:,.1f}'
def labels(bins):
 lo=0.; result=[]
 for hi in bins: result.append(f'{fmt(lo)}–{fmt(hi)}'); lo=hi
 return result
qlabs=labels(q.bins); jlabs=labels(j.bins)
colors=['#eff3ff','#bdd7e7','#6baed6','#3182bd','#08519c']
pap=pa.to_crs('EPSG:3857')
def make(method, heading, subtitle, bounds, labs, filename):
 fig=plt.figure(figsize=(11,7.6),facecolor='white')
 ax=fig.add_axes([.035,.08,.72,.77])
 pap.plot(column=method+'_class',ax=ax,cmap=ListedColormap(colors),vmin=1,vmax=5,edgecolor='white',linewidth=.55)
 pap.dissolve().boundary.plot(ax=ax,color='#34495e',linewidth=1.1)
 ax.set_axis_off(); ax.set_aspect('equal')
 fig.text(.035,.955,heading,ha='left',va='top',fontsize=19,fontweight='bold',color='#172b4d')
 fig.text(.035,.905,subtitle,ha='left',va='top',fontsize=10.5,color='#46566a')
 handles=[Patch(facecolor=colors[i],edgecolor='none',label=f'{i+1}. {labs[i]}') for i in range(5)]
 fig.legend(handles=handles,title='Population density\n(people / sq mi)',loc='center left',bbox_to_anchor=(.775,.49),frameon=True,framealpha=1,facecolor='white',edgecolor='#d9e0e8',fontsize=9.5,title_fontsize=10.2,handlelength=1.5,labelspacing=.65,borderpad=.9)
 fig.text(.775,.18,'County-level measure\n2024 population ÷ Census\nland area (sq mi).\n\nSource files: county_population.csv;\ncounties.geojson.',ha='left',va='top',fontsize=8.5,color='#526174',linespacing=1.35)
 fig.text(.97,.025,'Pennsylvania county boundaries',ha='right',va='bottom',fontsize=8.5,color='#526174')
 fig.savefig(os.path.join(out,filename),dpi=220,bbox_inches='tight',facecolor='white'); plt.close(fig)
make('quantile','Pennsylvania county population density','A • Quantiles (5 classes; near-equal county counts)',q.bins,qlabs,'pa_density_map_a.png')
make('jenks','Pennsylvania county population density','B • Natural breaks / Jenks (5 classes; minimizes within-class variation)',j.bins,jlabs,'pa_density_map_b.png')
# Final class table, explicit numeric break intervals in both approaches
csv=pa[['GEOID','NAME','population_2024','CENSUSAREA','density_per_sq_mi','quantile_class','jenks_class']].copy().rename(columns={'NAME':'county','CENSUSAREA':'land_area_sq_mi'})
csv['quantile_range_people_sq_mi']=csv.quantile_class.map(lambda c:qlabs[int(c)-1)
csv['jenks_range_people_sq_mi']=csv.jenks_class.map(lambda c:jlabs[int(c)-1)
csv.sort_values('GEOID').to_csv(os.path.join(out,'county_classes.csv'),index=False,float_format='%.3f')
print('sizes',[(x,os.path.getsize(os.path.join(out,x))) for x in ['pa_density_map_a.png','pa_density_map_b.png','county_classes.csv']]); print('breaks',q.bins,j.bins)
print('Jenks high-density counties',pa.loc[pa.jenks_class>=3,['NAME','density_per_sq_mi','jenks_class']].sort_values('density_per_sq_mi').to_string(index=False))