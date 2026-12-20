from pathlib import Path
import os
p=Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'
s=p.read_text()
s=s.replace("len(sd)/(len(sites)*366),'fraction')", "len(sd)/(primary.site_num.nunique()*366),'fraction')")
# Insert all-location spatial check following primary-site loop before extent
needle="    put('coverage','site latitude span',c,sites.latitude.max()-sites.latitude.min(),'degrees')"
insert="""    # Check every location represented by any duration, including sparse-only sites.
    for site, loc in sites.iterrows():
        inside=polygons[c].covers(Point(float(loc.longitude),float(loc.latitude)))
        put('location','all-series site coordinates',c,np.nan,'lat/lon',
            f'site_num={site}; lat={loc.latitude:.6f}; lon={loc.longitude:.6f}; inside_county_polygon={inside}')
    put('coverage','all-series locations inside assigned polygon',c,
        sum(polygons[c].covers(Point(float(r.longitude),float(r.latitude))) for r in sites.itertuples()),
        'sites',f'total={len(sites)}')
    put('coverage','site latitude span',c,sites.latitude.max()-sites.latitude.min(),'degrees')"""
s=s.replace(needle,insert)
# Replace note from note=f''' through ''' marker as entirety
start=s.index("note=f'''# Decision note")
end=s.index("'''\nif len(note.split())",start)+3
note="""note=f'''# Decision note: 2024 PM2.5 in Miami-Dade and Broward

## Decision
The supplied monitors show **somewhat higher 2024 PM2.5 at sampled Miami-Dade locations than at sampled Broward locations**, but do **not** establish a countywide or population-wide contrast. On the consistent 24-HR BLK AVG series, the equal-site mean was {site_equal.loc[11]:.2f} µg/m³ at Broward's {coverage[11]} sites and {site_equal.loc[86]:.2f} µg/m³ at Miami-Dade's {coverage[86]} sites (Broward minus Miami-Dade = {mean_gap:.2f} µg/m³). Equal-site medians were {med_equal.loc[11]:.2f} and {med_equal.loc[86]:.2f} (difference {median_gap:.2f}). The direction persists under equal-site and robust summaries, but applies only to the monitored locations.

## Coverage and stability
All-series coverage includes 5 distinct sites in Broward and 3 in Miami-Dade; the primary consistent series has 5 and 2 sites, respectively. It spans all 366 days in both counties, but site coverage is sparse and unequal. Primary site means (µg/m³): {'; '.join(site_list)}. POC and sample-duration records are channels/alternate series, not additional places. Means exceed medians in both counties, and isolated high readings affect averages; excluding the largest site-day in each county does not reverse the mean contrast (see results.csv). The alternate 1 HOUR summaries are close to the primary summaries; 24 HOUR data are sparse. The raw all-duration row mean difference is {raw_gap:.2f} µg/m³ (Broward minus Miami-Dade), but is not preferred because row counts mix and duplicate duration series.

The matched-date daily comparison covers {len(paired)} dates; its average difference is {diff.mean():.2f} µg/m³ (Broward minus Miami-Dade). Matching dates helps separate temporal alignment from site composition, but does not correct the latter. Monthly differences range from {monthly_diffs.min():.2f} to {monthly_diffs.max():.2f} µg/m³ (Broward minus Miami-Dade; monthly detail in results.csv).

## Supported interpretation and limits
The strongest conclusion is that **supplied monitoring locations in Miami-Dade averaged modestly higher PM2.5 than the sampled Broward locations in 2024**. A handful of monitors are not an area-probability sample, especially the two primary Miami-Dade sites; they cannot represent all neighborhoods. This is not a countywide exposure census, does not mean every area in Miami-Dade was worse, and is not causal. Site coordinates were checked against the supplied county polygons. Values are µg/m³; results.csv and analysis.py retain coverage, site, date and duration diagnostics.
'''"""
s=s[:start]+note+s[end:]
p.write_text(s)
print('patched')