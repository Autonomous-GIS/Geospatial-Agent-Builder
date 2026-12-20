import os, json, math
from pathlib import Path
import numpy as np, pandas as pd, geopandas as gpd, matplotlib.pyplot as plt
from matplotlib.patches import Patch
from matplotlib.colors import to_hex
from datetime import datetime

root=Path(os.environ['AGENT_DATA_DIR']); ws=Path(os.environ['AGENT_WORKSPACE'])
ws.mkdir(parents=True,exist_ok=True)
# Read minimally typed source records; retain identifiers as strings.
data=pd.read_csv(root/'acs_fl.csv',dtype={'GEOID':'string','state':'string','county':'string','tract':'string'})
areas=gpd.read_file(root/'tracts_fl.gpkg',layer='tracts')
county='086'
measure='median_household_income_usd_est'
d=data.loc[data['state'].eq('12') & data['county'].eq(county)].copy()
a=areas.loc[areas['GEOID'].astype('string').str.startswith('12'+county)].copy()
# Independent join and geometry/data coverage audit.
assert data.GEOID.notna().all() and areas.GEOID.notna().all()
assert data.GEOID.is_unique and areas.GEOID.is_unique
assert d.GEOID.is_unique and a.GEOID.astype('string').is_unique
assert set(d.GEOID)==set(a.GEOID.astype('string'))
assert len(d)==len(a)==707
joined=a.merge(d[['GEOID','NAME',measure,'total_population_est','poverty_universe_est','below_poverty_est','state','county','tract']],on='GEOID',how='left',validate='one_to_one',indicator=True)
assert len(joined)==len(a) and joined['_merge'].eq('both').all()
joined=joined.drop(columns='_merge')
joined[measure]=pd.to_numeric(joined[measure],errors='coerce')
valid=joined[measure].notna()
assert joined.geometry.notna().all() and (~joined.geometry.is_empty).all() and joined.geometry.is_valid.all()
assert joined.crs is not None and int(valid.sum())==690 and int((~valid).sum())==17
vals=joined.loc[valid,measure]
assert np.isfinite(vals).all()
# Relative within-county ranks: five quantile classes, with explicit computed cutoffs.
_, edges=pd.qcut(vals,q=5,retbins=True,duplicates='raise')
assert len(edges)==6 and np.all(np.diff(edges)>0)
class_id=pd.Series(pd.NA,index=joined.index,dtype='Int64')
class_id.loc[valid]=np.searchsorted(edges[1:-1],vals.to_numpy(),side='left')+1
joined['class_rank']=class_id
nclass=joined.loc[valid,'class_rank'].value_counts().sort_index()
assert nclass.to_dict()=={1:138,2:138,3:138,4:138,5:138}
# All recorded source income values are whole-dollar estimates; integer-friendly interval labels.
inner_floors=[int(np.floor(x)) for x in edges[1:-1]]
labels=[f"≤ ${inner_floors[0]:,}"]
for i in range(1,len(inner_floors)):
    labels.append(f"${inner_floors[i-1]+1:,}–${inner_floors[i]:,}")
labels.append(f"${inner_floors[-1]+1:,}–${int(vals.max()):,}")
joined['class_label']=joined['class_rank'].map({i+1:labels[i] for i in range(5)}).astype('string')
colors=['#eff3ff','#c6dbef','#6baed6','#2171b5','#08306b']
# Project to Florida Albers for legible county-wide rendering.
map_gdf=joined.to_crs('EPSG:3086')
assert map_gdf.crs.to_epsg()==3086
fig=plt.figure(figsize=(11,9),facecolor='white')
ax=fig.add_axes([0.035,0.105,0.69,0.79])
for k,col in enumerate(colors,1):
    z=map_gdf.loc[map_gdf.class_rank.eq(k)]
    z.plot(ax=ax,color=col,edgecolor='white',linewidth=0.22,zorder=2)
