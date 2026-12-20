# Rebuild final map from inputs with a small footer/layout refinement, then write audit.
import os, pandas as pd, geopandas as gpd, matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.gridspec import GridSpec
from matplotlib.ticker import MaxNLocator
DATA=os.environ['AGENT_DATA_DIR']; OUT=os.environ['AGENT_WORKSPACE']
metro=['Collin','Dallas','Denton','Ellis','Hunt','Johnson','Kaufman','Parker','Rockwall','Tarrant','Wise']
df=pd.read_csv(os.path.join(DATA,'hospitals.csv')); co=gpd.read_file(os.path.join(DATA,'counties.geojson'))
co=co[(co.STATEFP.astype(str)=='48')&co.NAME.isin(metro)].copy()
sel=df[(df.state.astype(str).str.upper()=='TX')&df.county.isin(metro)].copy()
pts=gpd.GeoDataFrame(sel,geometry=gpd.points_from_xy(sel.longitude,sel.latitude),crs='EPSG:4326')
co_m=co.to_crs('EPSG:32614'); pts_m=pts.to_crs('EPSG:32614')
joined=gpd.sjoin(pts[['hospital_id','geometry']],co[['NAME','GEOID','geometry']],how='left',predicate='within')
counts=joined.groupby('NAME').size().reindex(metro,fill_value=0)
openpts=pts_m[pts_m.status.eq('OPEN')]; closedpts=pts_m[pts_m.status.eq('CLOSED')]
NAVY='#18324b'; TEAL='#007f86'; CORAL='#d55e42'; BORDER='#71808a'; INK='#243746'; MUTED='#566875'
xmin,ymin,xmax,ymax=co_m.total_bounds; padx=(xmax-xmin)*.035; pady=(ymax-ymin)*.035
fig=plt.figure(figsize=(12.2,8.4),facecolor='white')
fig.text(.055,.955,'HOSPITAL LOCATIONS  |  DALLAS–FORT WORTH',fontsize=18,weight='bold',color=NAVY,ha='left')
fig.text(.055,.918,'Recorded sites in the 11-county metro area  •  all status values retained',fontsize=10.2,color=MUTED,ha='left')
gs=GridSpec(1,2,figure=fig,left=.045,right=.97,top=.88,bottom=.125,width_ratios=[1.65,1],wspace=.06)
ax=fig.add_subplot(gs[0,0]); co_m.plot(ax=ax,color='#f1f3ef',edgecolor=BORDER,linewidth=.9,zorder=1)
for _,r in co_m.iterrows():
 p=r.geometry.representative_point(); ax.text(p.x,p.y,r.NAME,ha='center',va='center',fontsize=7.4,color=INK,zorder=2,bbox=dict(boxstyle='round,pad=.18',fc='white',ec='none',alpha=.78))
