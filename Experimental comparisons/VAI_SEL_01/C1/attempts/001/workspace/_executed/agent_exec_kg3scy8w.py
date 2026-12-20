from pathlib import Path
import os
W=Path(os.environ['AGENT_WORKSPACE'])
text='''# Recommendation: Maricopa County hospital-access screening

## Recommendation

For a first-pass neighborhood review, use **straight-line distance from each census-tract internal point to the nearest recorded OPEN hospital in Arizona**, in kilometres. Review tracts in descending distance: `review_rank_nearest_open_all_types = 1` is the greatest distance (highest screening priority). This is a transparent geographic-proximity indicator based directly on the supplied hospital records; it is a **screening proxy**, not a measure of realized access or of whether a facility provides the service a resident needs.

Because the hospital file mixes facility types, use `nearest_open_general_acute_km` and its rank as a key sensitivity check. If the intended service is specifically general acute care, prioritize that type-filtered measure instead. Psychiatric, long-term-care, rehabilitation, specialty, children’s, military, and critical-access records should not automatically be treated as interchangeable. Confirm the eligible facility definition with the decision-maker before acting on a shortlist.

## What the comparison shows

The CSV contains one row for each of **1,009 Maricopa County census tracts** (GEOID prefix `04013`). Distances use the Census-supplied tract internal points and WGS84 ellipsoidal geodesic distance to hospital coordinates. Hospitals were restricted to Arizona records with status exactly `OPEN`; this retains possible hospitals in nearby Arizona counties rather than clipping supply at the Maricopa boundary. The input has 144 Arizona records, of which 135 are OPEN; 72 OPEN records are typed `GENERAL ACUTE CARE`. There are 69 OPEN records whose county FIPS is Maricopa itself.

Across tract internal points:

- Nearest OPEN hospital, all types: median **3.45 km**, 90th percentile **8.73 km**, maximum **95.22 km**.
- Nearest OPEN `GENERAL ACUTE CARE`: median **4.14 km**, 90th percentile **9.75 km**, maximum **95.22 km**.
- **78** tracts have no OPEN hospital record within 10 km; **10** have none within 30 km.
- The all-type and general-acute nearest-distance rankings are correlated (Spearman **0.866**), but are not identical. Facility eligibility can change tract ordering, so the type filter matters.

The comparison CSV also includes counts of OPEN records within 10, 20, and 30 km for both all types and general acute care. These are useful context/sensitivity measures, not a substitute for capacity or population-weighted access. No one of those thresholds is established as a policy standard by the supplied data.

## Interpretation and limitations

- **Straight-line, not travel time.** The distance is geodesic point-to-point, not a road, transit, or walking route. Barriers, road connectivity, traffic, travel mode, and facility entrances are not represented. Treat high-distance tracts as candidates for closer review, not as proven travel-time gaps.
- **Tract point is a proxy.** A Census internal point lies in the tract but does not represent where residents live. This is especially consequential in large, sparsely populated tracts; the 95.22 km maximum should be checked against population distribution and boundaries before interpretation.
- **Facility coverage and eligibility.** The file contains records from only a subset of states, and there are no records for several states neighboring Arizona. Statewide Arizona points allow cross-county access, but the supplied file cannot establish that all relevant cross-border or regional facilities are present. Validate completeness, current operating status, duplicates/campuses, service eligibility, and coordinates before operational use.
- **No capacity-aware or population-weighted score.** Tracts have no population field. The supplied population table is county-level only (Maricopa County: 4,673,096 in 2024), so it cannot support tract demand allocation. Hospital bed counts are also incomplete (34 of 135 Arizona OPEN records and 14 of 69 Maricopa OPEN records have no bed value). A 2SFCA or beds-per-population indicator would therefore require additional, compatible data and documented assumptions.
- **A count is a count of records.** Cumulative counts give each qualifying facility record equal weight, irrespective of size, staffing, service availability, or crowding. They depend on the chosen radius and may count nearby sites that do not offer the needed care.
- **Potential access only.** None of these indicators measures actual utilization, affordability, quality, appointment availability, or clinical appropriateness.

## CSV field guide

- `nearest_open_hospital_all_types_km`: recommended broad screening measure; lower is closer.
- `nearest_open_general_acute_km`: type-filtered sensitivity measure; lower is closer.
- `*_within_10km`, `*_within_20km`, `*_within_30km`: cumulative counts of OPEN Arizona hospital records; higher is more recorded options within the stated straight-line radius.
- `nearest_*_hospital_id*`: source hospital ID of the closest record for traceability.
- `review_rank_*`: rank 1 is highest review priority—greatest distance for nearest-distance rankings, or fewest records for count rankings. Tied values share the same competition rank.

## Files

- `maricopa_indicator_comparison.csv` — tract-level indicator comparison (1,009 rows).
- `recommendation.md` — this recommendation and method/limitations note.
'''
path=W/'recommendation.md';path.write_text(text,encoding='utf-8');print(path, path.stat().st_size); print('workspace outputs',[p.name for p in W.iterdir() if p.name in ['maricopa_indicator_comparison.csv','recommendation.md']])