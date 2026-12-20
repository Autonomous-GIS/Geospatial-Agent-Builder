import os, pandas as pd, geopandas as gpd, matplotlib.pyplot as plt, numpy as np
D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE']; s=pd.read_csv(os.path.join(D,'svi_nyc_tracts.csv'),dtype={'FIPS':str})
fig,axs=plt.subplots(2,3,figsize=(15,12),constrained_layout=True)
for j,(bn,fn) in enumerate([('Bronx','bronx'),('Brooklyn','brooklyn'),('Queens','queens')]):
 g=gpd.read_file(os.path.join(D,f'places_tracts_{fn}.gpkg')); g['GEOID']=g.GEOID.astype(str)
 asthma='casthma_crudeprev' if 'casthma_crudeprev' in g else 'casthma_crudeprev_x'
 print(fn,asthma,g[asthma].notna().sum())
 g[asthma]=pd.to_numeric(g[asthma],errors='coerce')
 g.loc[g[asthma].notna()].plot(column=asthma,ax=axs[0,j],cmap='YlOrRd',vmin=6,vmax=17,linewidth=.08,edgecolor='white')
 g.loc[g[asthma].isna()].plot(ax=axs[0,j],color='#e5e5e5',linewidth=.08,edgecolor='white')
 axs[0,j].set_title(f'{bn}: modeled current asthma (%)'); axs[0,j].set_axis_off()
 gv=g.merge(s[['FIPS','RPL_THEMES']],left_on='GEOID',right_on='FIPS',how='left')
 gv['RPL_THEMES']=pd.to_numeric(gv.RPL_THEMES,errors='coerce'); gv.loc[gv.RPL_THEMES==-999,'RPL_THEMES']=np.nan
 gv.loc[gv.RPL_THEMES.notna()].plot(column='RPL_THEMES',ax=axs[1,j],cmap='Purples',vmin=0,vmax=1,linewidth=.08,edgecolor='white')
 gv.loc[gv.RPL_THEMES.isna()].plot(ax=axs[1,j],color='#e5e5e5',linewidth=.08,edgecolor='white')
 axs[1,j].set_title(f'{bn}: supplied RPL_THEMES rank'); axs[1,j].set_axis_off()
for r,cmap,vmin,vmax,label in [(0,'YlOrRd',6,17,'Modeled prevalence (%)'),(1,'Purples',0,1,'Supplied rank (scale 0–1; missing shown gray)')]:
 sm=plt.cm.ScalarMappable(cmap=cmap,norm=plt.Normalize(vmin=vmin,vmax=vmax)); sm.set_array([])
 cb=fig.colorbar(sm,ax=axs[r,:].tolist(),orientation='horizontal',fraction=.05,pad=.02); cb.set_label(label)
fig.suptitle('Bronx, Brooklyn, and Queens tract patterns\nDescriptive display only; source vintages and rank definitions were not supplied',fontsize=15)
out=os.path.join(W,'bronx_brooklyn_queens_asthma_svi.png'); fig.savefig(out,dpi=180,bbox_inches='tight'); print(out,os.path.getsize(out))