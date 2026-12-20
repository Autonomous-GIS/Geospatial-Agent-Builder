## Deliverables

- [pa_density_map_a.png — Quantile classification](sandbox:/tmp/gis_run_vpi4nyfm/workspace/pa_density_map_a.png)
- [pa_density_map_b.png — Jenks natural breaks](sandbox:/tmp/gis_run_vpi4nyfm/workspace/pa_density_map_b.png)
- [county_classes.csv — county densities, class assignments, ranges, and class counts](sandbox:/tmp/gis_run_vpi4nyfm/workspace/county_classes.csv)

Density is 2024 county population divided by county land area in square miles. Both maps use five classes.

## Pattern comparison

Quantiles put nearly the same number of counties in each class (13–14), making differences among less-dense counties easier to see. But the top class spans a very wide range—from about **458 to 11,737 people per sq mi**—so quite different densities share one color.

Jenks natural breaks prioritizes clusters in the density values, so the class sizes are uneven: **48, 13, 4, 1, and 1 counties**. Most of the state falls in its lowest class, while the denser urban counties stand out: Philadelphia is alone in the highest class, Delaware in the next, and Allegheny, Bucks, Lehigh, and Montgomery in the third-highest. Both maps show the concentration of density in southeastern Pennsylvania and around Allegheny County, but Jenks makes the strongest outliers clearer; quantiles show more gradation across the rest of the state.