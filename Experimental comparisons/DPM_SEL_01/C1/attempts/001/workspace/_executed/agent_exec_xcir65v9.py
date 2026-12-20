import os, pandas as pd
out=os.environ['AGENT_WORKSPACE']; p=os.path.join(out,'import_checks.csv')
c=pd.read_csv(p)
extra=pd.DataFrame([{'check':'name_field_content','status':'REVIEW','count':144,'details':'Source name field contains the state label Arizona for all selected records, not facility names; preserved unchanged.','affected_hospital_ids':''}])
c=pd.concat([c,extra],ignore_index=True)
c.to_csv(p,index=False)
methods='''# Methods and data notes — Arizona hospitals

## Deliverables

- `az_hospitals.gpkg` — two GeoPackage layers:
  - **`hospitals`**: Arizona-filtered point records, including all source attributes, plus `county_geoid`.
  - **`county_summary`**: all 15 Arizona county polygons from the supplied county reference, with summary fields.
- `import_checks.csv` — import, attribute, coordinate, geometry, and county cross-check results, including flagged exceptions.

## Inputs and selection

Inputs were `hospitals.csv` (1,703 rows; 14 columns) and `counties.geojson` (442 county features). The hospital table contains five states, so records were selected by `state == "AZ"`: 144 retained and 1,559 excluded. No external data or geocoding was used.

All 144 Arizona rows were retained, including 9 `CLOSED` records; status has not been used to silently remove records. Source attributes were preserved. A five-character text `county_geoid` was added from numeric `county_fips` (zero-padded, e.g. 4013 → `04013`) to support stable joins. The original county and FIPS attributes remain available.

## Geometry and CRS

Point geometry was generated as **x = longitude, y = latitude**. The hospital CSV has no explicit CRS metadata. `EPSG:4326` (WGS 84) was assigned as the working geographic CRS based on the longitude/latitude field names, values within geographic coordinate ranges, and spatial agreement with the supplied county layer. This is a documented interpretation, not a source-metadata assertion. The supplied GeoJSON declares CRS84; both layers are written in interoperable geographic WGS 84 coordinates. Coordinates were not reprojected.

The supplied county features were filtered to Arizona (`STATEFP == 04`) and used as provided. All 15 county geometries were valid. The point coordinates all fall within the Arizona county polygon coverage. Spatial validation used a point-in-polygon `within` test.

## County summaries

`county_summary` covers all 15 counties, including counties with no source hospital rows. Counts are joined by **source-reported county FIPS**, not by point-in-polygon reassignment:

- `hospital_count`: all source rows reported for the county, including closed records.
- `open_count` / `closed_count`: status counts.
- `known_beds_sum`: sum of non-null `beds` values only.
- `records_with_beds` / `records_missing_beds`: make the bed-sum coverage explicit.

Thus zero reported facilities for a county is distinguishable from missing bed values. These are descriptive summaries of this table, not a complete or current census of facilities.

## QA results and limitations

- 144 point features; no missing/non-finite or out-of-range coordinates, duplicate hospital IDs, or exact duplicate coordinate pairs.
- County name and FIPS agree with the supplied Arizona county reference for every selected row.
- **Two county-attribution/location conflicts** were found. The source reports Gila County (`04007`) for hospital ID `177585542`, while its coordinate falls in Graham County (`04009`); it reports Pima (`04019`) for ID `7885739`, while its coordinate falls in Pinal (`04021`). Source county and FIPS values are preserved, not “corrected.” County summaries follow reported FIPS, so users should review these records before county-level interpretation or spatially reassign them under a documented policy.
- 41 bed values are null and all 144 staff values are null; nulls were not imputed. `name` contains the value `Arizona` on all 144 records and is **not a facility name**. No facility names were supplied in a usable field; do not use `name` as a map label.
- 14 counties have at least one source row; Greenlee County (`04011`) has none in this table.

See `import_checks.csv` for the detailed check statuses and exception IDs. The input does not document its reference date, coordinate provenance/accuracy, or county-boundary vintage; the output should not be interpreted as current or independently verified ground truth.
'''
open(os.path.join(out,'methods.md'),'w').write(methods)
print('methods written; deliverables',[(x,os.path.getsize(os.path.join(out,x))) for x in ['az_hospitals.gpkg','import_checks.csv','methods.md']])