missing=map_gdf.loc[~valid]
missing.plot(ax=ax,color='#eeeeee',edgecolor='#777777',linewidth=0.25,hatch='///',zorder=3)
# Highlight outer county limit using dissolved tract boundaries.
map_gdf.dissolve().boundary.plot(ax=ax,color='#263238',linewidth=0.8,zorder=4)
ax.set_axis_off(); ax.set_aspect('equal')
ax.margins(0.025)
fig.text(0.055,0.955,'Estimated median household income by census tract',fontsize=19,weight='bold',ha='left',va='top',color='#17212b')
fig.text(0.055,0.915,'Miami-Dade County, Florida  |  USD per household',fontsize=12.5,ha='left',va='top',color='#394b59')
# Custom legend ensures intervals and unknown data are explicit.
handles=[Patch(facecolor=colors[i],edgecolor='#697985',label=f"{labels[i]}   ({int(nclass.loc[i+1])} tracts)") for i in range(5)]
handles.append(Patch(facecolor='#eeeeee',edgecolor='#777777',hatch='///',label='No income estimate (17 tracts)'))
fig.legend(handles=handles,title='Estimated income (five within-county quantiles)',loc='upper left',bbox_to_anchor=(0.755,0.79),frameon=False,fontsize=10.2,title_fontsize=11.2,labelspacing=1.1,handlelength=1.7)
fig.text(0.755,0.46,'Each class contains 138 of\n690 tracts with reported estimates.\n\nClasses show relative rank within\nthis county, not fixed income\nstandards. Quantile breaks are\ncomputed from these data.',fontsize=10.1,ha='left',va='top',linespacing=1.4,color='#394b59')
fig.text(0.055,0.055,'Estimates’ reference period and uncertainty metadata were not supplied. Tract shading is an area-level summary, not household-level location.',fontsize=9.1,ha='left',va='bottom',color='#394b59')
fig.text(0.055,0.025,'Sources: supplied acs_fl.csv and tracts_fl.gpkg. See map_metadata.md for methods and limitations.',fontsize=8.7,ha='left',va='bottom',color='#52616b')
out=ws/'miami_income_map.png'
fig.savefig(out,dpi=220,bbox_inches='tight',facecolor='white')
plt.close(fig)
# CSV deliverable: every county tract, including unknown estimates.
export_cols=['GEOID','NAME','state','county','tract','total_population_est',measure,'class_rank','class_label']
out_csv=ws/'mapped_values.csv'
joined[export_cols].sort_values('GEOID').to_csv(out_csv,index=False,na_rep='')
# Method metadata with complete trace of units, joins, classification and constraints.
meta=f'''# Miami-Dade County tract income map — metadata

## Deliverables
- `miami_income_map.png` — static choropleth, 220 dpi.
- `mapped_values.csv` — one row per Miami-Dade tract in the boundary file, including tracts without an income estimate.

## Measure and geographic support
- **Mapped variable:** `median_household_income_usd_est`, the supplied estimate of median household income, in nominal USD as encoded in the input. It is mapped as provided; no inflation adjustment or rate calculation was made.
- **Geography:** census tracts in Miami-Dade County, Florida (state FIPS `12`, county FIPS `086`), keyed by 11-character `GEOID`.
- **Reference period:** not documented in the supplied table. No year is asserted in the map title or metadata.
- **Boundary vintage:** not documented in the supplied GeoPackage. The GeoPackage layer is `tracts`, with CRS EPSG:4326; the map was reprojected to EPSG:3086 (NAD83 / Florida GDL Albers) for display.

## Inputs and provenance
- `acs_fl.csv` (read-only input): statewide table; fields include tract identifiers, population estimate, poverty counts, and median household income estimate. The source record does not provide a release/vintage, reference period, margin of error, or source citation. The filename is not treated as proof of a particular ACS release.
- `tracts_fl.gpkg` (read-only input): statewide polygon layer `tracts`; CRS EPSG:4326. The dataset does not document a tract boundary vintage in its layer metadata.
- These are the only data inputs used. The delivered map therefore represents the supplied estimates and boundaries, not independently verified current official values.

## Join and validation
- Filtered rows to state `12` and county `086` in the table and polygon layer; joined on string `GEOID` using a left, one-to-one join.
- Table rows: {len(d):,}; matching county polygons: {len(a):,}; matched after join: {len(joined):,}; unmatched table IDs: 0; polygons without table records: 0. The join preserves the 707 county polygons.
- All 707 geometries are present, non-empty, valid MultiPolygons; source CRS is EPSG:4326. All mapped values are finite where present.
- Income estimate missing: {int((~valid).sum())} tracts (shown with gray hatch, not treated as zero). Income available: {int(valid.sum())} tracts. The table has {int(pd.to_numeric(d['total_population_est'],errors='coerce').eq(0).sum())} tracts with zero estimated total population; this direct median-income estimate was not normalized by population.
- Input income estimates range from ${vals.min():,.0f} to ${vals.max():,.0f}. Counts and estimates were not changed in the exported CSV.

## Classification and visual encoding
- Five **quantile** classes calculated from the 690 non-missing tract estimates within Miami-Dade County. This supports relative within-county ranking; it does not define policy thresholds and is not suitable for direct comparison with another map unless the same breaks and compatible data/geography are used.
- Computed quantile cut points (USD, interpolated): {', '.join(f'${x:,.2f}' for x in edges[1:-1])}. Since supplied values are whole-dollar estimates, legend intervals are shown as: { '; '.join(labels) }.
- Class counts: {', '.join(f'{int(nclass.loc[i])} in class {i}' for i in range(1,6))}; quantile classes each contain 138 tracts. No exact break ties split across classes.
- Ordered blue sequential palette; missing estimates are separately hatched. Polygons depict tract-level areal estimates, not uniform conditions within tracts or individual households.

## Interpretation and limitations
- Income estimates are not accompanied by uncertainty or margin-of-error fields, so precision and statistical significance cannot be assessed from the supplied files. The period and boundary vintage are unknown, limiting temporal and cross-geography comparability.
- Quantile classes communicate relative ordering only. Areal pattern depends on tract boundaries and scale; visual area is not population. This map does not identify household locations, establish causal relationships, or prove spatial clustering/hotspots.
- The supplied data is not independently source-verified (offline analysis; no external evidence was available).

## Reproducibility
- Software versions: GeoPandas {gpd.__version__}; pandas {pd.__version__}; NumPy {np.__version__}; Matplotlib {plt.matplotlib.__version__}.
- Join field: `GEOID`; filter: `state == '12' and county == '086'`; classification: `pandas.qcut`, 5 quantiles; missing estimates excluded from class breaks and retained as no-data; output projection EPSG:3086.
- Output CSV includes GEOID, tract name, state/county/tract identifiers, supplied population and income estimate fields, class rank (1=lowest), and class label. Empty estimate/class cells denote unavailable estimate, not zero.
'''
(ws/'map_metadata.md').write_text(meta,encoding='utf-8')
# Compact inspectable task record.
state={
 'objective':'Public-report choropleth of tract-level estimated median household income in Miami-Dade County, Florida; deliver PNG, metadata, mapped values CSV.',
 'definitions':{'geography':'Census tracts, FL state FIPS 12 / Miami-Dade county FIPS 086; GEOID join.','measure':'median_household_income_usd_est as supplied, USD; period unspecified.','support':'tract-level area estimates, not household point locations.'},
 'method':'Filter county from both inputs, one-to-one left join on GEOID, audit coverage/geometries, map 5 within-county quantiles with explicit breaks and distinct missing-data hatch; project display to EPSG:3086.',
 'inputs':[{'path':str(root/'acs_fl.csv'),'date':'period/release unavailable','units':'income USD estimate, population estimate','provenance':'supplied local file; internal period/source citation not provided'},{'path':str(root/'tracts_fl.gpkg'),'date':'boundary vintage unavailable','units':'tract polygons; EPSG:4326','provenance':'supplied local file; tract vintage not documented'}],
 'verified_evidence':{'tracts':707,'matched':707,'income_nonmissing':690,'income_missing':17,'geometry_valid_nonempty':707,'income_range_usd':[float(vals.min()),float(vals.max())],'quantile_edges_usd':[float(v) for v in edges], 'class_counts':{str(k):int(v) for k,v in nclass.items()}},
 'operations_completed':['filtered to county 086','validated one-to-one keys and complete GEOID set equality','joined and preserved all 707 polygons','computed quantile classes on non-null values','exported mapped values CSV and map image','wrote method and limitation metadata'],
 'unresolved_assumptions':['income reference period/release and uncertainty unavailable','tract boundary vintage unavailable','estimate source citation not present in inputs'],
 'validation_gates':{'counts_and_join':'passed','missingness_distinct_from_zero':'passed','class_assignment_counts':'passed','render_visual_inspection':'pending'},
 'artifacts':[str(ws/'miami_income_map.png'),str(ws/'map_metadata.md'),str(out_csv)],
 'next_action':'Inspect rendered image at actual size; final validation.'}
(ws/'skill_task_state.json').write_text(json.dumps(state,indent=2),encoding='utf-8')
print('saved',out, out.stat().st_size,'bytes')
print('saved',out_csv,out_csv.stat().st_size,'bytes')
print('saved metadata', (ws/'map_metadata.md').stat().st_size,'bytes')
print('edges',edges.tolist(),'labels',labels,'counts',nclass.to_dict())
print('csv dimensions',pd.read_csv(out_csv).shape)
