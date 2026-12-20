## 2024 PA/NJ/NY PM₂.₅ assessment

**Measured monitor concentrations.** The supplied network contains 87 sites: 47 in Pennsylvania, 18 in New Jersey and 22 in New York. The supplied 2024 annual values range from **3.96 to 10.08 µg/m³**; the unweighted mean across sites is **6.79 µg/m³**.

| State | Sites | Mean | Median | Range (µg/m³) |
|---|---:|---:|---:|---:|
| PA | 47 | 7.18 | 7.02 | 4.98–10.08 |
| NJ | 18 | 6.33 | 6.41 | 4.91–7.65 |
| NY | 22 | 6.34 | 6.55 | 3.96–8.31 |

These are summaries of monitor locations, not state-wide averages. Site counts and locations differ across states. The highest supplied measurement is at site 421010004 in the Philadelphia area; the lowest is at site 360310003 in upstate New York.

**Modeled surface.** The supplied raster is an IDW interpolation using eight neighbors and power 2, built from 69 training sites; 18 sites were withheld. Across its valid 2.26-km grid cells, modeled values range from **3.96 to 10.01 µg/m³** (median **6.07**). Its highest and lowest grid values occur near Philadelphia and northern New York, respectively. These are modeled cell estimates—not monitor readings—and their distribution should not be treated as directly equivalent to the site-based summaries.

At the 18 withheld monitor locations, sampled raster values had a mean error of **+0.37 µg/m³** (modeled minus measured), **MAE 0.71 µg/m³**, **RMSE 0.81 µg/m³**, and correlation **0.71**. This is an internal holdout check, not independent external validation. All 18 withheld sites had valid raster values; six training-site locations sampled as nodata.

**Limits.** The supplied data support describing monitored annual concentrations and a screening interpolation, but not personal or population exposure, health effects, pollution sources, causation, or a regulatory-compliance determination. The station summaries are unweighted, and the surface is not an exposure model.

The monitor-to-surface comparison is available at `Workspace/pm25_2024_monitor_surface_validation.csv`.
