import os, textwrap, pandas as pd
w=os.environ['AGENT_WORKSPACE']
text='''# Florida PM₂.₅ monitoring maps: methods

## Deliverables
- `fl_pm25_2023.png` and `fl_pm25_2024.png`: annual monitoring-site means, with identical map extent, projection, marker styling, and color normalization.
- `mapped_sites.csv`: one row per Florida county/site/year shown on either map.

## Data and filtering
The maps use the supplied `pm25_daily.csv` and `counties.geojson` (read-only inputs). Records were selected for state FIPS 12 and calendar years 2023 and 2024. Only rows whose `sample_duration` is `24-HR BLK AVG` or `24 HOUR` were used. The `1 HOUR` rows were excluded so the mapped comparison consistently represents 24-hour duration observations and does not mix hourly-duration summaries with 24-hour measurements. The input reports concentrations in micrograms per cubic meter (LC).

## Site-year statistic
A monitoring site is identified by state FIPS, county FIPS, and site number. For each site and date, the arithmetic mean of the eligible reported PM₂.₅ daily-mean values across available POCs (and eligible durations) was calculated. The annual site value is the arithmetic mean of those site-day means. This gives each observed calendar day equal weight, rather than weighting days more heavily when more POCs/reports are present. No minimum number or percentage of valid days was imposed; `n_site_days` in the CSV reports the number of distinct contributing site-days. Thus, annual values may have differing temporal coverage and are not necessarily complete-year averages.

The site coordinates in the CSV are the median latitude and longitude of the available records for that site-year. County names are joined from the supplied county boundary file. CSV fields include year, site ID, county identifiers, site number, coordinates, annual mean, distinct site-days, distinct POCs, and eligible source-record count.

## Cartography and interpretation
County boundaries were projected from the supplied GeoJSON to Florida Albers (EPSG:3086). The same state extent and Viridis continuous color ramp are used in both maps; color is fixed to 4–10 µg/m³ with ticks at 4, 6, 8, and 10. Values outside that interval would be clipped to the end color. Each circle represents one site-year and its color represents the annual site mean. County outlines are for geographic context only; no county averaging, spatial interpolation, or population weighting was performed.

Site values describe the supplied monitoring observations, not population exposure, a continuous statewide concentration surface, or a regulatory design value. Site means are also not a statewide average: the simple site mean across mapped locations is about 7.58 µg/m³ for 2023 (30 sites) and 6.90 µg/m³ for 2024 (34 sites), with sites unequally distributed geographically.
'''
open(os.path.join(w,'map_methods.md'),'w').write(text)
# Validation
import pandas as pd
c=pd.read_csv(os.path.join(w,'mapped_sites.csv'))
print('files',[(f,os.path.getsize(os.path.join(w,f))) for f in ['fl_pm25_2023.png','fl_pm25_2024.png','mapped_sites.csv','map_methods.md']])
print('csv rows',len(c),'counts',c.groupby('year').size().to_dict(),'nulls',int(c.isna().sum().sum()),'years',sorted(c.year.unique()))
from PIL import Image
for y in [2023,2024]:
 im=Image.open(os.path.join(w,f'fl_pm25_{y}.png')); print(y,im.format,im.size,im.mode)
