import os
ws=os.environ['AGENT_WORKSPACE']
note='''# Decision note: King County PM2.5 and land-cover maps

## What is mapped
`monitor_map.png` shows the four unique King County (WA FIPS 53033) monitoring sites with 2024 site-year averages and a Seattle-area inset. The average is the equal-weight mean of site-day values from records labeled `24 HOUR` or `24-HR BLK AVG`; where both qualifying records occur on one site/date, they are averaged first. Hourly records are excluded to avoid mixing hourly and daily supports. Values are in µg/m³ (LC), from the supplied `pm25_daily_mean` field. Site means and support are: site 30, 6.53 (353 days); 57, 6.47 (358); 69, 6.88 (348); and 80, 4.28 (346). `mapped_values.csv` provides coordinates, dates, counts, method, and additional daily-value ranges.

`landcover_context_map.png` uses the supplied 30 m categorical raster over King County and a 25 km county-context extent. Codes 21–24 highlight developed classes; other mapped classes are differentiated in the legend. Class labels are standard NLCD-style interpretations, not verified product metadata.

## Interpretation and limits
The PM2.5 map plots observed site summaries only. Blank geography means no displayed monitor value, not clean air or a low concentration; no interpolation, exposure surface, or pollution inference from land cover is made. Four sites are concentrated around Seattle, leaving most of King County without direct mapped site support. The inset separates nearby locations. Site-year means conceal day-to-day and within-site variation; counts are observed site-days, not a claim of complete instrument uptime or regulatory completeness.

The land-cover raster has EPSG:5070, a 30 m grid, and NoData code 0; its product/source and observation year are absent from supplied metadata, so it cannot be confirmed as 2024 cover. It is context only, not an exposure buffer or dispersion model. No monitor QA, calibration, or instrument metadata were supplied; results inherit the source data's uncertainties.
'''
open(os.path.join(ws,'decision_note.md'),'w').write(note)
print('word count',len(note.split()))