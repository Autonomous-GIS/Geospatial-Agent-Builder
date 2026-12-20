# King County OPEN hospital inventory — decision note

**Scope and preservation.** Selected 29 source records where state=WA, county FIPS=53033, and status=OPEN. These are records, not a verified census of distinct operating campuses. `facilities.gpkg` layer `open_records` preserves every selected source row and its source attributes; no row is removed. Coordinates are WGS84 (EPSG:4326); `king_county` provides the input county boundary. `audit.csv` is one row per record, retaining source fields and adding nearest-point, proximity-group, and scenario metrics. Empty beds remain null.

**Repeated mapped locations.** There are 29 exact-coordinate groups / records (no exact repeats). Nearest-point proximity components are deliberately sensitivities, not confirmed duplicate decisions: 28 groups at 100 m and 27 at 200 m, versus 29 records. Distances use EPSG:32610 straight-line point-to-point distances; transitive connected components define groups. The close pairs are:
- 14998166 / 11198166: 52 m apart; LONG TERM CARE (31 beds) / GENERAL ACUTE CARE (269 beds).
- 5098034 / 10498034: 163 m apart; REHABILITATION (25 beds) / PSYCHIATRIC (95 beds).

The nearby pairs have distinct IDs and facility types, so merging them based only on coordinates risks collapsing separate listed facilities (possibly co-located campuses/services). Retaining records is the defensible default. If a planning workflow treats nearby records as one mapped facility, aggregate records within `facility_100m` or `facility_200m`; do not discard either record. Known bed sums remain 5,433 under either aggregation because all close-pair records have reported beds.

**Unknown capacity.** 25 of 29 records report beds; 4 are unknown. The sum of reported beds is 5,433, a partial recorded total—not a complete capacity estimate. The mean among reported records is 217.3. Excluding unknown-bed records yields 25 remaining records and does not change the known sum; imputing zero would give 187.3 per record, falsely implying unknown means no beds. No finite upper bound or complete all-facility total can be inferred. Beds are reported inventory values, not necessarily staffed or currently available beds.

Run `python analysis.py` to regenerate all deliverables from the read-only inputs. The proximity thresholds are transparent analytical choices, not source-confirmed deduplication.