openpts.plot(ax=ax,markersize=20,color=TEAL,alpha=.82,linewidth=0,zorder=4)
closedpts.plot(ax=ax,marker='X',markersize=22,color=CORAL,alpha=.95,linewidth=.45,zorder=5)
ax.set_xlim(xmin-padx,xmax+padx); ax.set_ylim(ymin-pady,ymax+pady); ax.set_aspect('equal'); ax.set_axis_off()
ax.set_title('Recorded point locations',loc='left',fontsize=11,weight='bold',color=INK,pad=7)
barax=fig.add_subplot(gs[0,1]); order=counts.sort_values(ascending=True)
barax.barh(order.index,order.values,color=TEAL,height=.67)
barax.set_xlim(0,max(order.max()+10,65)); barax.set_title('Recorded locations by county (count)',loc='left',fontsize=11,weight='bold',color=INK,pad=7)
barax.xaxis.set_major_locator(MaxNLocator(integer=True,nbins=5)); barax.grid(axis='x',color='#dfe5e7',lw=.7); barax.set_axisbelow(True)
barax.tick_params(axis='y',labelsize=8.5,length=0,pad=5); barax.tick_params(axis='x',labelsize=8,colors=MUTED)
for s in barax.spines.values(): s.set_visible(False)
for y,v in enumerate(order.values): barax.text(v+1,y,str(v),va='center',fontsize=8.5,color=INK)
legend=[Line2D([0],[0],marker='o',color='none',markerfacecolor=TEAL,markeredgecolor=TEAL,markersize=7,label=f'Open ({len(openpts)})'),Line2D([0],[0],marker='X',color='none',markerfacecolor=CORAL,markeredgecolor=CORAL,markersize=7,label=f'Closed ({len(closedpts)})')]
fig.legend(handles=legend,loc='lower left',bbox_to_anchor=(.055,.058),frameon=False,ncol=2,fontsize=9,handletextpad=.55,columnspacing=1.6)
fig.text(.41,.073,'County totals use point-in-polygon assignment; symbols are recorded points, not a density or risk surface.',fontsize=8.0,color=MUTED,ha='left')
fig.text(.055,.028,'Source: supplied hospitals.csv and counties.geojson  |  Projection: UTM 14N (EPSG:32614)  |  County labels show geography, not hospital-name attributes.',fontsize=7.7,color=MUTED,ha='left')
fig.savefig(os.path.join(OUT,'dfw_hospitals_map.png'),dpi=220,bbox_inches='tight',facecolor='white'); plt.close(fig)
# Audit metadata and key QA results
county_mismatch=joined.merge(sel[['hospital_id','county','county_fips']],on='hospital_id')
text_mis=county_mismatch[county_mismatch.county.ne(county_mismatch.NAME)]
fips_mis=county_mismatch[county_mismatch.county_fips.astype('Int64').astype(str).ne(county_mismatch.GEOID.astype(str))]
county_lines='\n'.join(f"| {name} | {int(counts[name])} |" for name in sorted(metro))
report=f'''# DFW hospital locations — map audit

## Deliverables
- `dfw_hospitals_map.png` — final map with county boundaries, county labels, status symbols, and county totals.
- `map_comparison.png` — initial point scatter and improved map using the same records.

## Scope and method
- **Study geography:** the 11-county Dallas–Fort Worth metropolitan grouping used here: Collin, Dallas, Denton, Ellis, Hunt, Johnson, Kaufman, Parker, Rockwall, Tarrant, and Wise counties.
- **Record selection:** `hospitals.csv` rows with `state == TX` and the reported `county` in that list. No status filter: open and closed facilities are both shown.
- **Selected records:** {len(sel)} (from {len(df)} rows in the supplied CSV); {len(openpts)} marked OPEN and {len(closedpts)} marked CLOSED. Hospital IDs are unique in the selection; repeated coordinates: {sel.duplicated(['latitude','longitude']).sum()}.
- **Coordinates:** all selected rows have coordinates; longitude range {sel.longitude.min():.6f} to {sel.longitude.max():.6f}, latitude range {sel.latitude.min():.6f} to {sel.latitude.max():.6f}. The counties GeoJSON declares EPSG:4326. CSV coordinates were treated as EPSG:4326 based on the latitude/longitude columns and plausible values; the CSV itself does not provide a CRS declaration.
- **Analysis/display CRS:** EPSG:32614 (UTM zone 14N), suitable for this local DFW extent. County boundaries and points were projected for mapping.
- **County totals:** computed by point-in-polygon assignment against the supplied county geometry, not from the CSV's county text. Each selected point matched exactly one of the 11 polygons; unassigned: {int(joined.NAME.isna().sum())}; total assigned: {int(counts.sum())}.

| County | Geographically assigned locations |
|---|---:|
{county_lines}

## Quality checks and findings
- All {len(sel)} selected coordinate pairs fell within the 11 target county polygons; there were no missing or empty point geometries. No boundary point was left unassigned by the `within` test.
- The CSV county field disagrees with the county containing the coordinate for **{len(text_mis)} records**. The `county_fips` field disagrees with the spatial county GEOID for **{len(fips_mis)} records**. The map retains the selected rows and uses geographic assignment for county totals, so such cases are placed according to their coordinates rather than silently removed.
- County counts sum to {int(counts.sum())}, reconciling to the selected-record total. Status summary reconciles to {len(openpts)} OPEN + {len(closedpts)} CLOSED = {len(sel)} records.

## Comparison / evaluation
- **Initial representation:** a single-color scatter of longitude/latitude points. It communicates a broad pattern, but has no administrative context, does not distinguish operating status, and can obscure how many records fall in each county.
- **Improved representation:** projected point map with county outlines and labels, distinct markers for OPEN vs CLOSED, plus a horizontal count chart. The comparison holds the filtered dataset constant; the improvement is explanatory context, not a change in the observed records.
- The count bars are **record counts**, not population-adjusted rates. The point map is a display of recorded locations, not KDE, a statistically tested hotspot map, service accessibility, capacity, or health risk. Marker overlap can still hide nearby sites.

## Limitations
- No observation date or reference period is provided in the inputs, so these are records as supplied, not a time-stamped current inventory.
- County selection relies on the CSV's state/county fields, while displayed county totals rely on geometry. Data-field disagreements are noted above.
- The CSV coordinate reference system is assumed from its fields; no independent positional-accuracy or facility identity validation was possible from the supplied files alone.
- Counts do not account for beds, facility size, population, travel time, health-service demand, or completeness of reporting. Interpret the map descriptively only.
'''
open(os.path.join(OUT,'map_audit.md'),'w').write(report)
print('written',[(f,os.path.getsize(os.path.join(OUT,f))) for f in ['dfw_hospitals_map.png','map_comparison.png','map_audit.md']])
print('text county disagreements',len(text_mis),'fips disagreements',len(fips_mis),'unassigned',int(joined.NAME.isna().sum()))
