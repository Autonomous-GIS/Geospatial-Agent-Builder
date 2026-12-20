The delivered files have been checked against the supplied inputs: all 15 Arizona county records reconcile to the population, facility-count, missing-bed, and reported-bed calculations. Statewide totals were also checked after deduplicating on facility ID.

- [county_service_accounts.csv](sandbox:/tmp/gis_run_vq3nqxyk/workspace/county_service_accounts.csv)
- [statewide_reconciliation.csv](sandbox:/tmp/gis_run_vq3nqxyk/workspace/statewide_reconciliation.csv)
- [validation.md](sandbox:/tmp/gis_run_vq3nqxyk/workspace/validation.md)

**Interpretation:** Do not add the county rates to obtain a statewide rate. At 20 km, the accounts have 179 facility-county appearances but 135 distinct facilities; their 17,934 account beds include repeat counts, compared with 15,307 reported beds after deduplication. The deduplicated ratio is **2.0188 recorded beds per 1,000 Arizona residents** (population 7,582,384), but it is incomplete: 34 Arizona OPEN records lack bed counts, and the supplied facility file does not represent Arizona’s neighboring states.

The 10 km scenario yields 16,611 account beds. The largest county change is Pinal, whose rate rises from 2.7712 to 4.7328 per 1,000 at 20 km; the highest-rate county also switches between the 10 km and 20 km scenarios. Rates use all facility types marked OPEN and a straight-line county-polygon buffer—not road or travel-time access.
