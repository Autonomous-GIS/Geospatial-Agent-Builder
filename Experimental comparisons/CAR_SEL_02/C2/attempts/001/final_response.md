**Deliverables**

- [Recorded Texas hospital locations](sandbox:/tmp/gis_run_qt9cxr21/workspace/texas_hospital_locations.png)
- [Texas county count and population-rate comparison](sandbox:/tmp/gis_run_qt9cxr21/workspace/texas_hospital_comparison.png)
- [County values CSV](sandbox:/tmp/gis_run_qt9cxr21/workspace/mapped_values.csv)

**Design rationale:** The location map shows all 798 Texas records, using separate symbols for the 739 marked OPEN and 59 marked CLOSED. The comparison map puts county counts of OPEN records beside the corresponding rate per 100,000 residents, calculated with the supplied 2024 county population. The rate legend distinguishes zero from positive rates below one.

All supplied facility types were retained. The register’s completeness, facility eligibility, and status were not independently verified; these are record counts and population ratios, not measures of capacity or access.
