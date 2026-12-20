Created the three requested deliverables in `AGENT_WORKSPACE`:

- `harris_hospital_intensity.gpkg` — 1 km intensity grid with 5 km and 20 km Gaussian scales, plus study-area, Harris County, and in-area hospital layers.
- `scale_sensitivity.csv` — intensity summaries and cross-scale comparisons.
- `methods.md` — study extent, processing choices, interpretation, and limitations.

The two surfaces are correlated, but localized hotspots are scale-sensitive: Pearson correlation is **0.722**, the top-decile overlap is **64.8%**, and the 5 km peak intensity is about **6×** the 20 km peak. The mapped values represent recorded hospital locations, including closed facilities—not verified operating capacity or access.