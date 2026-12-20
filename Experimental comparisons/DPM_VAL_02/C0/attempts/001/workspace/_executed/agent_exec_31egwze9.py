from pathlib import Path
import os, pandas as pd
W=Path(os.environ['AGENT_WORKSPACE']); df=pd.read_csv(W/'tx_hospital_county_audit.csv',dtype=str)
ex=df[df.discrepancy.eq('True')]
lines=[
'# Texas hospital county-assignment audit', '',
'## Deliverables',
'- `tx_hospital_county_audit.csv` — all Texas records in the source file (798 rows), with mapped county, mapped county FIPS, comparison flags, and audit status.',
'- `tx_hospital_exceptions.gpkg` — the 21 records where recorded county name and/or FIPS disagrees with the mapped county; point geometry is the supplied longitude/latitude (EPSG:4326). Layer: `hospital_county_exceptions`.',
'- `review_notes.md` — this methods and findings summary.', '',
'## Findings',
'- 777 of 798 records agree on both county name and county FIPS (97.4%).',
'- 21 records need review (2.6%): 15 `FIPS_MISMATCH`, 4 `NAME_MISMATCH`, and 2 `NAME_AND_FIPS_MISMATCH`.',
'- Each mismatch represents comparison to the county polygon containing the supplied point. The specific point-based assignments can be reviewed in the CSV and exception layer.',
'', '### Exceptions (hospital ID; recorded → mapped)',
]
for _,r in ex.iterrows():
    lines.append(f"- `{r['hospital_id']}` — {r['audit_status']}: {r['county']} / {r['recorded_county_fips']} → {r['mapped_county']} / {r['mapped_county_fips']}.")
lines += ['', '## Method',
'- Used `state == TX` to select records; included all statuses, not just OPEN.',
'- Used each hospital latitude/longitude as a WGS84 point and spatially assigned it to the Texas county polygon containing it (`within` predicate) from `counties.geojson`.',
'- Compared the recorded county name (case-insensitive, trimmed) and recorded county FIPS (zero-padded to five characters) independently with the mapped county name and polygon GEOID. A record is MATCH only when both comparisons agree. CSV includes both individual comparison flags and a combined status.',
'- All 798 Texas points had exactly one containing Texas county polygon; none were spatially unmatched or multiply assigned in this operation.',
'', '## Limitations / review guidance',
'- This is a coordinate-versus-polygon consistency check, not an authoritative verification of hospital address, facility identity, or the currency/accuracy of either input source. A mismatch can reflect an incorrect point, incorrect recorded county/FIPS, boundary/polygon issues, or source timing. Confirm against a reliable facility address and authoritative county/FIPS reference before changing source records.',
'- Names and FIPS are assessed separately: name agreement alone is not sufficient to establish correct FIPS, and vice versa. The `*_MISMATCH` labels describe only the comparison outcome.',
'- The polygon input contains 254 Texas counties; the audit uses its supplied geometry and does not independently validate the boundaries.',
'', '## Inputs',
'- `hospitals.csv` — hospital attributes, including state, recorded county/FIPS, and coordinates.',
'- `counties.geojson` — county polygons with county names and GEOIDs.', '']
(W/'review_notes.md').write_text('\n'.join(lines),encoding='utf-8')
print('wrote notes', (W/'review_notes.md').stat().st_size)