## Deliverables

- [Quantile map — `pa_density_map_a.png`](sandbox:/tmp/gis_run_1tny6cb5/workspace/pa_density_map_a.png)
- [Natural-breaks map — `pa_density_map_b.png`](sandbox:/tmp/gis_run_1tny6cb5/workspace/pa_density_map_b.png)
- [County densities and class assignments — `county_classes.csv`](sandbox:/tmp/gis_run_1tny6cb5/workspace/county_classes.csv)

Density is the supplied 2024 county population divided by the supplied county land-area field, shown as **residents per square mile**. The join and outputs were validated for all 67 Pennsylvania counties.

## Pattern comparison

**Quantiles** create near-equal groups of counties (14, 13, 13, 13, 14), with upper breaks at 53.4, 98.6, 193.5, 458.2, and 11,736.8 residents per square mile. This emphasizes county rank and shows a broader high-density tier, including counties in southeastern Pennsylvania and Allegheny County.

**Natural breaks** create value clusters with counts of 48, 13, 4, 1, and 1; their upper breaks are 273.8, 873.7, 1,820.1, 3,181.4, and 11,736.8. This emphasizes the strong high-density concentration: Delaware County is alone in the fourth class and Philadelphia alone in the fifth, while most counties fall in the lowest class.

The choice of grouping therefore changes how much variation is visible among most counties. These are county-level density summaries, not measures of conditions within a county or individual risk. The supplied inputs do not specify the population publisher or methodology, and the class breaks are descriptive—not policy or significance thresholds.
