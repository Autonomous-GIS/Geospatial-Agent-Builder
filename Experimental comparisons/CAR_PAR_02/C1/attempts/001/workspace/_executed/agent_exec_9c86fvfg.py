from pathlib import Path
import os, json
import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt
from matplotlib.colors import Normalize
from matplotlib.cm import ScalarMappable

root=Path(os.environ['AGENT_DATA_DIR']); out=Path(os.environ['AGENT_WORKSPACE']); out.mkdir(parents=True,exist_ok=True)
# Read source and select Washington (state FIPS 53), calendar year 2024 by local date.
df=pd.read_csv(root/'pm25_daily.csv')
df['date_local']=pd.to_datetime(df['date_local'],errors='coerce')
df=df[(df['state_fips']==53)&(df['date_local'].dt.year==2024)].copy()
# One location = state/county/site number. Average duplicate POC/duration records
# within each location-day, then average site-days equally across the year.
sitekeys=['state_fips','county_fips','site_num']
daily=(df.groupby(sitekeys+['date_local'],as_index=False)
       .agg(site_day_pm25=('pm25_daily_mean','mean'),
            daily_record_count=('pm25_daily_mean','size')))
vals=(daily.groupby(sitekeys,as_index=False)
      .agg(mean_pm25_2024=('site_day_pm25','mean'),
           median_site_day_pm25=('site_day_pm25','median'),
           min_site_day_pm25=('site_day_pm25','min'),
           max_site_day_pm25=('site_day_pm25','max'),
           site_days=('site_day_pm25','size'),
           first_record_date=('date_local','min'),last_record_date=('date_local','max'),
           source_records=('daily_record_count','sum')))
coords=(df.groupby(sitekeys,as_index=False)
        .agg(latitude=('latitude','first'),longitude=('longitude','first'),
             distinct_poc=('poc','nunique'),
             sample_durations=('sample_duration',lambda s:'; '.join(sorted(s.dropna().unique()))),
             units=('units',lambda s:'; '.join(sorted(s.dropna().unique())))))
vals=vals.merge(coords,on=sitekeys,validate='one_to_one')
# Washington county names from provided county GeoJSON.
with open(root/'counties.geojson') as f: gj=json.load(f)
county_names={int(feat['properties']['COUNTYFP']):feat['properties']['NAME']
              for feat in gj['features'] if feat['properties']['STATEFP']=='53'}
vals['county_name']=vals['county_fips'].map(county_names)
vals['site_id']=vals.apply(lambda r:f"53-{int(r.county_fips):03d}-{int(r.site_num):04d}",axis=1)
# Add interpretable coverage proportion against days in 2024.
vals['site_days_pct_of_year']=100*vals['site_days']/366
cols=['site_id','state_fips','county_fips','county_name','site_num','latitude','longitude',
      'mean_pm25_2024','median_site_day_pm25','min_site_day_pm25','max_site_day_pm25',
      'site_days','site_days_pct_of_year','source_records','distinct_poc','sample_durations',
      'units','first_record_date','last_record_date']
vals=vals[cols].sort_values('mean_pm25_2024').reset_index(drop=True)
vals.to_csv(out/'mapped_site_values.csv',index=False,float_format='%.6f')

# Read county polygons (source CRS declared CRS84); reproject for clear regional display.
gdf=gpd.GeoDataFrame.from_features(gj['features'],crs='OGC:CRS84')
wa=gdf[gdf['STATEFP']=='53'].to_crs('EPSG:5070')
points=gpd.GeoDataFrame(vals.copy(),geometry=gpd.points_from_xy(vals.longitude,vals.latitude),crs='EPSG:4326').to_crs('EPSG:5070')
fig=plt.figure(figsize=(10.3,8.2),facecolor='#fbfcfe')
ax=fig.add_axes([.055,.15,.88,.75])
wa.plot(ax=ax,color='#f2f5f7',edgecolor='#aab6c1',linewidth=.55,zorder=1)
# Crisp external boundary emphasized using county union.
wa.dissolve().boundary.plot(ax=ax,color='#536574',linewidth=1.25,zorder=2)
# Constant marker area preserves the reading as a station map; values are color encoded.
sc=ax.scatter(points.geometry.x,points.geometry.y,c=points['mean_pm25_2024'],
              cmap='viridis',norm=Normalize(vmin=vals.mean_pm25_2024.min(),vmax=vals.mean_pm25_2024.max()),
              s=76,edgecolors='white',linewidths=1.15,zorder=4)
