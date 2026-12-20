Completed the analysis and saved the three requested files:

- [county_service_accounts.csv](sandbox:/tmp/gis_run_zdvwbb7p/workspace/county_service_accounts.csv)
- [statewide_reconciliation.csv](sandbox:/tmp/gis_run_zdvwbb7p/workspace/statewide_reconciliation.csv)
- [validation.md](sandbox:/tmp/gis_run_zdvwbb7p/workspace/validation.md)

**Key findings:** The 20 km accounts total 17,934 bed assignments, but those represent 15,307 unique recorded beds: hospitals are counted in multiple counties. Therefore, the county rates are **not additive** and cannot be summed or population-weighted into a valid statewide total. The deduplicated Arizona-located inventory gives a recorded rate of **2.019 beds per 1,000 residents** using the supplied 2024 population.

At the 10 km alternative, county-account beds total 16,611; eight county estimates change, with larger rate reductions in Apache, Graham, and Pinal. The statewide deduplicated inventory remains unchanged. These are proximity-based recorded-bed rates; missing bed counts are not imputed.