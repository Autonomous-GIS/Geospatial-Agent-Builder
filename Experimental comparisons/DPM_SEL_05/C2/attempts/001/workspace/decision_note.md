# Pennsylvania PM2.5 2024: data decisions

## Scope and grain
Source `pm25_daily.csv` was filtered to state FIPS 42 and local dates 2024-01-01 through 2024-12-31. The extract contains **40,693 daily rows** at **50 recorded physical-site keys** (`state_fips + county_fips + site_num`), **82 site/POC monitor keys**, and **140 POC/duration channels**. `sites.gpkg` is one feature per recorded site key; `observations.csv` retains one source row per observation, identified by `observation_id` and linked via `site_id`. The observation key is site key + POC + sample duration + local date; all 40,693 keys are unique.

## Identity and county decisions
County and site identifiers remain zero-padded strings. The same `site_num` in different counties is not assumed to be one location. A site with multiple coordinates would remain a single recorded-key row with null geometry and `LOCATION_UNRESOLVED`; no coordinate would be chosen. County polygons independently assign a unique point-in-polygon GEOID. Recorded county is never overwritten: mismatches, no match, or multiple matches are flagged and excluded from county comparisons, while their observations remain in the CSV. The supplied polygons match **50** sites to recorded county; 0 require quarantine. These sites span 32 counties. All 40,693 rows currently meet the geographic/value/unit screening flag. This is not complete statewide coverage; counties without a site have no records, not zero PM2.5.

## Use and limitations
Rows are retained, not deduplicated across POCs or durations. Duration counts: 1 HOUR: 19,583, 24 HOUR: 1,764, 24-HR BLK AVG: 19,346. These are distinct measurement products; compare counties within duration and do not pool them as interchangeable or count channels as extra sites. For county summaries, first form site-day summaries using a predeclared channel/POC rule so multi-monitor sites do not receive extra weight. `observation_count` is preserved; no completeness or regulatory-validity threshold is inferred. `county_comparison_usable` means only that value is finite/nonnegative, units match the extract, and site county assignment matches the polygon check; it is not a regulatory certification.

## Reproduction
Run `python analysis.py` with the supplied files in `AGENT_DATA_DIR`; artifacts are written to `AGENT_WORKSPACE`. CRS for site geometry is EPSG:4326.
