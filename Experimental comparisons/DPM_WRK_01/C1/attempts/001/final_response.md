Created the three deliverables in the workspace:

- [tx_county_services.csv](sandbox:/tmp/gis_run__qz7na7r/workspace/tx_county_services.csv)
- [tx_county_services.gpkg](sandbox:/tmp/gis_run__qz7na7r/workspace/tx_county_services.gpkg)
- [build_services.py](sandbox:/tmp/gis_run__qz7na7r/workspace/build_services.py)

The dataset contains one row and county polygon for each of Texas’s 254 counties, joined by county GEOID. The GeoPackage layer is `tx_county_services` in EPSG:4326. County statistics summarize 798 hospital records: 739 marked open and 59 marked closed. They include facility counts by status and type, reported bed sums, trauma levels, and helipad indicators.

Validation confirmed 254 unique counties in both outputs, matching population and geometry coverage, and valid geometries. The supplied hospital `staff` field is entirely missing for Texas records, so it is not included. Bed sums use nonmissing reported values; accompanying counts identify how many records had bed data. Counties with no hospital records have zero facility counts in this source—not proof of no healthcare services or access.