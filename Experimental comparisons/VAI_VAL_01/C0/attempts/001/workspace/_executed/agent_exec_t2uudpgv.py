import os
W=os.environ['AGENT_WORKSPACE']
text='''# Florida PM2.5 and poverty: evidence-coverage and inference assessment

## Bottom line

The files support a **limited, descriptive county-level comparison**, not a statewide or causal assessment. The socioeconomic file covers all 67 Florida counties (through tract-level estimates that can be aggregated), but eligible daily PM2.5 monitor records occur in only **18 of 67 counties (26.9%)**. A comparison among those 18 counties is possible and shows a modest positive association between county poverty rate and monitor-based PM2.5, but it is not strong or precise enough to support a firm conclusion that poorer Florida counties have worse air quality. It says nothing directly about the 49 counties with no eligible records, within-county exposure differences, or individual residents.

## Coverage and geographic compatibility

- `acs_fl.csv` contains **5,160 unique Florida census tracts** across all **67 counties**. I aggregated tract estimates to county sums for population, poverty-universe denominator, and people below poverty; the county poverty rate is `sum(below_poverty_est) / sum(poverty_universe_est)`. Summing numerator and denominator is preferable to averaging tract poverty rates. The file does not identify the estimate vintage, so its temporal alignment to the 2023–24 air records cannot be verified.
- `pm25_daily.csv` spans **2023-01-01 through 2024-12-31** overall. Florida contributes 55,220 rows, but the duration field shows that much of this is not independent daily evidence: 1-hour records commonly coexist with same-site/date 24-hour block averages. For the comparison I retained explicit `24-HR BLK AVG` and `24 HOUR` records, excluded `1 HOUR` records to avoid counting the hourly-derived daily values alongside their daily block average, and collapsed concurrent eligible records/POCs to one mean per site-date.
- The resulting data represent **35 monitor sites in 18 counties**. Sixteen counties have eligible observations in 2023 and 18 in 2024. Two monitored counties are especially thin: Lee has 20 distinct county-days and Osceola 38; the remaining 16 have at least 516 distinct county-days across the two-year period. Counts of monitor-days/dates describe data availability, not population representativeness.
- County aggregation is spatially joinable using Florida county FIPS, but monitor locations are point samples while poverty estimates describe county populations. This is a coarse ecological comparison, not a matched tract-level exposure analysis. No county-level estimate can be imputed responsibly for unmonitored counties from these inputs alone.

## Comparison where supported

For each monitor, I averaged available eligible daily values over the period; county PM2.5 is the **equal-weight mean of monitor-site means**. Equal weighting limits dominance by sites with more recorded days, but does not make monitor locations representative of each county. The reported two-year county monitor means range from **5.52 to 8.31 µg/m³** across observed counties. Aggregated county poverty rates range from **8.59% to 21.17%** in those same counties.

Across the 18 monitored counties, poverty rate and the 2023–24 monitor-based PM2.5 mean have:

- Pearson correlation **r = 0.32** (two-sided p = 0.20)
- Spearman rank correlation **ρ = 0.41** (p = 0.09)

This is a modest positive pattern, not a robust or decisive relationship. Annual checks are directionally similar but also weak: 2023 (16 counties) Pearson r = 0.29 (p = 0.27), and 2024 (18 counties) r = 0.30 (p = 0.23). Removing the two counties with fewer than 90 observed county-days leaves 16 counties and yields r = 0.36 (p = 0.17), ρ = 0.49 (p = 0.055); the direction persists, but the small, selected sample remains imprecise. These unadjusted correlation tests are descriptive and should not be read as causal or as proof of no association.

## Interpretation and limitations

1. **Coverage selection:** 73% of counties lack eligible monitor records. Monitored counties and monitor siting are not a random sample of Florida places or residents, so the observed-county association cannot be generalized statewide.
2. **Temporal alignment and variability:** Air records cover two calendar years; ACS estimate vintage is absent. Monitor availability is uneven, some county-years are missing or sparse, and annual averages can conceal seasonal or episodic pollution.
3. **Spatial mismatch:** A county mean of monitor-site means is not a county-wide, population-weighted exposure surface. County-level poverty rates likewise conceal within-county inequality. Inferring individual exposure or a tract-level relationship would be an ecological fallacy.
4. **Measurement and composition:** The supplied records include multiple sampling durations and POCs. The stated filtering/collapse avoids an obvious duplicate-duration problem, but the inputs do not provide a full QA/QC assessment or a way to assess site representativeness. Site counts vary (one to five) across counties.
5. **Confounding and inference:** No adjustment is made for urbanization, meteorology, traffic, industrial sources, demographics, or other factors. The sample is only 18 counties, and p-values are not a substitute for design quality or effect-size uncertainty.

**Conclusion:** These inputs are adequate for a cautious exploratory comparison in the 18 counties with monitor evidence; they do **not** provide meaningful statewide geographic coverage for a Florida poverty–air-quality conclusion. A stronger analysis would need broader spatially resolved PM2.5 estimates or more representative monitoring coverage, a documented ACS vintage, and a matched spatial/time scale (ideally tract or finer), with uncertainty and relevant confounders addressed.

## Output file

`fl_evidence_coverage.csv` has one row for each of Florida's 67 counties. It includes the tract count and aggregated socioeconomic totals/rate, monitor-site and site-day coverage, date/year coverage, county annual and two-year PM2.5 means, and a coverage status. Blank PM2.5 means indicate no eligible PM2.5 evidence in the provided monitor records; zero coverage counts are explicit.
'''
path=os.path.join(W,'inference_assessment.md')
with open(path,'w',encoding='utf-8') as f:f.write(text)
print(path,os.path.getsize(path))
# verify outputs
import pandas as pd
c=pd.read_csv(os.path.join(W,'fl_evidence_coverage.csv'))
print('csv',len(c),c.county.nunique(),c.pm25_site_count.sum(),c.pm25_site_day_count.sum(),c.pm25_coverage_status.value_counts().to_dict())
print('md bytes',os.path.getsize(path))