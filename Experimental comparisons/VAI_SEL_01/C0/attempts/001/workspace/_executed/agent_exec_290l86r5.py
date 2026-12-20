from pathlib import Path
out=Path(os.environ['AGENT_WORKSPACE'])
text='''# Recommendation: prioritize tract review by distance to the nearest open general acute-care hospital

## Recommended indicator

Use **straight-line distance (km) from each census tract’s supplied internal point to the nearest Arizona hospital record marked `OPEN` and typed `GENERAL ACUTE CARE`**. Rank tracts from farthest to nearest (rank 1 = farthest / highest screening priority). Treat this as a **screen for closer review**, not a measure of actual travel time or a finding that residents lack care.

This type-filtered nearest-facility measure is the clearest first-pass indicator for general hospital access: a nearby psychiatric, long-term-care, or rehabilitation facility is not necessarily a substitute for a general acute-care hospital. If the review is deliberately about *any* recorded hospital type, use `nearest_open_hospital_km` and its rank in the comparison CSV instead; that all-type measure is included as a sensitivity comparison.

## What the comparison shows

- The analysis covers **1,009 Maricopa County census tracts**. It uses the tract `INTPTLAT`/`INTPTLON` internal points as neighborhood proxies.
- Nearest open general acute-care distance has a **4.14 km median** and **9.75 km 90th percentile**; the maximum is about **95.21 km**. The long-distance tail is a clear signal for review, but the location proxy and straight-line method should be checked before interpreting individual outliers.
- Nearest open all-type hospital distance is closely related, but not identical: its rank has Spearman correlation **0.866** with the acute-care distance rank. Of the 101 tracts in the farthest-distance decile for the all-type measure, **91** also fall in the farthest-distance decile for the acute-care measure.
- Counts within **10 km** and **25 km** are provided as alternatives and context (both for all open facility types and for general acute care). Counts describe nearby recorded-site density and redundancy, but a radius is an arbitrary straight-line threshold and counts do not account for facility size, service availability, or population demand. Use them as secondary context rather than the sole priority score.

## Method and interpretation

Hospital locations were filtered to Arizona records with status `OPEN`; acute-care indicators further filter to `GENERAL ACUTE CARE`. Distances and radius counts use a projected metric CRS (EPSG:26912) and Euclidean point-to-point distance from the tract internal point to hospital points. The CSV includes raw measures and within-county priority ranks for each candidate metric; **rank 1 means least measured access** (farthest distance or fewest nearby facilities). Ties share a rank.

The supplied population table gives Maricopa County’s 2024 population (**4,673,096**) but not tract-level population, so these indicators are not population-weighted and cannot identify how many people are affected. The results also do not account for roads, traffic, public transit, barriers, hospital capacity, specialty services, or whether source records are current. For operational decisions, validate high-priority tracts using current facility/service data and a road-network travel-time analysis; combine with tract population or other vulnerability measures if the goal is to prioritize people, not geographic areas.

## Deliverables

- `maricopa_indicator_comparison.csv` — one row per Maricopa tract, candidate access indicators, and priority ranks.
- `recommendation.md` — this recommendation and methodology.
'''
(out/'recommendation.md').write_text(text)
print((out/'recommendation.md').stat().st_size, (out/'maricopa_indicator_comparison.csv').stat().st_size)
