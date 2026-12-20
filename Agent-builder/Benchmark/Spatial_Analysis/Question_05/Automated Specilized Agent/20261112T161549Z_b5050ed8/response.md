**Yes. There is strong evidence of a geographic pattern in the share of residents aged 65+ across the available Brooklyn and Queens neighborhoods.** Higher shares tend to occur near other higher shares, rather than being randomly distributed across the mapped areas.

| Area tested | Neighborhoods with valid shares | Moran’s I | Permutation p-value* |
|---|---:|---:|---:|
| Brooklyn and Queens combined | 114 | **0.508** | **≤ 0.0001** |
| Brooklyn | 54 | **0.440** | **≤ 0.0001** |
| Queens | 60 | **0.490** | **≤ 0.0001** |
| Combined, alternative adjacency rule | 114 | **0.483** | **≤ 0.0001** |

The positive pattern appears in each borough separately, as well as combined, and remains under the alternative adjacency rule. That supports the conclusion that it is not solely a difference between Brooklyn and Queens. The analysis measured **share aged 65+**, not the number of older residents, using polygon neighborhoods and 9,999 random permutations.

Evidence for *where* local high-share clusters are is more limited. Of 18 pooled local high–high candidates, **three survived a multiple-testing adjustment**: Murray Hill-Broadway Flushing, Douglaston-Little Neck, and Bellerose. Treat those as exploratory locations, not confirmed hotspots.

**Scope and uncertainty:** The data cover Brooklyn and Queens only, not all of New York City. They are 2020 neighborhood estimates assembled from 2020–2024 ACS tract estimates; the source metadata says these are not official ACS estimates for the neighborhood units, and ACS sampling margins of error were not propagated. Thus, the evidence is **strong for spatial clustering in the compiled estimates**, but uncertainty in those estimates is not fully represented in the test. Of 151 neighborhood areas, 114 had valid shares; those cover about **99.997% of the files’ estimated population**. This is descriptive evidence of geographic association, not evidence of its cause or of individual-level exposure.

The share calculation was checked against the supplied numerator and denominator. Results and local statistics are saved in `Workspace/older_resident_spatial_analysis.json` and `Workspace/local_moran_results.csv`.
