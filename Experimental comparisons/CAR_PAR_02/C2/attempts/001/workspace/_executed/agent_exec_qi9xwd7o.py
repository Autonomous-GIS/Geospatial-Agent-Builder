import os, json, warnings
from pathlib import Path
import pandas as pd, numpy as np, geopandas as gpd, matplotlib.pyplot as plt
from matplotlib.lines import Line2D

work=Path(os.environ['AGENT_WORKSPACE']); data=Path(os.environ['AGENT_DATA_DIR'])
work.mkdir(parents=True,exist_ok=True)
raw=pd.read_csv(data/'pm25_daily.csv')
raw['date_parsed']=pd.to_datetime(raw['date_local'],errors='coerce')
# Keep Washington FIPS 53 and calendar 2024; use only the consistently prevalent 24-HR BLK AVG duration.
wa=raw[(raw['state_fips']==53)&(raw['date_parsed'].dt.year==2024)].copy()
analysis=wa[wa['sample_duration'].eq('24-HR BLK AVG')].copy()
# Remove no values automatically: explicitly validate all key fields and preserve negative observations.
required=['county_fips','site_num','poc','latitude','longitude','date_parsed','pm25_daily_mean','units','sample_duration']
assert not analysis[required].isna().any().any()
assert analysis['units'].eq('Micrograms/cubic meter (LC)').all()
assert analysis['sample_duration'].eq('24-HR BLK AVG').all()
assert analysis['date_parsed'].between('2024-01-01','2024-12-31').all()
assert analysis['latitude'].between(-90,90).all() and analysis['longitude'].between(-180,180).all()
obskey=['state_fips','county_fips','site_num','poc','date_local','sample_duration']
dups=int(analysis.duplicated(obskey).sum()); assert dups==0
analysis['site_key']=analysis['state_fips'].astype(str).str.zfill(2)+'-'+analysis['county_fips'].astype(str).str.zfill(3)+'-'+analysis['site_num'].astype(str).str.zfill(4)
# Calculate a mean for each sampling channel (POC), then weight channels equally at the physical site.
channel=(analysis.groupby(['site_key','county_fips','site_num','poc'],as_index=False)
         .agg(channel_mean=('pm25_daily_mean','mean'), n_records=('pm25_daily_mean','size'),
              n_dates=('date_parsed','nunique'), first_date=('date_parsed','min'), last_date=('date_parsed','max'),
              latitude=('latitude','first'), longitude=('longitude','first')))
# Verify coordinates stable within each physical station/channel.
coord_check=analysis.groupby(['site_key','poc']).agg(lat_n=('latitude','nunique'),lon_n=('longitude','nunique'))
assert coord_check[['lat_n','lon_n']].max().max()==1
# Check station location stable across POCs at each physical site.
site_coord=analysis.groupby('site_key').agg(lat_n=('latitude','nunique'),lon_n=('longitude','nunique'))
assert site_coord[['lat_n','lon_n']].max().max()==1
site=(channel.groupby('site_key',as_index=False)
      .agg(county_fips=('county_fips','first'),site_num=('site_num','first'),
           pm25_annual_mean=('channel_mean','mean'), n_pocs=('poc','nunique'),
           poc_ids=('poc',lambda x:';'.join(map(str,sorted(set(x))))),
           n_24h_daily_records=('n_records','sum'), n_unique_dates=('first_date','size'),
           min_channel_days=('n_dates','min'), max_channel_days=('n_dates','max'),
           latitude=('latitude','first'),longitude=('longitude','first'),
           first_date=('first_date','min'),last_date=('last_date','max')))
