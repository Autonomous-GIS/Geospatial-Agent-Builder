import os,json
from pathlib import Path
import numpy as np,pandas as pd,geopandas as gpd,matplotlib.pyplot as plt
from matplotlib.patches import Patch
root=Path(os.environ['AGENT_DATA_DIR']);ws=Path(os.environ['AGENT_WORKSPACE']);ws.mkdir(exist_ok=True,parents=True)
df=pd.read_csv(root/'acs_fl.csv',dtype={'GEOID':'string','state':'string','county':'string','tract':'string'})
areas=gpd.read_file(root/'tracts_fl.gpkg',layer='tracts')
county='086'; income='median_household_income_usd_est'
d=df.loc[df.state.eq('12')&df.county.eq(county)].copy();a=areas.loc[areas.GEOID.astype('string').str.startswith('12086')].copy()
assert len(d)==len(a)==707 and d.GEOID.is_unique and a.GEOID.is_unique
assert set(d.GEOID)==set(a.GEOID.astype('string'))
d=d.rename(columns={'NAME':'estimate_name'})
joined=a.merge(d[['GEOID','estimate_name',income,'total_population_est','poverty_universe_est','below_poverty_est','state','county','tract']],on='GEOID',how='left',validate='one_to_one',indicator=True)
assert len(joined)==707 and joined._merge.eq('both').all()
joined=joined.drop(columns='_merge');joined[income]=pd.to_numeric(joined[income],errors='coerce')
valid=joined[income].notna();v=joined.loc[valid,income]
assert valid.sum()==690 and joined.geometry.notna().all() and (~joined.geometry.is_empty).all() and joined.geometry.is_valid.all()
assert np.isfinite(v).all()
_,edges=pd.qcut(v,5,retbins=True,duplicates='raise'); floors=[int(np.floor(x)) for x in edges[1:-1]]
classes=pd.Series(pd.NA,index=joined.index,dtype='Int64');classes.loc[valid]=np.searchsorted(edges[1:-1],v.to_numpy(),side='left')+1
joined['class_rank']=classes
counts=joined.loc[valid,'class_rank'].value_counts().sort_index();assert counts.to_dict()=={1:138,2:138,3:138,4:138,5:138}
labels=[f'≤ ${floors[0]:,}']+[f'${floors[i-1]+1:,}–${floors[i]:,}' for i in range(1,4)]+[f'${floors[-1]+1:,}–${int(v.max()):,}']
joined['class_label']=joined.class_rank.map({i+1:labels[i] for i in range(5)}).astype('string')
colors=['#eff3ff','#c6dbef','#6baed6','#2171b5','#08306b'];mapped=joined.to_crs('EPSG:3086')
fig=plt.figure(figsize=(11,9),facecolor='white');ax=fig.add_axes([.035,.105,.69,.79])
for i,c in enumerate(colors,1): mapped.loc[mapped.class_rank.eq(i)].plot(ax=ax,color=c,edgecolor='white',linewidth=.22,zorder=2)
mapped.loc[~valid].plot(ax=ax,color='#eeeeee',edgecolor='#777777',linewidth=.25,hatch='///',zorder=3)
mapped.dissolve().boundary.plot(ax=ax,color='#263238',linewidth=.8,zorder=4)
ax.set_axis_off();ax.set_aspect('equal');ax.margins(.025)
fig.text(.055,.955,'Estimated median household income by census tract',fontsize=19,weight='bold',ha='left',va='top',color='#17212b')
fig.text(.055,.915,'Miami-Dade County, Florida  |  USD per household',fontsize=12.5,ha='left',va='top',color='#394b59')
handles=[Patch(facecolor=colors[i],edgecolor='#697985',label=f'{labels[i]}   ({int(counts.loc[i+1])} tracts)') for i in range(5)]
handles.append(Patch(facecolor='#eeeeee',edgecolor='#777777',hatch='///',label='No income estimate (17 tracts)'))
fig.legend(handles=handles,title='Estimated income (five within-county quantiles)',loc='upper left',bbox_to_anchor=(.755,.79),frameon=False,fontsize=10.2,title_fontsize=11.2,labelspacing=1.1,handlelength=1.7)
fig.text(.755,.46,'Each class contains 138 of\n690 tracts with reported estimates.\n\nClasses show relative rank within\nthis county, not fixed income\nstandards. Quantile breaks are\ncomputed from these data.',fontsize=10.1,ha='left',va='top',linespacing=1.4,color='#394b59')
fig.text(.055,.055,'Estimates’ reference period and uncertainty metadata were not supplied. Tract shading is an area-level summary, not household-level location.',fontsize=9.1,ha='left',va='bottom',color='#394b59')
fig.text(.055,.025,'Sources: supplied acs_fl.csv and tracts_fl.gpkg. See map_metadata.md for methods and limitations.',fontsize=8.7,ha='left',va='bottom',color='#52616b')
fig.savefig(ws/'miami_income_map.png',dpi=220,bbox_inches='tight',facecolor='white');plt.close(fig)
cols=['GEOID','estimate_name','state','county','tract','total_population_est',income,'class_rank','class_label']
joined[cols].sort_values('GEOID').to_csv(ws/'mapped_values.csv',index=False,na_rep='')
# Assert saved tabular deliverable remains one row per tract and values/classes reconstruct.
out=pd.read_csv(ws/'mapped_values.csv',dtype={'GEOID':'string','class_rank':'Int64'})
assert len(out)==707 and out.GEOID.is_unique and out[income].notna().sum()==690
assert out.class_rank.value_counts().sort_index().to_dict()=={1:138,2:138,3:138,4:138,5:138}
meta=f'''# Miami-Dade County tract income map — metadata

## Deliverables
- `miami_income_map.png` — static choropleth, 220 dpi.
- `mapped_values.csv` — one row per Miami-Dade tract in the boundary file, including tracts without an income estimate.

## Measure and geographic support
- **Mapped variable:** `median_household_income_usd_est`, the supplied estimate of median household income, in USD as encoded in the input. No inflation adjustment or rate calculation was made.
- **Geography:** census tracts in Miami-Dade County, Florida (state FIPS `12`, county FIPS `086`), keyed by 11-character `GEOID`.
- **Reference period:** not documented in the supplied table. No year is asserted.
- **Boundary vintage:** not documented in the supplied GeoPackage. Layer `tracts` is stored in EPSG:4326; display projection is EPSG:3086 (NAD83 / Florida GDL Albers).

## Inputs and provenance
- `acs_fl.csv` (read-only input): statewide table with tract identifiers and estimates including population and median household income. The input does not provide a release/vintage, reference period, margin of error, or source citation. The filename is not treated as proof of a particular ACS release.
- `tracts_fl.gpkg` (read-only input): statewide polygon layer `tracts`; boundary vintage is not documented in its layer metadata.
- These are the only data inputs used. The map depicts the supplied estimates and boundaries, not independently verified current official values.

## Join and validation
- Filtered both inputs to state `12` and county `086`; left one-to-one join on string `GEOID`.
- Table rows: {len(d):,}; county polygons: {len(a):,}; matched: {len(joined):,}; unmatched table IDs: 0; polygons without table records: 0. All 707 polygons were preserved.
- All 707 geometries are non-empty, valid MultiPolygons. Source CRS is EPSG:4326. Income values are finite where present.
- Income estimate missing: 17 tracts (gray hatch, not treated as zero); income available: 690. The table has {int(pd.to_numeric(d.total_population_est,errors='coerce').eq(0).sum())} tracts with zero estimated total population; income was mapped as supplied, not normalized by population.
- Input income estimates range from ${v.min():,.0f} to ${v.max():,.0f}. Values are unchanged in the CSV.

## Classification and visual encoding
- Five **quantile** classes computed from the 690 non-missing Miami-Dade tract estimates. This is for within-county relative ranking, not a set of policy thresholds; comparisons to other maps require common breaks and compatible data/geography.
- Interpolated quantile cut points (USD): {', '.join(f'${x:,.2f}' for x in edges[1:-1])}. Values supplied are whole-dollar estimates; displayed integer intervals are **{'; '.join(labels)}**.
- Counts: {', '.join(f'{int(counts.loc[i])} in class {i}' for i in range(1,6))}; 138 tracts per class. No repeated value at a break was divided between classes.
- Ordered sequential blue palette; missing estimates have a distinct gray hatch. Shading represents tract-level areal estimates, not a uniform condition within tracts or locations of individual households.

## Interpretation and limitations
- No uncertainty/margin-of-error fields were supplied; precision and statistical significance cannot be assessed. Unknown estimate period and boundary vintage limit temporal and cross-geography comparability.
- Quantile classes show relative ordering only. Apparent pattern depends on tract boundaries and scale; visual area is not population. This map does not locate households, establish causality, or identify statistically significant hotspots.
- The input estimates and boundaries were not independently source-verified (offline analysis; no external evidence was available).

## Reproducibility
- Software: GeoPandas {gpd.__version__}; pandas {pd.__version__}; NumPy {np.__version__}; Matplotlib {plt.matplotlib.__version__}.
- Filter: `state == '12' and county == '086'`; join: `GEOID`; classification: five `pandas.qcut` quantiles; missing income excluded from breaks and retained as no-data; map projection EPSG:3086.
- CSV fields: `GEOID`, `estimate_name`, state/county/tract, supplied population and income estimates, `class_rank` (1=lowest) and `class_label`. Blank income/class fields denote missing estimates, not zero.
'''
(ws/'map_metadata.md').write_text(meta,encoding='utf-8')
state={'objective':'Public-report choropleth of tract-level estimated median household income in Miami-Dade County, Florida; deliver PNG, metadata, mapped values CSV.','definitions':{'geography':'Census tracts, FL state FIPS 12 / Miami-Dade county FIPS 086; GEOID join.','measure':'median_household_income_usd_est as supplied, USD; reference period unknown.','support':'Tract-level areal estimates, not household point locations.'},'method':'Filter county from both inputs, audit and left join one-to-one on GEOID, map five within-county quantiles with explicit breaks and distinct missing-data hatch; project display to EPSG:3086.','inputs':[{'path':str(root/'acs_fl.csv'),'date':'period/release unavailable','units':'income USD estimate; population estimate','provenance':'supplied local file; source/date metadata not included'},{'path':str(root/'tracts_fl.gpkg'),'date':'boundary vintage unavailable','units':'tract polygons; EPSG:4326','provenance':'supplied local file'}],'verified_evidence':{'tracts':707,'matched':707,'income_nonmissing':690,'income_missing':17,'valid_geometries':707,'income_range_usd':[float(v.min()),float(v.max())],'quantile_edges_usd':[float(x) for x in edges],'class_counts':{str(k):int(x) for k,x in counts.items()}},'operations_completed':['county filtered','GEOID uniqueness and full coverage checked','one-to-one left join validated','five quantile classes computed','PNG/CSV/metadata created; output CSV reread and validated'],'unresolved_assumptions':['estimate period/release and uncertainty unavailable','tract boundary vintage unavailable','source citations unavailable in inputs'],'validation_gates':{'join_and_feature_count':'passed','missingness_distinct_from_zero':'passed','class_counts_sum_to_nonmissing':'passed','rendered_image_visual_inspection':'pending'},'artifacts':[str(ws/'miami_income_map.png'),str(ws/'map_metadata.md'),str(ws/'mapped_values.csv')],'next_action':'Inspect saved PNG visually and finalize status.'}
(ws/'skill_task_state.json').write_text(json.dumps(state,indent=2),encoding='utf-8')
print('png bytes', (ws/'miami_income_map.png').stat().st_size,'csv rows',len(out),'metadata bytes',(ws/'map_metadata.md').stat().st_size,'quantile floors',floors,'counts',counts.to_dict())