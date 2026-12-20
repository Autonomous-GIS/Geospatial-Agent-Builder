## Selected source: `facilities_brooklyn.csv`

It is the better basis for a reusable *general* public-services inventory: it contains 10,030 facility records and facility categories, types, operators, and service-area fields. The supplied `schools_brooklyn.gpkg` contains 600 point features but is a schools-only subset, so it is not suitable as the general inventory.

## Prepared draft

- **Draft:** `derived_6f4308bbff7e43`
- **Format and path:** CSV, `/bigdata/s0/abk6234/Agent-Maker/Agent-builder/Benchmark/Data_Management/Question_01/Manual Specilized Agent/20261112T140908Z_167c5a6d/artifacts/data_management_d3c19f8117ec/drafts/3c699839f85c4f8e/curated_draft.csv`
- **Rows:** 10,030; all 38 source fields retained through an explicit identity field mapping. No fields were unmapped or quarantined.
- **Row identity:** `uid` is unique across all 10,030 records.
- **Draft SHA-256:** `783d2e9722393504f32f83139334222d2a1586b2d950a72a04270dc5feb909fb`
- **QA:** Passed with warnings; the output was re-inspected and its checksum and QA were re-checked.
- **Raw snapshot:** `/bigdata/s0/abk6234/Agent-Maker/Agent-builder/Benchmark/Data_Management/Question_01/Manual Specilized Agent/20261112T140908Z_167c5a6d/artifacts/data_management_d3c19f8117ec/staging/c5759db330ce47473bf7/facilities_brooklyn.csv`  
  Source SHA-256: `ce89c5a92b681f45f28f2aa729c10521f14d3b39a80d68ef31f63a668e28e907`; staging confirmed the original unchanged.

## Important limitations

This is **not yet a GIS-ready spatial layer**. The source is a CSV table; its `geometry` field is text, with 148 nulls, and no CRS is declared. Latitude/longitude have non-null values but include 0.0 extrema, which need investigation before spatial use. Topology could not be checked because the data is not vector geometry; CSV-to-GeoPackage and CSV-to-Parquet conversion were unsupported. I did not infer a CRS, alter coordinates, or remove records.

Custodian, license, valid time, and classification are unknown. The local file-age check passed a 365-day threshold, but that does not establish source valid time or upstream freshness. Address fields were flagged for steward privacy review. **Do not promote or broadly share this draft yet:** obtain provenance and licensing metadata, resolve spatial-coordinate and geometry issues, and have a steward review the address fields.
