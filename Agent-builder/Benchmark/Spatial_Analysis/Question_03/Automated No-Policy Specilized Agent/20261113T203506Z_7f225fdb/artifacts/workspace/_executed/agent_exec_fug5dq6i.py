import os, geopandas as gpd,pandas as pd,numpy as np,matplotlib.pyplot as plt
from matplotlib.colors import Normalize
D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE']
fig,axs=plt.subplots(1,2,figsize=(13,8),constrained_layout=True)
allrows=[]
for ax,b,title in zip(axs,['brooklyn','queens'],['Brooklyn','Queens']):
 s=gpd.read_file(os.path.join(D,f'schools_{b}.gpkg'))
 n=gpd.read_file(os.path.join(D,f'nta_population_{b}.gpkg'))
 j=gpd.sjoin(s,n[['nta2020','geometry']],how='left',predicate='within')
 c=j.groupby('nta2020').size()
 n['school_records']=n.nta2020.map(c).fillna(0).astype(int)
 n['records_per_10k']=n.school_records/n.total_population_estimate*10000
 n.plot(column='records_per_10k',ax=ax,cmap='YlOrRd',vmin=0,vmax=6,edgecolor='#666666',linewidth=.35,missing_kwds={'color':'#dddddd','label':'Missing population'},legend=False)
 coord_counts=s.geometry.apply(lambda g:(g.x,g.y)).value_counts()
 # each unique site plotted once; size indicates number of records at that coordinate
 site_df=pd.DataFrame(coord_counts.rename('n_records'))
 site_gdf=gpd.GeoDataFrame(site_df,geometry=gpd.points_from_xy([c[0] for c in site_df.index],[c[1] for c in site_df.index]),crs=s.crs)
 site_gdf.plot(ax=ax,color='#263746',markersize=5+site_gdf.n_records*2,alpha=.8,linewidth=0)
 ax.set_title(f'{title}: records per 10,000 residents\nDots = locations; larger dots = more co-located records',fontsize=11)
 ax.set_axis_off(); ax.set_aspect('equal')
 for _,r in n.iterrows():
  allrows.append({'borough':title,'nta2020':r.nta2020,'neighborhood':r.ntaname,'population_estimate':r.total_population_estimate,'school_records':r.school_records,'records_per_10000':r.records_per_10k})
sm=plt.cm.ScalarMappable(norm=Normalize(0,6),cmap='YlOrRd');sm.set_array([])
cb=fig.colorbar(sm,ax=axs,shrink=.7,pad=.02);cb.set_label('School records per 10,000 estimated residents')
fig.suptitle('Public-school record locations relative to neighborhood population',fontsize=15)
png=os.path.join(W,'school_records_population_brooklyn_queens.png');fig.savefig(png,dpi=180,bbox_inches='tight');plt.close(fig)
csv=os.path.join(W,'nta_school_records_population.csv');pd.DataFrame(allrows).to_csv(csv,index=False)
print(png,csv,os.path.getsize(png),len(allrows))