ax.set_aspect('equal'); ax.set_axis_off()
# Extent with modest padding.
minx,miny,maxx,maxy=wa.total_bounds
ax.set_xlim(minx-(maxx-minx)*.055,maxx+(maxx-minx)*.055)
ax.set_ylim(miny-(maxy-miny)*.035,maxy+(maxy-miny)*.04)
fig.text(.06,.955,'WASHINGTON  |  PM₂.₅ MONITORING',fontsize=17,fontweight='bold',color='#152b3c',ha='left')
fig.text(.06,.918,'2024 mean of recorded site-day values  ·  µg/m³',fontsize=11.5,color='#405768',ha='left')
# Colorbar positioned outside plot.
cax=fig.add_axes([.88,.31,.025,.40])
cb=fig.colorbar(ScalarMappable(norm=sc.norm,cmap=sc.cmap),cax=cax)
cb.set_label('Site mean PM₂.₅ (µg/m³)',fontsize=10,labelpad=10)
cb.ax.tick_params(labelsize=9,length=3)
fig.text(.06,.095,f"{len(vals)} monitoring locations shown  |  Site means: {vals.mean_pm25_2024.min():.1f}–{vals.mean_pm25_2024.max():.1f} µg/m³",
         fontsize=10,color='#263d4b',ha='left')
fig.text(.06,.061,'Markers show observed sites only; county boundaries provide geographic context. No surface is interpolated.',
         fontsize=9,color='#536574',ha='left')
fig.text(.06,.029,'Coverage varies by site; see mapped_site_values.csv. Site-day values average co-located records before annual averaging.',
         fontsize=8.5,color='#536574',ha='left')
fig.savefig(out/'wa_monitor_map.png',dpi=220,bbox_inches='tight',facecolor=fig.get_facecolor())
plt.close(fig)

methods=f'''# Washington 2024 PM₂.₅ monitor map — methods

## Deliverables and interpretation
- `wa_monitor_map.png`: point map of recorded 2024 PM₂.₅ values at Washington monitoring locations.
- `mapped_site_values.csv`: one row per mapped monitoring location, with the plotted annual value and coverage/provenance fields.
- The map displays **measurements summarized at monitor locations**, not a continuous concentration surface. County boundaries are geographic context only.

## Inputs and filtering
- `pm25_daily.csv` was filtered to `state_fips = 53` (Washington) and `date_local` within calendar year 2024.
- The selected rows have units `Micrograms/cubic meter (LC)`. The displayed unit is µg/m³. The source includes `sample_duration` values of 1 HOUR, 24 HOUR, and 24-HR BLK AVG; all matching source rows were retained.
- Geographic context comes from `counties.geojson`, filtered to Washington counties. County polygons were reprojected from the file's declared CRS84 to EPSG:5070 for plotting.
- Location key: state FIPS + county FIPS + site number. POC records at the same location are combined, yielding {len(vals)} mapped locations.

## Summary calculation
1. For each location and local calendar date, take the arithmetic mean of all available `pm25_daily_mean` records for that location-date. This avoids counting dates multiple times simply because multiple POC/sample-duration rows are present.
2. For each location, take the unweighted arithmetic mean of those available site-day means. This is `mean_pm25_2024` and controls marker color.
3. CSV also reports the median/minimum/maximum of site-day means, source record count, distinct POCs, sample-duration types, first/last observed dates, and number of site-days. There is no completeness threshold; sites with short records remain shown and are explicitly characterized by their coverage.

The result is a mean of available recorded site-day values, **not** a completeness-adjusted annual mean or a population-weighted exposure estimate. Records may have differing temporal support/sample durations, and quality flags or provider-specific completeness metadata are not included in these inputs. Thus differences should be read as differences among the recorded summaries, with coverage and measurement comparability in mind. No negative input values were discarded or silently altered; annual site means shown are positive.

## Map design and limitations
- Sequential viridis color ramp encodes the site mean; marker size is constant, and markers are outlined for visibility. The map includes all {len(vals)} location summaries.
- County fills/boundaries are not values and should not be interpreted as county-level summaries.
- The map does not interpolate between monitors, imply spatial coverage away from sites, or apply a health-standard/AQI classification.
- Inputs do not provide monitor names, quality-control flags, a jurisdictional standard/version, or a validation reference. Those were not inferred.

## Reproduction
Inputs: `pm25_daily.csv`, `counties.geojson`. Select Washington state FIPS 53 and local dates in 2024; group to location-date mean, then location mean as described above. Point coordinates are taken from the records (longitude/latitude, represented as EPSG:4326 for points). Counties are displayed in EPSG:5070. Outputs use UTF-8 CSV and a 220 dpi PNG.
'''
(out/'map_methods.md').write_text(methods,encoding='utf-8')
print('outputs')
for name in ['wa_monitor_map.png','mapped_site_values.csv','map_methods.md']:
 p=out/name; print(name,p.stat().st_size)
print('sites',len(vals),'site days range',vals.site_days.min(),vals.site_days.max(),'means',vals.mean_pm25_2024.min(),vals.mean_pm25_2024.max())
print('csv head\n',vals[['site_id','county_name','mean_pm25_2024','site_days']].head().to_string(index=False))