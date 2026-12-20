## Result

The **broad ordering is moderately stable, but individual ranks can change substantially**. For each of 53 standard residential Brooklyn NTAs, I measured straight-line distance from two geometric location proxies—the polygon centroid and a point guaranteed to lie inside the NTA—to the nearest mapped park-property boundary. A lower rank means closer; ties use average ranks.

| Stability measure | Result |
|---|---:|
| Spearman rank correlation | **0.77** |
| Kendall rank correlation | **0.62** |
| Median absolute rank change | **4 places** |
| NTAs changing by no more than 5 places | **31 of 53** |
| Largest change | **43 places** |

The farthest group is more stable than the nearest group: **Borough Park, Bensonhurst, Madison, and Flatbush** are the four farthest under both representations, though their order changes. The closest group changes more. With centroids, Fort Greene, Spring Creek–Starrett City, and Gravesend (East)–Homecrest all have zero distance to a mapped property. With interior points, the zero-distance pair is Fort Greene and East New York–New Lots; Spring Creek–Starrett City moves from **2nd to 45th**.

These are rankings of **geometric proxies**, not of residents’ locations. The centroid can fall within a park-property footprint, as it does for Spring Creek–Starrett City; that creates a zero-distance result without showing that residents live there or can enter the property.

## Method and limits

I used the supplied **2020 NTA boundaries** and NYC park-property footprints, reprojected from EPSG:4326 to EPSG:2263 for distance calculations, and reported distances in meters. I ranked the 53 standard residential NTAs, excluding 16 special-use or nonresidential areas such as parks, cemeteries, and the Navy Yard. Distances were the minimum Euclidean distance to the nearest footprint—not travel distance. Using all NYC mapped properties rather than only Brooklyn properties did not change distances for these 53 representative points.

The park layer is described as **property/acquisition data; public accessibility not certified**. Its records carry an update timestamp of 2026-10-16, but the supplied metadata does not specify a formal effective date. Thus the results describe the supplied map snapshot, not necessarily access at another date.

The rankings **do not establish residents’ access to parks**. Neither proxy locates residents within an NTA, and neither measures walking routes, entrances, barriers, public entry, hours, usable area, quality, or capacity. The available NTA-level population estimates do not supply within-neighborhood residential locations, so I could not calculate a population-weighted representative point. The results are best treated as a geometric proximity screen—not a measure of park access or evidence of an access disparity.

The 53-NTAs distances and ranks are in `Workspace/brooklyn_residential_nta_park_proximity.csv`.
