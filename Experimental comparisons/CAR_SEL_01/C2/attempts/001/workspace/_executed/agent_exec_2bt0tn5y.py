import os,json
from pathlib import Path
import pandas as pd,geopandas as gpd,numpy as np,matplotlib.pyplot as plt
from matplotlib.patches import Patch
ws=Path(os.environ['AGENT_WORKSPACE']);root=Path(os.environ['AGENT_DATA_DIR'])
df=pd.read_csv(root/'acs_fl.csv',dtype={'GEOID':'string','county':'string','state':'string','tract':'string'});g=gpd.read_file(root/'tracts_fl.gpkg')
d=df.loc[df.state.eq('12')&df.county.eq('086')].rename(columns={'NAME':'estimate_name'});a=g.loc[g.GEOID.astype('string').str.startswith('12086')]
j=a.merge(d[['GEOID','estimate_name','median_household_income_usd_est','total_population_est','state','county','tract']],on='GEOID',validate='one_to_one')
x=pd.to_numeric(j.median_household_income_usd_est,errors='coerce');ok=x.notna();_,e=pd.qcut(x[ok],5,retbins=True);f=[int(np.floor(z)) for z in e[1:-1]]
labs=[f'≤ ${f[0]:,}']+[f'${f[i-1]+1:,}–${f[i]:,}' for i in range(1,4)]+[f'${f[-1]+1:,}–${int(x.max()):,}'];shown=[s.replace('$',r'\$') for s in labs]
cid=pd.Series(pd.NA,index=j.index,dtype='Int64');cid.loc[ok]=np.searchsorted(e[1:-1],x[ok].to_numpy(),side='left')+1;j['class_rank']=cid
j['class_label']=j.class_rank.map({i+1:labs[i] for i in range(5)}).astype('string')
j[['GEOID','estimate_name','state','county','tract','total_population_est','median_household_income_usd_est','class_rank','class_label']].sort_values('GEOID').to_csv(ws/'mapped_values.csv',index=False,na_rep='')
colors=['#eff3ff','#c6dbef','#6baed6','#2171b5','#08306b'];m=j.to_crs('EPSG:3086');counts=j.loc[ok,'class_rank'].value_counts().sort_index()
fig=plt.figure(figsize=(11,9),facecolor='white');ax=fig.add_axes([.035,.105,.69,.79])
for i,c in enumerate(colors,1):m.loc[m.class_rank.eq(i)].plot(ax=ax,color=c,edgecolor='white',linewidth=.22,zorder=2)
m.loc[~ok].plot(ax=ax,color='#eeeeee',edgecolor='#777777',linewidth=.25,hatch='///',zorder=3);m.dissolve().boundary.plot(ax=ax,color='#263238',linewidth=.8,zorder=4);ax.set_axis_off();ax.set_aspect('equal');ax.margins(.025)
fig.text(.055,.955,'Estimated median household income by census tract',fontsize=19,weight='bold',ha='left',va='top',color='#17212b')
fig.text(.055,.915,'Miami-Dade County, Florida  |  USD per household',fontsize=12.5,ha='left',va='top',color='#394b59')
handles=[Patch(facecolor=colors[i],edgecolor='#697985',label=f'{shown[i]}   ({int(counts.loc[i+1])} tracts)') for i in range(5)]+[Patch(facecolor='#eeeeee',edgecolor='#777777',hatch='///',label='No income estimate (17 tracts)')]
fig.legend(handles=handles,title='Estimated income (five within-county quantiles)',loc='upper left',bbox_to_anchor=(.755,.79),frameon=False,fontsize=10.2,title_fontsize=11.2,labelspacing=1.1,handlelength=1.7)
fig.text(.755,.46,'Each class contains 138 of\n690 tracts with reported estimates.\n\nClasses show relative rank within\nthis county, not fixed income\nstandards. Quantile breaks are\ncomputed from these data.',fontsize=10.1,ha='left',va='top',linespacing=1.4,color='#394b59')
fig.text(.055,.055,'Reference period and uncertainty metadata were not supplied. Tract shading is areal; large rural tracts occupy disproportionate map area.',fontsize=9.1,ha='left',va='bottom',color='#394b59')
fig.text(.055,.025,'Sources: supplied acs_fl.csv and tracts_fl.gpkg. See map_metadata.md for methods and limitations.',fontsize=8.7,ha='left',va='bottom',color='#52616b')
fig.savefig(ws/'miami_income_map.png',dpi=220,bbox_inches='tight',facecolor='white');plt.close(fig)
# Ensure the final regeneration was noted.
s=json.loads((ws/'skill_task_state.json').read_text());s['validation_gates']['legend_currency_format']='passed: literal dollar signs escaped for Matplotlib rendering';s['validation_gates']['rendered_image_visual_inspection']='pending final reinspection after legend rendering fix';s['next_action']='Inspect final PNG and complete.';(ws/'skill_task_state.json').write_text(json.dumps(s,indent=2))
print('render updated', (ws/'miami_income_map.png').stat().st_size,shown)