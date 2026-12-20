## Assessment

**The files are adequate for an exploratory inventory of listed records by Brooklyn neighborhood, but not sufficient by themselves to establish actual neighborhood service availability.** They do not show that each row is a distinct, currently operating, accessible service, or that the inventory is complete or current.

### What is supplied

- `facilities_brooklyn.csv`: **10,030 records** across 38 fields, including facility names and categories, source identifiers, service-area labels, capacity fields, NTA codes, latitude/longitude, and point geometries. The `uid` values are unique, but that does not prove each row represents a unique facility.
- `nta_brooklyn.gpkg`: **69 NTA2020-labelled neighborhood polygons** in **EPSG:4326**. Their geometries passed basic validity and emptiness checks.

The files contain little source documentation: the CSV has no date or CRS field, and the GeoPackage has no embedded metadata table. Its feature-level timestamps do not establish the facilities’ data dates or the boundaries’ effective date.

### Geographic coverage and assignment issues

I screened the CSV’s latitude/longitude against the polygons, treating the coordinate pairs as longitude/latitude in the polygons’ geographic coordinate frame. The CSV does not declare its datum, so these are diagnostic results, not final assignments.

- **148 records** have latitude and longitude of `0,0` and no point geometry; they cannot be assigned from their coordinates.
- Of **9,882 records with nonzero coordinates**, **47 points fall outside all 69 polygons**. These include waterfront, pier, and ferry locations; 30 are labelled Regional and 17 Local. Some may be legitimate sites whose point falls outside neighborhood land polygons, rather than erroneous records.
- **67 of 69 NTAs** have at least one point assigned in this screening. The two with none are Holy Cross Cemetery and Jamaica Bay (West); their zero counts should not be interpreted as residential service gaps.
- Among **9,844 positioned records with a recorded `nta2020` value**, **12 disagree with point-in-polygon assignment**. Nine of those points are outside the supplied polygons; the other three are Parade Grounds records whose points fall in a different NTA. Some stored codes are for Manhattan or Queens even though the supplied boundary layer is Brooklyn-only.
- The CSV’s WKT and `xcoord`/`ycoord` values look like projected coordinates, but their CRS is undeclared. Do not overlay them directly on the EPSG:4326 polygons until the CRS is verified.

### Defensible uses

The files can support a **qualified, as-supplied inventory**: exploratory maps and counts of listed records by category or NTA, plus data-cleaning and coverage checks. For neighborhood assignment, use an explicit spatial rule, retain the original NTA code, and flag missing, outside, and disagreeing cases rather than silently replacing values.

Counts need careful labeling. Of the 9,882 positioned records, **5,843 share a coordinate pair with at least one other record**; 421 rows repeat a coordinate/name/datasource combination beyond the first. These are co-location or duplicate candidates—not proof of duplicate facilities—because the data do not define whether a row is a site, program, service, or source record.

### Limits on interpretation

- **The rows are not verified active services.** There are no explicit operating-status, hours, eligibility, or service-date fields. The `optype` field is missing for 2,678 records; 4,994 are labelled “Non-public.” The files do not establish what “Public” guarantees about access.
- **Service scope is not the same as neighborhood access.** The CSV labels 7,572 records Local and 2,458 Regional, but provides no catchments or travel times. A point assigned to an NTA does not show which residents can reach or use the service.
- **Capacity is not ready to use as a supply measure.** Capacity is zero in 9,432 records, and `captype` is absent in 9,371 (93.4%). Where units are present, they vary, including seats, beds, and routes. The files do not clarify whether zero means no capacity or unknown/default capacity.
- **Completeness and timing are unverified.** The CSV combines 49 datasource codes but gives no overall snapshot date or source-specific update dates. Counts may reflect different source coverage or freshness.
- **Counts do not establish adequacy or equity.** There are no population denominators, demand measures, or access/catchment data. The boundaries alone cannot show whether services meet neighborhood need.

**Conclusion:** Use these inputs for descriptive, exploratory counts of listed records, with explicit spatial and category caveats. Do not use them alone to claim current service availability, service adequacy, access, or equity. Stronger analysis would require source and date documentation, a defined row/site model, verified CRS and reconciled assignments, current operational and access information, interpretable capacity, and population or travel-access measures.
