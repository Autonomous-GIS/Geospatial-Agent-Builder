## 2024 PA/NJ/NY PM₂.₅ assessment

**Measured at monitors:** The supplied files contain 87 sites—47 in Pennsylvania, 18 in New Jersey, and 22 in New York. The supplied 2024 annual values range from **3.96 to 10.08 µg/m³**; the site-level mean is **6.79 µg/m³** and median **6.77 µg/m³**. State means are **7.18 µg/m³** for Pennsylvania, **6.33** for New Jersey, and **6.34** for New York. These are unweighted summaries of monitor sites, not area- or population-weighted regional averages. The source table labels the values as EPA 2024 annual AQS data; annual completeness and calculation details are not included.

**Estimated between monitors:** The supplied raster is an inverse-distance-weighted surface (power 2, eight neighbors) made from 69 training sites. It has approximately **2.26 km** cells and is specified for the training-site convex hull. Its values range from **3.96 to 10.01 µg/m³**; its mean of **6.26 µg/m³** summarizes valid raster cells, not monitor readings. It is a model estimate, not a continuous measurement.

**Screening comparison:** At the 18 sites excluded from training, nearest-cell predictions averaged **0.37 µg/m³ higher** than the supplied monitor values; mean absolute error was **0.71 µg/m³** and RMSE **0.81 µg/m³**. This is a limited check, not definitive validation: the holdout selection and spatial independence are undocumented, and the comparison uses raster cells rather than point-scale predictions.

**Limits:** The supplied material supports a descriptive view of annual monitor values and a screening interpolation—not a regulatory attainment determination or inference about personal or population exposure. The surface may smooth local variation, and no uncertainty layer is supplied. Exposure assessment would require additional information, such as population, time-activity, and indoor conditions.

The calculations and input checks are recorded in `Workspace/skill_task_state.json`.
