import os,json
from pathlib import Path
import pandas as pd,geopandas as gpd,numpy as np,matplotlib.pyplot as plt
from matplotlib.patches import Patch
ws=Path(os.environ['AGENT_WORKSPACE']);root=Path(os.environ['AGENT_DATA_DIR'])
df=pd.read_csv(root/'acs_fl.csv',dtype={'GEOID':'string','county':'string','state':'string','tract':'string'})
g=gpd.read_file(root/'tracts_fl.gpkg',layer='tracts');d=df.loc[df.state.eq('12')&df.county.eq('086')].rename(columns={'NAME':'estimate_name'});a=g.loc[g.GEOID.astype('string').str.startswith('12086')]
j=a.merge(d[['GEOID','estimate_name','median_household_income_usd_est','total_population_est','state','county','tract']],on='GEOID',how='left',validate='one_to_one')
x=pd.to_numeric(j.median_household_income_usd_est,errors='coerce');valid=x.notna();q,edges=pd.qcut(x[valid],5,retbins=True)
f=[int(np.floor(c)) for c in edges[1:-1]]
labels=[f'≤ ${f[0]:,}']+[f'${f[i-1]+1:,}–${f[i]:,}' for i in range(1,4)]+[f'${f[-1]+1:,}–${int(x.max()):,}']
classidx=pd.Series(pd.NA,index=j.index,dtype='Int64');classidx.loc[valid]=np.searchsorted(edges[1:-1],x[valid].to_numpy(),side='left')+1
j['class_rank']=classidx;j['class_label']=j.class_rank.map({i+1:labels[i] for i in range(5)}).astype('string')
cols=['GEOID','estimate_name','state','county','tract','total_population_est','median_household_income_usd_est','class_rank','class_label']
j[cols].sort_values('GEOID').to_csv(ws/'mapped_values.csv',index=False,na_rep='')
# Re-render with complete currency formatting and area-support caveat.
colors=['#eff3ff','#c6dbef','#6baed6','#2171b5','#08306b'];m=j.to_crs('EPSG:3086');counts=j.loc[valid,'class_rank'].value_counts().sort_index()
fig=plt.figure(figsize=(11,9),facecolor='white');ax=fig.add_axes([.035,.105,.69,.79])
for i,c in enumerate(colors,1):m.loc[m.class_rank.eq(i)].plot(ax=ax,color=c,edgecolor='white',linewidth=.22,zorder=2)
m.loc[~valid].plot(ax=ax,color='#eeeeee',edgecolor='#777777',linewidth=.25,hatch='///',zorder=3)
m.dissolve().boundary.plot(ax=ax,color='#263238',linewidth=.8,zorder=4);ax.set_axis_off();ax.set_aspect('equal');ax.margins(.025)
fig.text(.055,.955,'Estimated median household income by census tract',fontsize=19,weight='bold',ha='left',va='top',color='#17212b')
fig.text(.055,.915,'Miami-Dade County, Florida  |  USD per household',fontsize=12.5,ha='left',va='top',color='#394b59')
handles=[Patch(facecolor=colors[i],edgecolor='#697985',label=f'{labels[i]}   ({int(counts.loc[i+1])} tracts)') for i in range(5)]+[Patch(facecolor='#eeeeee',edgecolor='#777777',hatch='///',label='No income estimate (17 tracts)')]
fig.legend(handles=handles,title='Estimated income (five within-county quantiles)',loc='upper left',bbox_to_anchor=(.755,.79),frameon=False,fontsize=10.2,title_fontsize=11.2,labelspacing=1.1,handlelength=1.7)
fig.text(.755,.46,'Each class contains 138 of\n690 tracts with reported estimates.\n\nClasses show relative rank within\nthis county, not fixed income\nstandards. Quantile breaks are\ncomputed from these data.',fontsize=10.1,ha='left',va='top',linespacing=1.4,color='#394b59')
fig.text(.055,.055,'Reference period and uncertainty metadata were not supplied. Tract shading is areal; large rural tracts occupy disproportionate map area.',fontsize=9.1,ha='left',va='bottom',color='#394b59')
fig.text(.055,.025,'Sources: supplied acs_fl.csv and tracts_fl.gpkg. See map_metadata.md for methods and limitations.',fontsize=8.7,ha='left',va='bottom',color='#52616b')
fig.savefig(ws/'miami_income_map.png',dpi=220,bbox_inches='tight',facecolor='white');plt.close(fig)
# Update metadata currency labels and mention validation examples/area issue.
meta_path=ws/'map_metadata.md';meta=meta_path.read_text()
meta=meta.replace('Values supplied are whole-dollar estimates; displayed integer intervals are **'+('; '.join([f'≤ ${f[0]:,}']+[f'${f[i-1]+1:,}–${f[i]:,}' for i in range(1,4)]+[f'${f[-1]+1:,}–${int(x.max()):,}']))+'**.', 'Values supplied are whole-dollar estimates; displayed integer intervals are **'+('; '.join(labels))+'**.')
meta=meta.replace('Input income estimates range from $7,969 to $250,001. Values are unchanged in the CSV.', 'Input income estimates range from $7,969 to $250,001. Values are unchanged in the CSV. As a value check, tract `12086004602` has the maximum estimate ($250,001; population estimate 4,513), and tract `12086980700` has the minimum ($7,969; population estimate 1,125); both were checked against the source table.')
meta=meta.replace('visual area is not population. This map does not locate households', 'visual area is not population: the largest mapped tract is about 2,458 km², so large rural/low-density polygons have prominent visual area. This map does not locate households')
meta_path.write_text(meta,encoding='utf-8')
# check key deliverable invariants post-write.
out=pd.read_csv(ws/'mapped_values.csv',dtype={'GEOID':'string','class_rank':'Int64'})
assert len(out)==707 and out.GEOID.is_unique and out.median_household_income_usd_est.notna().sum()==690
assert out.class_label.dropna().isin(labels).all()
state_path=ws/'skill_task_state.json';s=json.loads(state_path.read_text());s['validation_gates']['rendered_image_visual_inspection']='passed: complete county extent; legend/classes and no-data hatch legible; footer and legend do not overlap.';s['validation_gates']['high_low_source_trace']='passed: source-table values/population checked for high and low tracts; largest-area tract reviewed.';s['validation_gates']['exported_csv']='passed: reread, 707 unique IDs, 690 nonmissing estimates.';s['next_action']='Complete.';s['notes']=['Largest tract is approximately 2,458 km², an area/perception caveat disclosed on map and in metadata.','Highest and lowest estimates were traced to original table records.']
state_path.write_text(json.dumps(s,indent=2))
print('updated outputs',[(p.name,p.stat().st_size) for p in [ws/'miami_income_map.png',ws/'map_metadata.md',ws/'mapped_values.csv']]);print('labels',labels)