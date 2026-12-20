import pandas as pd,os
p=os.path.join(os.environ['AGENT_WORKSPACE'],'comparison_support.csv')
s=pd.read_csv(p)
ix=s.analysis=='County-resampling uncertainty (primary)'
s.loc[ix,'diagnostic']=("50,000 independent within-state resamples of matched county changes. PA mean-change 95% interval [-2.708, -2.074] µg/m³; WA [-2.729, -0.997]. PA-minus-WA signed-change contrast 95% interval [-1.484, 0.375] µg/m³, including zero; bootstrap P(PA larger decline)=0.901. Descriptive, not a statewide design-based CI.")
s.to_csv(p,index=False,float_format='%.6f')
workflow='''# PM2.5 regional change workflow (2023–2024)

## Finding

The recorded annual mean PM2.5 concentration declined in both states. Under the primary, equal-monitored-county comparison, Pennsylvania (PA) fell from **9.128 to 6.726 µg/m³** (change **−2.402 µg/m³**, −26.3%), while Washington (WA) fell from **7.343 to 5.559 µg/m³** (change **−1.784 µg/m³**, −24.3%). Thus the observed absolute decline was about **0.619 µg/m³ larger in PA**. On point estimates, PA changed more.

This ranking is robust to the alternative aggregations and coverage checks in `comparison_support.csv`: every listed point-estimate comparison gives a larger absolute decline in PA. However, the primary county-resampling 95% interval for the PA-minus-WA *signed* change is **[−1.484, +0.375] µg/m³**, which includes zero; the resampling probability that PA’s decline is larger is about 0.90. The ranking is therefore suggestive and consistent across methods, but not decisive under county-to-county variability. The monitoring design is not a probability sample, so these resampling figures are descriptive diagnostics, not formal inference for all counties in either state.

## Inputs and preparation

- Read-only inputs: `pm25_daily.csv`, `county_population.csv`, and `counties.geojson` in `AGENT_DATA_DIR`. Population data are used only for a sensitivity analysis; county geometry is not needed for this comparison.
- Selected records for state FIPS 42 (Pennsylvania) and 53 (Washington), years 2023–2024, with `sample_duration` equal to `24 HOUR` or `24-HR BLK AVG`. The file has 278,056 records overall, including 135,411 `1 HOUR` records; those hourly records were excluded because the target is annual mean of daily PM2.5 readings, not hourly concentrations.
- All records have units `Micrograms/cubic meter (LC)`. No further unit conversion or concentration-value trimming was done.
- To prevent multiple POCs or duration records at a monitor on the same date from counting as multiple days, averaged those readings to one station-day using the key state/county/site/date. This retains the daily mean as the unit of observation; `observation_count` was not used as a weight.
- The resulting site-day data include 15,173 / 16,983 station-days for PA and 7,125 / 7,383 for WA in 2023 / 2024, respectively.

## Primary estimator

1. For each site and calendar year, take the arithmetic mean of its available collapsed daily readings.
2. Within each county and year, take the equal-weight mean of site annual means. This prevents sites with more reported days from dominating a county.
3. Restrict each state’s comparison to counties with site data in **both** years (32 PA counties; 12 WA counties), then take the equal-weight mean across those counties separately in each year.
4. Report 2024 minus 2023; “changed more” means larger **absolute** annual-mean change. Here both signed changes are negative, so the more negative estimate is also the larger decline.

## Robustness checks in the CSVs

`regional_change.csv` reports the 2023 and 2024 annual means and signed/absolute/percentage changes for each state and estimator. `comparison_support.csv` gives the PA-vs-WA contrasts and support counts.

- **Geographic weighting:** matched-site means, pooled station-day means, and equal-weight monitored-county means all retain the PA-larger-decline result. The 2024-population-weighted monitored-county sensitivity gives declines of −2.833 µg/m³ (PA) and −1.287 µg/m³ (WA). This changes magnitudes, not ranking.
- **Monitor/site coverage:** paired-site estimates use the same site set in both years (50 PA sites; 20 WA sites). The main county estimate instead matches county footprints; WA has 21 sites in 2023 and 22 in 2024. Restricting to sites with at least 180 daily records in each year, or at least 9 observed months in each year, also leaves PA with the larger decline.
- **Sampling-duration sensitivity:** analyzing `24-HR BLK AVG` alone retains the ranking. `24 HOUR` alone also gives a larger PA drop, but has only 3 matched WA sites across 2 counties, so this is weak support on its own.
- **County-level variability:** 31/32 monitored PA counties and 11/12 monitored WA counties have negative county changes. Resampling paired county changes within each state 50,000 times gives the contrast interval cited above. The site-bootstrap diagnostic is also in `comparison_support.csv`, but does not account for within-county site dependence and should not be treated as stronger evidence.

## Meaning and limitations

These are changes in arithmetic means of **recorded monitor-level 24-hour PM2.5 concentrations** in the monitored places, not changes in every resident’s exposure, a complete statewide spatial average, the number of high-pollution days, or regulatory attainment. Monitored counties are 32/67 in PA and 12/39 in WA; they contain about 77.6% and 78.9% of 2024 state population, respectively, but that coverage does not guarantee geographic or population representativeness. Population-weighting county monitor means is not equivalent to population-weighted exposure.

The comparison is descriptive, with no adjustment for weather, wildfire/smoke events, exceptional events, changes in siting/network, seasonal completeness, or other causes. Uneven daily coverage and spatially clustered monitors remain limitations. The supplied data support “PA had the larger observed decrease” as a robust point-estimate comparison, but not a causal claim or a high-certainty claim about every part of either state.
'''
open(os.path.join(os.environ['AGENT_WORKSPACE'],'workflow.md'),'w').write(workflow)
print('written',os.listdir(os.environ['AGENT_WORKSPACE']))