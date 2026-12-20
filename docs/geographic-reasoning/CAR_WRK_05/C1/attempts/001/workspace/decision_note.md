# Decision note: 2024 PM₂.₅ sites and land-cover context

## What is mapped
The coordinated maps show four distinct King County site locations (site_num 30, 57, 69, 80) with recorded 2024 data. The monitor map colors and labels each point by the arithmetic mean of its selected 24-hour block-average (`24-HR BLK AVG`) PM₂.₅ records, in the input units, `Micrograms/cubic meter (LC)`. The CSV gives the selected POC, coordinates, record count, date span, mean, median, minimum and maximum. All selected streams span 2024-01-01–2024-12-31; counts are 353, 356, 348 and 335, respectively.

## Selection and spatial support
The input contains 2,991 King County 2024 records spanning hourly and 24-hour durations and multiple POCs. For comparability, the maps use one near-daily `24-HR BLK AVG` POC per site (30/5, 57/5, 69/5, 80/8; 1,392 records total), excluding 1-hour and sparse `24 HOUR` records. POCs are channels, not additional places. These means summarize available observations; they are not complete-day coverage guarantees, regulatory design values, or estimates for all of 2024. Map points are the only PM₂.₅ values shown. Blank locations indicate no mapped monitor, not clean air or zero pollution; no interpolation is performed.

Both maps use EPSG:5070 and the same regional extent. The land-cover raster is 30 m with NoData code 0. Its embedded metadata does not identify product/year or provide a legend. Codes are therefore interpreted as standard NLCD-style classes and grouped as shown: developed 21–24; forest 41–43; water/ice 11–12; barren/shrub/grass 31/52/71; pasture/crops 81–82; wetlands 90/95. This legend is an explicit coding assumption, not source-verified metadata. Land cover provides surface context only; it is not air-quality evidence.
