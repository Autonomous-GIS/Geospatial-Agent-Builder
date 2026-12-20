# Centre County road-length diagnosis

## Result
The supplied inputs contain no precomputed summary tables, so this diagnosis compares the two defensible interpretations indicated by the road `county_geoid` field and the supplied county polygon. The attribute method totals **6,717.966 km** for 8,123 full road records tagged `42027`. The spatial method totals **6,694.757 km** of linework inside the Centre County polygon (8,153 records with >1 mm of clipped line). The spatial result is **-23.209 km (-0.345%) lower** than the attribute result.

## Why they disagree
The two operations use different geographic support, not merely different rounding. Tagged Centre records contribute 6,580.566 km inside the polygon, but their full geometries include another **137.400 km** beyond it. Conversely, records tagged to other counties contribute **114.191 km** inside the Centre polygon. Thus the net difference (clip minus attribute) is other-tagged in-boundary length minus tagged out-of-boundary length = -23.209 km. This is consistent with county attribution not being equivalent to clipping each line at the boundary. No duplicate/overlap removal was applied.

## Measurement and interpretation
Lengths are horizontal 2D line-record sums in NAD83 / Pennsylvania North (EPSG:2271), converted from US survey feet to metres. The CRS covers Centre County; relevant bbox candidates (21,297) were valid, nonempty LineStrings (no null/empty/invalid/unsupported geometries). A WGS84 geodesic sensitivity check gives 6,717.969 km for full tagged records and 6,694.761 km for clipped linework; its -23.208 km difference is similar. Data vintage, road eligibility, physical identity, and positional accuracy are unspecified.

Use the **clipped** estimate for road linework physically inside the supplied county polygon. Use the **attribute full-feature** estimate only when the intended statistic is the total length of complete records assigned to Centre County (or as an un-clipped inventory proxy). Neither is a deduplicated unique-road total: coincident records/divided carriageways may be counted, and neither establishes network completeness or travel distance. See `road_length_diagnosis.csv` for components and checks; rerun with `python analysis.py`.
