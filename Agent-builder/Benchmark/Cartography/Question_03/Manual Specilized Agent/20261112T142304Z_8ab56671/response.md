## Map brief — draft, not release-ready

I prepared two **separate one-page PDFs** intended as a paired brief. They are not combined into a single two-page file. **The park page is not a Brooklyn-only map:** the registered park layer rendered all 201 features, and the available tools did not provide a way to filter it to Brooklyn. Treat that page as a draft only—not as evidence of Brooklyn neighborhood patterns.

### Page 1 — Older-adult population

[Brooklyn: estimated population aged 65+ (PDF)](/bigdata/s0/abk6234/Agent-Maker/Agent-builder/Benchmark/Cartography/Question_03/Manual%20Specilized%20Agent/20261112T142304Z_8ab56671/artifacts/cartography_run_037b1de3a852/map_6a7724130b.pdf)

This map uses proportional symbols for estimated **counts** of residents aged 65+ by 2020 Neighborhood Tabulation Area (NTA). That encoding avoids implying that raw counts are rates or densities. The source profile reports values from 0 to 16,669, with a median of 6,751; 14 of 69 NTAs are missing an estimate, and one has a reported zero. Missing values are not zero.

The estimates are 2020–2024 ACS five-year tract estimates aggregated to 2020 NTAs. They are exploratory rather than official NTA ACS estimates; ACS margins of error were not propagated. The map can show where estimated counts are larger or smaller, but counts alone do not indicate the share of each neighborhood that is older, nor do they establish individual need.

### Page 2 — Mapped park-property share

[Mapped park-property coverage by neighborhood (PDF)](/bigdata/s0/abk6234/Agent-Maker/Agent-builder/Benchmark/Cartography/Question_03/Manual%20Specilized%20Agent/20261112T142304Z_8ab56671/artifacts/cartography_run_037b1de3a852/map_f75ce033fc.pdf)

The layer’s fraction ranges from 0 to about 0.98; 13 features are zero and none are missing. It is shown with a sequential choropleth and Jenks classes. However, the export contains **201 mapped features**, not a Brooklyn-filtered subset. The Brooklyn NTA layer was used as context, not as a filter. The title’s Brooklyn focus should therefore **not** be taken to mean the park data have been isolated to Brooklyn.

The park layer has no verified source, custodian, license, reference date, or exact fraction definition in its metadata. Confirm its provenance, borough coverage, and calculation before using it for a Brooklyn comparison.

### Interpreting the pair: coverage is not access

Even a verified share of neighborhood land mapped as park property would not, by itself, measure access to public recreation space. It does not establish public entry, usable recreation area, operating hours, entrances, walking routes or barriers, safety, quality, capacity, programming, or accessibility for older adults. A high land share may also reflect large park parcels rather than nearby, usable space for residents. These maps cannot support conclusions about whether older adults can reach or use recreation facilities.

### Production and QA

Both PDFs use EPSG:2263; no scale bar was added. Style manifests are available alongside the exports:

- Page 1 style manifest: `map_6a7724130b.manifest.json` — proportional symbols; five quantile classes, with zero and NoData separate.
- Page 2 style manifest: `map_f75ce033fc.manifest.json` — sequential choropleth; five Jenks classes, with zero separate.

Automated audits found that legends cover the mapped features and that palette colors pass a basic luminance check. **Both exports still require human review** for final-size legibility, symbol overlap, layout, and accessibility; the park export is explicitly flagged as draft because its provenance is unverified. I have not visually inspected the maps. Authorized human review is required before drawing decision-critical conclusions or releasing either map.
