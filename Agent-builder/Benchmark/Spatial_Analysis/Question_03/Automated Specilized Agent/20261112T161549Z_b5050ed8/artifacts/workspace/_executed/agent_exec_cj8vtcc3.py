import os, geopandas as gpd, pandas as pd, numpy as np, matplotlib.pyplot as plt, matplotlib as mpl
from matplotlib.lines import Line2D
D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE']
fig,axes=plt.subplots(1,2,figsize=(15,9))
for ax,b in zip(axes,['brooklyn','queens']):
 s=gpd.read_file(f'{D}/schools_{b}.gpkg'); n=gpd.read_file(f'{D}/nta_population_{b}.gpkg')
 sj=gpd.sjoin(s,n[['nta2020','geometry']],how='left',predicate='within')
 n['school_records']=n.nta2020.map(sj.groupby('nta2020').size()).fillna(0).astype(int)
 valid=n.total_population_estimate.notna()&(n.total_population_estimate>0)
 n['records_per_10000']=np.nan
 n.loc[valid,'records_per_10000']=n.loc[valid,'school_records']/n.loc[valid,'total_population_estimate']*10000
 n.loc[~valid].plot(ax=ax,color='#d9d9d9',edgecolor='white',linewidth=.35)
 n.loc[valid].plot(ax=ax,column='records_per_10000',cmap='YlOrRd',vmin=0,vmax=6,edgecolor='white',linewidth=.35,legend=False)
 grouped=s.groupby(['Longitude','Latitude']).size().rename('n_records').reset_index()
 # Point symbol area increases strongly for shared coordinates so clusters are visible.
 sizes=12+13*(grouped.n_records.values-1)
 ax.scatter(grouped.Longitude,grouped.Latitude,s=sizes,c='#263746',alpha=.78,linewidths=.25,edgecolors='white',zorder=3)
 ax.set_title(f'{b.title()} — record points / 10,000 residents',fontsize=13,weight='bold',pad=10)
 ax.set_axis_off(); ax.margins(.035)
fig.suptitle('Public-school record distribution relative to neighborhood population\nBrooklyn and Queens, NYC Neighborhood Tabulation Areas',fontsize=16,weight='bold',y=.96)
fig.subplots_adjust(left=.015,right=.985,bottom=.18,top=.84,wspace=.08)
sm=mpl.cm.ScalarMappable(norm=mpl.colors.Normalize(vmin=0,vmax=6),cmap='YlOrRd'); sm.set_array([])
cax=fig.add_axes([.30,.095,.40,.026])
cb=fig.colorbar(sm,cax=cax,orientation='horizontal',ticks=range(7))
cb.set_label('School point records per 10,000 estimated residents (NTA; color scale capped at 6)',labelpad=5)
handles=[Line2D([0],[0],marker='o',color='none',markerfacecolor='#263746',markeredgecolor='white',markersize=5,label='1 record'),Line2D([0],[0],marker='o',color='none',markerfacecolor='#263746',markeredgecolor='white',markersize=11,label='5 records at same coordinates')]
fig.legend(handles=handles,loc='lower center',bbox_to_anchor=(.5,.045),ncol=2,frameon=False,fontsize=9)
fig.text(.5,.012,'Gray = population denominator unavailable. Shared coordinates may be multiple schools/programs in one building; this is not a capacity or accessibility map.',ha='center',fontsize=9)
fig.savefig(os.path.join(W,'brooklyn_queens_school_population_map.png'),dpi=210,bbox_inches='tight')
print('updated map size',os.path.getsize(os.path.join(W,'brooklyn_queens_school_population_map.png')))
