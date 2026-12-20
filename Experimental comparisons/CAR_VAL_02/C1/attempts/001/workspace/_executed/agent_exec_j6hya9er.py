import os, geopandas as gpd, pandas as pd, numpy as np, mapclassify, matplotlib.pyplot as plt
from matplotlib.patches import Patch
from matplotlib.colors import ListedColormap
root=os.environ['AGENT_DATA_DIR']; out=os.environ['AGENT_WORKSPACE']; os.makedirs(out,exist_ok=True)
g=gpd.read_file(os.path.join(root,'counties.geojson')); d=pd.read_csv(os.path.join(root,'county_population.csv'),dtype={'GEOID':str})
pa=g.loc[g.STATEFP=='42'].copy(); pop=d.loc[d.state_name=='Pennsylvania'].copy()
pa=pa.merge(pop[['GEOID','population_2024','county_name','state_name']],on='GEOID',how='left',validate='one_to_one',indicator=True)
assert len(pa)==67 and pa['_merge'].eq('both').all() and pa.GEOID.is_unique
assert pa.CENSUSAREA.gt(0).all() and pa.population_2024.notna().all()
pa['density_per_sq_mi']=pa.population_2024/pa.CENSUSAREA
q=mapclassify.Quantiles(pa.density_per_sq_mi.to_numpy(),k=5)
j=mapclassify.NaturalBreaks(pa.density_per_sq_mi.to_numpy(),k=5)
print('quantile bins',q.bins,'counts',q.counts)
print('natural breaks',j.bins,'counts',j.counts)
# assign 1-based class labels; breaks are inclusive upper boundaries
for name,clf in [('quantile',q),('jenks',j)]:
 pa[name+'_class']=np.searchsorted(clf.bins,pa.density_per_sq_mi.to_numpy(),side='left')+1
# Labels from exact classifier bounds; lower edge is previous upper boundary, first starts at zero.
def fmt(x): return f'{x:,.1f}'
def class_labels(bins):
 lo=0.; labels=[]
 for hi in bins:
  labels.append(f'{fmt(lo)}–{fmt(hi)}'); lo=hi
 return labels
qlabs=class_labels(q.bins); jlabs=class_labels(j.bins)
# Save tidy classification table
csv=pa[['GEOID','NAME','population_2024','CENSUSAREA','density_per_sq_mi','quantile_class','jenks_class']].copy()
csv=csv.rename(columns={'NAME':'county','population_2024':'population_2024','CENSUSAREA':'land_area_sq_mi'})
csv['quantile_range_persons_sq_mi']=csv.quantile_class.map(lambda x:qlabs[int(x)-1])
csv['jenks_range_persons_sq_mi']=csv.jenks_class.map(lambda x:jlabs[int(x)-1])
csv=csv.sort_values('GEOID')
csv.to_csv(os.path.join(out,'county_classes.csv'),index=False,float_format='%.3f')
# map setup
pa_plot=pa.to_crs('EPSG:5070')
colors=['#f7fbff','#c6dbef','#6baed6','#2171b5','#08306b']

def map_one(method, title, sub, bins, labels, fname):
 cls=method+'_class'
 fig,ax=plt.subplots(figsize=(10,8),facecolor='white')
 pa_plot.plot(column=cls,ax=ax,cmap=ListedColormap(colors),vmin=1,vmax=5,
              edgecolor='white',linewidth=.55)
 # state boundary, unobtrusive
 pa_plot.dissolve().boundary.plot(ax=ax,color='#34495e',linewidth=1.15)
 ax.set_title(title,loc='left',fontsize=20,fontweight='bold',pad=22,color='#172b4d')
 ax.text(0,1.012,sub,transform=ax.transAxes,ha='left',va='bottom',fontsize=10.8,color='#46566a')
 handles=[Patch(facecolor=colors[i],edgecolor='none',label=f'{i+1}. {labels[i]}') for i in range(5)]
 ax.legend(handles=handles,title='Population density (people / sq mi)',loc='lower left',
           frameon=True,framealpha=.97,facecolor='white',edgecolor='#d9e0e8',
           fontsize=9.5,title_fontsize=10,handlelength=1.6,labelspacing=.52,borderpad=.8)
 ax.text(.99,.015,'PA county boundary • population: 2024 • area: Census land area (sq mi)',
         transform=ax.transAxes,ha='right',va='bottom',fontsize=8,color='#526174')
 ax.set_axis_off(); ax.set_aspect('equal'); fig.tight_layout()
 fig.savefig(os.path.join(out,fname),dpi=220,bbox_inches='tight',facecolor='white'); plt.close(fig)
map_one('quantile','Pennsylvania county population density','A • Quantiles (5 classes; near-equal county counts)',q.bins,qlabs,'pa_density_map_a.png')
map_one('jenks','Pennsylvania county population density','B • Natural breaks / Jenks (5 classes; minimizes within-class variation)',j.bins,jlabs,'pa_density_map_b.png')
print('saved',[(f,os.path.getsize(os.path.join(out,f))) for f in ['pa_density_map_a.png','pa_density_map_b.png','county_classes.csv']])
print('counts quantile',pa.quantile_class.value_counts().sort_index().tolist(),'jenks',pa.jenks_class.value_counts().sort_index().tolist())
print(csv.head().to_string(index=False))