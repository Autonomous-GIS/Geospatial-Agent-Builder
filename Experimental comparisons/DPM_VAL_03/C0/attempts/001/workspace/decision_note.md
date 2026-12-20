# Decision note: OPEN Pima County facilities

Created `validated_facilities.gpkg`, layer `validated_facilities`, as point features in **NAD83 / UTM zone 12N (EPSG:26912; metres)**. The input CSV has 1,703 rows; 21 match the supplied administrative attributes (state AZ, county Pima, county FIPS 04019) and status OPEN. All 21 are included. Selection follows the supplied records rather than dropping a facility based on a boundary overlay.

**Record-preservation result: PASS.** Read-back checks found 21 features with a one-to-one match to the selected unique hospital IDs. Every supplied attribute (including original coordinate text and blank values) matches exactly. Projected geometries match the transformation of the supplied longitude/latitude to within 0 m maximum; maximum inverse-transform round-trip discrepancy is 1.77e-09 m. Per-feature details are in `validation.csv`.

**Spatial caveat:** 20 recorded points are covered by the supplied Pima County boundary; 1 is outside it: 0007885739, approximately 606 m beyond the supplied polygon. The outside point is retained to preserve the source's OPEN Pima record, and is flagged in the validation table (including distance to boundary). Thus the layer faithfully preserves the supplied records, but that flagged coordinate is not spatially corroborated by the supplied county polygon. This is a data discrepancy, not a claim that the facility is currently operating or that the source record is independently verified.

The layer keeps the source schema and values as text to preserve IDs, blanks, and coordinate strings; geometry is separately projected from numeric longitude/latitude. `analysis.py` reproduces the layer, validation table, and this note from the read-only inputs.
