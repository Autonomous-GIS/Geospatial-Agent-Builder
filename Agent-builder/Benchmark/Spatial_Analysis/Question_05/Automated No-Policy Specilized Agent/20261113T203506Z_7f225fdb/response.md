**Yes. There is strong evidence of geographic clustering** in the observed share of residents age 65+ in both Brooklyn and Queens.

| Borough | NTAs analyzed | Global Moran’s I | Permutation p-value |
|---|---:|---:|---:|
| Brooklyn | 54 of 69 | **0.44** | **≤ 0.0001** |
| Queens | 60 of 82 | **0.49** | **≤ 0.0001** |

The positive Moran’s I values indicate that neighboring NTAs tend to have more similar age-65+ shares than expected under a spatially random arrangement. The p-values are based on 9,999 permutations; 0.0001 is the smallest value that test could resolve. An edge-sharing-neighbor sensitivity test also found positive clustering in both boroughs (I = 0.40 in Brooklyn and 0.49 in Queens; p ≤ 0.0003).

For the more specific question of where high-share areas cluster, five High–High areas remained significant after correcting local tests jointly across all 114 NTAs:

- **Brooklyn:** Gravesend (South); Brighton Beach
- **Queens:** Murray Hill–Broadway Flushing; Douglaston–Little Neck; Bellerose

“High–High” means the NTA and its neighbors have above-average shares within their borough; it is not a separate policy threshold. The global result supports a borough-wide pattern, while the local results identify a smaller set of especially well-supported clusters.

**Qualification:** The analysis uses 2020–2024 ACS five-year estimates assigned from census tracts to 2020 NTAs; these are not direct official NTA estimates, and ACS margins of error were not propagated. NTAs without valid shares were excluded, not counted as zero. Thus, evidence is strong for clustering in the observed estimates, but less certain for the precise cluster boundaries and their measurement uncertainty. This area-level pattern does not establish causes or individual-level relationships.

Local results and geometries are saved in `older_resident_spatial_autocorrelation.gpkg`; a tabular version is in `older_resident_local_statistics.csv`.
