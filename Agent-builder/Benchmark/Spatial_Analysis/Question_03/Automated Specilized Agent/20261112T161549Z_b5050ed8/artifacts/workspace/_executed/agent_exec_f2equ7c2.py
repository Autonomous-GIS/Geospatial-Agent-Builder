import os, geopandas as gpd, pandas as pd, numpy as np, matplotlib.pyplot as plt, matplotlib as mpl
D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE']
fig,axes=plt.subplots(1,2,figsize=(14,9),constrained_layout=True)
all_metrics=[]
for ax,b in zip(axes,['brooklyn','queens']):
 s=gpd.read_file(f'{D}/schools_{b}.gpkg'); n=gpd.read_file(f'{D}/nta_population_{b}.gpkg')
 sj=gpd.sjoin(s,n[['nta2020','geometry']],how='left',predicate='within')
 counts=sj.groupby('nta2020').size()
 n=n.copy(); n['school_records']=n.nta2020.map(counts).fillna(0).astype(int)
 valid=n.total_population_estimate.notna()&(n.total_population_estimate>0)
 borough_rate=len(s)/n.total_population_estimate.sum()*10000
 n['records_per_10000']=np.where(valid,n.school_records/n.total_population_estimate*10000,np.nan)
 n['relative_to_borough']=n.records_per_10000/borough_rate
 n['borough']=b.title()
 n[['borough','nta2020','ntaname','total_population_estimate','school_records','records_per_10000','relative_to_borough']].to_csv(os.path.join(W,f'{b}_nta_school_population.csv'),index=False)
 all_metrics.append(n[['borough','nta2020','ntaname','total_population_estimate','school_records','records_per_10000','relative_to_borough']])
 # populated denominator areas choropleth, no denominator gray
 n.loc[~valid].plot(ax=ax,color='#dddddd',edgecolor='white',linewidth=.35)
 n.loc[valid].plot(ax=ax,column='records_per_10000',cmap='YlOrRd',vmin=0,vmax=6,
                   edgecolor='white',linewidth=.35,legend=False,missing_kwds={'color':'#dddddd'})
 # aggregate records sharing exact input coordinates into marker size; marker means record coordinates, size reveals colocated rows
 g=s.groupby(['Longitude','Latitude']).size().rename('records_at_point').reset_index()
 sizes=8+10*np.sqrt(g.records_at_point.values)
 ax.scatter(g.Longitude,g.Latitude,s=sizes,c='#283747',alpha=.75,linewidths=.25,edgecolors='white',zorder=3)
 ax.set_title(f'{b.title()} — school records per 10,000 residents',fontsize=13,weight='bold')
 ax.set_axis_off()
 ax.margins(.04)
# shared color bar and footnote legend
norm=mpl.colors.Normalize(vmin=0,vmax=6)
sm=mpl.cm.ScalarMappable(norm=norm,cmap='YlOrRd'); sm.set_array([])
cb=fig.colorbar(sm,ax=axes,location='bottom',fraction=.045,pad=.02,shrink=.72)
cb.set_label('School point records per 10,000 estimated residents (NTA); clipped at 6 for display')
fig.suptitle('Public-school point-record distribution vs. neighborhood population\nBrooklyn and Queens, NYC NTAs',fontsize=16,weight='bold')
fig.text(.5,.002,'Dark dots show geocoded record locations; larger dots indicate more records at identical coordinates. Gray = population denominator unavailable. Not a capacity or access map.',ha='center',fontsize=9)
fig.savefig(os.path.join(W,'brooklyn_queens_school_population_map.png'),dpi=210,bbox_inches='tight')
pd.concat(all_metrics).to_csv(os.path.join(W,'brooklyn_queens_nta_school_population.csv'),index=False)
print('saved files',os.listdir(W))