# dates span, note unique day count across channels calculated independently at site for completeness reporting
site_days=analysis.groupby('site_key')['date_local'].nunique().rename('n_unique_calendar_dates')
site=site.merge(site_days,on='site_key',how='left')
site['calendar_coverage_pct']=100*site['n_unique_calendar_dates']/366
site['coverage_flag'] = np.where(site['n_unique_calendar_dates'] < 0.75*366, 'Below 75% of 2024 days', 'At least 75% of 2024 days')
counties=gpd.read_file(data/'counties.geojson')
assert counties.crs is not None
counties['STATEFP']=counties['STATEFP'].astype(str).str.zfill(2)
counties['COUNTYFP']=counties['COUNTYFP'].astype(str).str.zfill(3)
wa_counties=counties[counties['STATEFP']=='53'].copy()
assert len(wa_counties)==39
name_lookup=dict(zip(wa_counties['COUNTYFP'].astype(int),wa_counties['NAME']))
site['county_name']=site['county_fips'].astype(int).map(name_lookup)
assert site['county_name'].notna().all()
# Construct/reproject to suitable regional display CRS (USA contiguous Albers equal-area).
site_gdf=gpd.GeoDataFrame(site,geometry=gpd.points_from_xy(site.longitude,site.latitude),crs='EPSG:4326')
wa_plot=wa_counties.to_crs('EPSG:5070'); sites_plot=site_gdf.to_crs('EPSG:5070')
# Confirm each station intersects a Washington county geometry, allowing boundary point precision.
within=gpd.sjoin(sites_plot,wa_plot[['geometry']],how='left',predicate='within')
assert within['index_right'].notna().all(), f"points outside WA boundary: {within[within.index_right.isna()].site_key.tolist()}"
# output CSV with explicit field names and no geometry
outcols=['site_key','county_fips','county_name','site_num','latitude','longitude','pm25_annual_mean','n_pocs','poc_ids','n_24h_daily_records','n_unique_calendar_dates','min_channel_days','max_channel_days','calendar_coverage_pct','coverage_flag','first_date','last_date']
site[outcols].rename(columns={'pm25_annual_mean':'mean_of_poc_means_ug_m3','n_24h_daily_records':'n_retained_daily_records','n_unique_calendar_dates':'n_unique_dates'}).to_csv(work/'mapped_site_values.csv',index=False,float_format='%.4f',date_format='%Y-%m-%d')
# Render point map, not a continuous field.
fig,ax=plt.subplots(figsize=(10,9), constrained_layout=True)
fig.patch.set_facecolor('#f7f8fa'); ax.set_facecolor('#f7f8fa')
wa_plot.plot(ax=ax,facecolor='#ffffff',edgecolor='#c4cbd3',linewidth=0.65,zorder=1)
# Explicit common normalization, not threshold classes.
norm=plt.Normalize(vmin=3.5,vmax=8.5,clip=True); cmap=plt.get_cmap('cividis')
for threshold,marker,label in [(True,'o','≥75% of days'),(False,'^','<75% of days')]:
    g=sites_plot[(sites_plot['n_unique_calendar_dates']>=0.75*366)==threshold]
    ax.scatter(g.geometry.x,g.geometry.y,c=g['pm25_annual_mean'],cmap=cmap,norm=norm,
               s=100,marker=marker,edgecolors='#202a34',linewidths=0.85,zorder=4)
# Add subtly different state outline on top.
wa_plot.dissolve().boundary.plot(ax=ax,color='#66717c',linewidth=1.1,zorder=2)
# Extent from state geometry, padded.
xmin,ymin,xmax,ymax=wa_plot.total_bounds
ax.set_xlim(xmin-18000,xmax+18000); ax.set_ylim(ymin-14000,ymax+14000)
ax.set_aspect('equal'); ax.axis('off')
ax.set_title('Washington · recorded PM₂.₅ monitoring values, 2024',loc='left',fontsize=17,fontweight='bold',pad=15,color='#1e2a36')
ax.text(0.01,0.985,'Site mean of 24-hour block-average records · discrete monitor locations',transform=ax.transAxes,
        va='top',ha='left',fontsize=10.5,color='#46515c')
sm=plt.cm.ScalarMappable(norm=norm,cmap=cmap); sm.set_array([])
cbar=fig.colorbar(sm,ax=ax,orientation='vertical',fraction=0.035,pad=0.015,shrink=0.72)
cbar.set_label('Mean of site POC means (µg/m³)',fontsize=10,labelpad=10)
cbar.ax.tick_params(labelsize=9)
handles=[Line2D([0],[0],marker='o',color='none',markerfacecolor='#8b98a5',markeredgecolor='#202a34',markersize=8,label='≥75% of 2024 dates'),
         Line2D([0],[0],marker='^',color='none',markerfacecolor='#8b98a5',markeredgecolor='#202a34',markersize=8,label='<75% of 2024 dates')]
