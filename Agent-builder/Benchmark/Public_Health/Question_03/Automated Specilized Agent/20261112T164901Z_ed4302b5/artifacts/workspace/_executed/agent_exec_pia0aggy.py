import os,pandas as pd,geopandas as gpd,numpy as np,matplotlib.pyplot as plt
from matplotlib.colors import Normalize
D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE']
s=pd.read_csv(os.path.join(D,'svi_nyc_tracts.csv'),dtype={'FIPS':str})
s['RPL_THEMES']=pd.to_numeric(s.RPL_THEMES,errors='coerce').mask(lambda z:z<0)
files={'Bronx':'places_tracts_bronx.gpkg','Brooklyn':'places_tracts_brooklyn.gpkg','Queens':'places_tracts_queens.gpkg'}
fig,axs=plt.subplots(2,3,figsize=(15,10),constrained_layout=True)
for j,(b,f) in enumerate(files.items()):
 g=gpd.read_file(os.path.join(D,f)); g['GEOID']=g.GEOID.astype(str)
 g=g.merge(s[['FIPS','RPL_THEMES']],left_on='GEOID',right_on='FIPS',how='left',validate='one_to_one')
 g['asthma_num']=pd.to_numeric(g['casthma_crudeprev'],errors='coerce')
 # Display only common support: SVI in map only for tracts with an asthma estimate.
 g['svi_common']=g.RPL_THEMES.where(g.asthma_num.notna())
 g.plot(column='asthma_num',ax=axs[0,j],cmap='YlOrRd',vmin=6,vmax=17,missing_kwds={'color':'#dedede','edgecolor':'white','linewidth':.12})
 axs[0,j].set_title(b); axs[0,j].set_axis_off()
 g.plot(column='svi_common',ax=axs[1,j],cmap='PuBu',vmin=0,vmax=1,missing_kwds={'color':'#dedede','edgecolor':'white','linewidth':.12})
 axs[1,j].set_axis_off()
fig.suptitle('Modeled adult current-asthma prevalence and supplied SVI rank by tract\nComparison panels show common data support only; tract vintage not verified',fontsize=14)
for j in range(3): axs[0,j].set_title(list(files.keys())[j])
fig.colorbar(plt.cm.ScalarMappable(norm=Normalize(6,17),cmap='YlOrRd'),ax=axs[0,:],orientation='horizontal',fraction=.05,pad=.03).set_label('Modeled adult current-asthma prevalence (%)')
fig.colorbar(plt.cm.ScalarMappable(norm=Normalize(0,1),cmap='PuBu'),ax=axs[1,:],orientation='horizontal',fraction=.05,pad=.03).set_label('Supplied RPL_THEMES relative-rank field (0–1; metadata not supplied)')
axs[0,0].set_ylabel('Asthma'); axs[1,0].set_ylabel('SVI')
out=os.path.join(W,'asthma_svi_bronx_brooklyn_queens.png'); fig.savefig(out,dpi=180,bbox_inches='tight'); plt.close(fig)
# update state with common support map and exact counts
sp=os.path.join(W,'skill_task_state.json')
import json
st=json.load(open(sp)); st['verified_evidence'] += ['Within the target counties, PLACES FIPS match SVI FIPS for all 1,807 PLACES records; SVI-only records: 14 Bronx, 28 Kings/Brooklyn, 40 Queens.','GPKGs have 361 Bronx, 805 Brooklyn, 725 Queens polygons; missing asthma estimate counts are 14, 29, 41 respectively. Brooklyn and Queens GPKGs each contain one more polygon than SVI CSV.','Common-support map revised: SVI shaded only where both layers have nonmissing values.']
st['validation_gates']=['one-to-one FIPS merge validated for PLACES-SVI source CSVs','tract estimate and SVI record coverage counted separately','negative rank sentinels excluded, not treated as zero','geometry validity checked (all polygons valid) and EPSG:4269 noted','common-support map uses consistent scales and gray missing-data category']
st['unresolved']=['PLACES vintage, years underlying model, outcome definition and boundary vintage','SVI vintage/version, rank reference population, theme indicator definitions and missing-data handling','polygon boundary vintage and membership crosswalk needed for defensible tract-to-tract comparisons','one extra polygon in Brooklyn and one in Queens GPKG relative to SVI source, requiring reconciliation']
json.dump(st,open(sp,'w'),indent=2)
print(out)
