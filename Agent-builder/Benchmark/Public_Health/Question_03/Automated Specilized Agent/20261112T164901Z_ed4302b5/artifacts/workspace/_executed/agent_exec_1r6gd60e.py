import os,pandas as pd,geopandas as gpd,numpy as np,matplotlib.pyplot as plt
from matplotlib.colors import Normalize
D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE']; s=pd.read_csv(os.path.join(D,'svi_nyc_tracts.csv'),dtype={'FIPS':str}); s['RPL_THEMES']=pd.to_numeric(s.RPL_THEMES,errors='coerce').mask(lambda z:z<0)
files={'Bronx':'places_tracts_bronx.gpkg','Brooklyn':'places_tracts_brooklyn.gpkg','Queens':'places_tracts_queens.gpkg'}
fig,axs=plt.subplots(2,3,figsize=(15,10),constrained_layout=True)
for j,(b,f) in enumerate(files.items()):
 g=gpd.read_file(os.path.join(D,f)); g['GEOID']=g.GEOID.astype(str); g=g.merge(s[['FIPS','RPL_THEMES']],left_on='GEOID',right_on='FIPS',how='left',validate='one_to_one')
 g['asthma_num']=pd.to_numeric(g.casthma_crudeprev,errors='coerce'); g['RPL_THEMES']=pd.to_numeric(g.RPL_THEMES,errors='coerce').mask(lambda z:z<0)
 common=g.asthma_num.notna() & g.RPL_THEMES.notna()
 g['asthma_common']=g.asthma_num.where(common); g['svi_common']=g.RPL_THEMES.where(common)
 for row,col,cmap,vmin,vmax in [(0,'asthma_common','YlOrRd',6,17),(1,'svi_common','PuBu',0,1)]:
  g.plot(column=col,ax=axs[row,j],cmap=cmap,vmin=vmin,vmax=vmax,missing_kwds={'color':'#dedede','edgecolor':'white','linewidth':.12})
 axs[0,j].set_title(b); axs[0,j].set_axis_off(); axs[1,j].set_axis_off()
fig.suptitle('Modeled adult current-asthma prevalence and supplied SVI rank by tract\nBoth panels restricted to tracts with nonmissing values in both files; tract vintage not verified',fontsize=14)
fig.colorbar(plt.cm.ScalarMappable(norm=Normalize(6,17),cmap='YlOrRd'),ax=axs[0,:],orientation='horizontal',fraction=.05,pad=.03).set_label('Modeled adult current-asthma prevalence (%)')
fig.colorbar(plt.cm.ScalarMappable(norm=Normalize(0,1),cmap='PuBu'),ax=axs[1,:],orientation='horizontal',fraction=.05,pad=.03).set_label('Supplied RPL_THEMES relative-rank field (0–1; metadata not supplied)')
axs[0,0].set_ylabel('Asthma'); axs[1,0].set_ylabel('SVI')
out=os.path.join(W,'asthma_svi_bronx_brooklyn_queens.png'); fig.savefig(out,dpi=180,bbox_inches='tight'); plt.close(fig)
print(out)