leg=ax.legend(handles=handles,loc='lower left',frameon=True,framealpha=.95,facecolor='white',edgecolor='#d3d9df',fontsize=9,title='Recorded-date coverage',title_fontsize=9)
ax.text(0.01,0.015,'22 mapped sites · county lines for geographic context. No interpolation; gaps are unsampled, not clean air.',
        transform=ax.transAxes,ha='left',va='bottom',fontsize=9,color='#46515c')
fig.savefig(work/'wa_monitor_map.png',dpi=240,bbox_inches='tight',facecolor=fig.get_facecolor())
plt.close(fig)
# Methods, provenance, decisions, and limits.
site_min=float(site.pm25_annual_mean.min()); site_max=float(site.pm25_annual_mean.max())
low_sites=site.loc[site.n_unique_calendar_dates<0.75*366,['site_key','county_name','n_unique_calendar_dates']].to_dict('records')
methods=f'''# Washington 2024 PM2.5 monitor map — methods

## Deliverables and interpretation
- `wa_monitor_map.png`: point map of Washington monitoring sites; color is the station-level mean described below.
- `mapped_site_values.csv`: one row per physical monitoring site, with coordinates, site value, POC counts, retained record counts and date coverage.
- This is a descriptive map of recorded outdoor monitoring observations at discrete locations. It is **not** an interpolated concentration surface, personal exposure map, AQI, regulatory comparison, or health-risk assessment.

## Inputs and provenance
- Read-only input: `pm25_daily.csv` (278,056 rows; source provider/version not supplied) and `counties.geojson` (442 features; CRS recorded as {counties.crs}; Washington subset has 39 counties).
- The data table spans 2023-01-01 through 2024-12-31. Selected `state_fips = 53` (Washington) and date-local calendar year 2024.
- Fields used: `county_fips`, `site_num`, `poc`, `latitude`, `longitude`, `date_local`, `pm25_daily_mean`, `units`, `sample_duration`. Units were consistently `Micrograms/cubic meter (LC)` for the retained records. Values are reported here as µg/m³ (LC); no unit conversion was performed.
- Source date/time semantics, timezone, method, QA/qualifier flags and source version are not provided in the input. `date_local` was filtered as its literal calendar date; no timezone conversion was attempted.

## Selection and calculation
- Selected records with `sample_duration = 24-HR BLK AVG` only: {len(analysis):,} observations, {analysis[['county_fips','site_num','poc']].drop_duplicates().shape[0]} site-POC channels, at {site.site_key.nunique()} physical sites, in {analysis.date_local.nunique()} unique dates statewide.
- The file contains other durations for Washington in 2024: 7,831 `1 HOUR` records and 228 `24 HOUR` records. They were excluded, not silently combined: their duration labels differ from the selected, dominant `24-HR BLK AVG` product and no source code dictionary was supplied to establish equivalence. In particular, 1-hour records are not substituted for 24-hour records.
- Observation key checked for duplicates after selection: state + county + site + POC + date + duration; retained duplicate count = {dups}. Missing values among retained required fields = 0. No rows were removed for value magnitude; negative values, if present, were retained as recorded.
- For each POC at a physical location, calculated the arithmetic mean of its recorded 2024 `pm25_daily_mean` values. Where multiple POCs exist at one site, the mapped site value is the **unweighted mean of those POC-specific means**. This gives each channel equal weight rather than letting a channel with more records dominate. The 22 physical sites summarize {channel.shape[0]} site-POC channels and {len(analysis):,} records.
- No minimum completeness threshold was used to discard a site. The CSV reports unique recorded dates and coverage relative to 366 calendar days. Marker shape distinguishes sites with <75% of dates from the rest; this is a descriptive flag, not a regulatory completeness test.

## Spatial representation and styling
- Input county polygons are in {counties.crs}; point coordinates were treated as longitude/latitude degrees as indicated by their fields and plausible Washington bounds, assigned EPSG:4326 for point construction, then transformed to EPSG:5070 (USA Contiguous Albers Equal Area) for display. County polygons were reprojected from their recorded CRS to EPSG:5070.
- Counties are shown only as geographic context. Points remain discrete; no interpolation, buffers or areal aggregation was performed. Unsampled areas are unknown from this map.
- Continuous sequential cividis encoding with a fixed displayed range of 3.5–8.5 µg/m³; site values are not classified as health or regulatory categories. The observed station-summary range is {site_min:.2f}–{site_max:.2f} µg/m³. No AQI conversion or threshold interpretation was applied.

## Limitations and validation
- The selected value is a simple average of available daily means within POC, then an equal-channel site mean; it is not asserted to be an official annual design value. Record coverage varies. Lowest site date coverage is {site.n_unique_calendar_dates.min()} of 366 days; sites below 75% are {', '.join(f"{x['county_name']} ({x['n_unique_calendar_dates']} days)" for x in low_sites) if low_sites else 'none'}.
- No quality flags, completeness/exceptional-event criteria, method metadata, monitor siting class, meteorology, or source documentation were supplied. Thus no regulatory validity, causal mechanism, population exposure or health conclusion is supported.
- Geospatial checks: retained coordinates are valid degree ranges; coordinates are stable within channels and sites; all {site.site_key.nunique()} mapped points fall within the supplied Washington county geometries after reprojection. Counties were verified as 39 WA features; map uses their boundary context.
- Interpretation: colors describe averages at monitor locations only. Differences may reflect local siting, sampling/coverage, and atmospheric variability; this map alone cannot distinguish those causes.
'''
(work/'map_methods.md').write_text(methods)
# Task state record
state={
 'objective':'Map geographic differences among recorded 2024 PM2.5 monitoring values in Washington; deliver PNG, CSV, methods note.',
 'definitions':{'geography':'Washington state, state_fips 53; point monitoring locations','period':'literal date_local year 2024 (366 days)','pollutant':'PM2.5 as represented by pm25_daily_mean field','mapped_statistic':'mean per POC of selected 24-HR BLK AVG records, then unweighted mean of POC means per physical site','units':'Micrograms/cubic meter (LC), reported as µg/m³ (LC)','spatial_support':'discrete stations; no spatial interpolation'},
 'selected_method':'Filter to 2024 Washington and exact sample_duration 24-HR BLK AVG; summarize by POC, then equal-weight POC means within physical site; color points with continuous cividis scale, county outlines as context.',
 'inputs':[{'path':str(data/'pm25_daily.csv'),'rows':278056,'fields':'state_fips county_fips site_num poc latitude longitude date_local pm25_daily_mean units observation_count sample_duration','provenance':'provider/version and QA metadata absent'}, {'path':str(data/'counties.geojson'),'features':442,'crs':str(counties.crs),'WA_counties':39}],
 'verified_evidence':{'filtered_rows':len(analysis),'retained_site_poc_channels':int(channel.shape[0]),'physical_sites':int(site.site_key.nunique()),'retained_duplicate_key_count':dups,'missing_required_retained':0,'mapped_site_value_range_ug_m3':[site_min,site_max],'points_within_WA_counties':int(within.index_right.notna().sum())},
 'completed_operations':['Inspected input schema/distributions and sample-duration mix','Filtered Washington/date/product; checked missingness, key uniqueness, units and coordinates','Aggregated site-POC annual means and equal-weighted POC means by physical site','Reprojected county boundaries and station coordinates to EPSG:5070','Rendered map and exported CSV and methods note'],
 'artifacts':['wa_monitor_map.png','mapped_site_values.csv','map_methods.md'],
 'unresolved_assumptions':['Source provider/version and code dictionary unavailable; durations other than exact 24-HR BLK AVG excluded because equivalence cannot be established','QA qualifiers and timestamp timezone semantics unavailable','Simple recorded-data mean is descriptive and not an official annual statistic'],
 'validation_gates':{'semantic_filters_checked':True,'duplicate_and_null_checks':True,'coordinates_and_county_overlay_checked':True,'output_reopen_visual_inspection_pending':True},
 'next_action':'Inspect the saved PNG visually and reopen outputs to verify consistency.'}
(work/'skill_task_state.json').write_text(json.dumps(state,indent=2))
print('outputs',[(p.name,p.stat().st_size) for p in [work/'wa_monitor_map.png',work/'mapped_site_values.csv',work/'map_methods.md',work/'skill_task_state.json']])
print('summary',len(analysis),channel.shape[0],site.site_key.nunique(),site_min,site_max,'low',low_sites)
