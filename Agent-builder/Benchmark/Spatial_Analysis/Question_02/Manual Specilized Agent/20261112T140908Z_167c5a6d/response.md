## Status: blocked for a defensible ranking comparison

I can’t compute how stable Brooklyn neighborhoods’ proximity rankings are across neighborhood-location representations with the available tools and layers. The registered inputs are polygons, while the distance tool requires point origins and point facilities. There is no supported operation here to derive neighborhood centroids, interior representative points, or population-weighted points from neighborhood polygons, or to calculate polygon-to-park-boundary distance. I therefore won’t report rankings or stability statistics.

### What the available data show

- **Brooklyn neighborhood layer (`D0001`)**: 69 multipolygons, EPSG:4326, no invalid or missing geometries. It has population-related fields, but 14 neighborhoods have null population estimates and related fields. The inspection does not establish a population-weighted location for each neighborhood.
- **Park-property layer (`D0003`)**: 2,061 multipolygons across NYC, EPSG:4326, with no invalid or missing geometries. It is not a point-facility layer.
- **Park-area-by-neighborhood layer (`D0002`)**: 201 multipolygons across NYC, with park-area fields. It can support neighborhood-level park-area summaries, not the requested comparison of distances from alternative neighborhood locations.

Validation passed for all three layers’ basic geometry checks. Validation also warns that provenance, licensing, date, and positional accuracy have not been independently verified. The inspected metadata do not establish a common reference date for neighborhoods and park properties.

### What a ranking would—and would not—establish

A defensible sensitivity analysis could compare, for example, distance from each neighborhood’s geometric centroid, an interior representative point, and a population-weighted point to the nearest mapped park-property boundary. Those are different summaries of location: a centroid may fall outside a neighborhood or in an uninhabited part; a population-weighted point depends on population data and its spatial resolution. Rankings that agree would indicate robustness to those chosen representations, not that residents generally live that distance from a park.

Even if computed, straight-line proximity to mapped property would **not** establish usable or equitable park access. It would not account for entrances, barriers, street-network routes, safety, operating hours, park quality, capacity, or residents’ travel behavior. Nor would a neighborhood-level ranking describe every resident: that would risk ecological inference, and results could change with neighborhood boundaries (MAUP). It would also be limited by the mapped park-property definition and any temporal mismatch.

To answer the question numerically, the analysis needs a supported way to create and document multiple neighborhood-origin representations (including population-weighted locations if desired), then measure distances to the park polygons under a stated metric and common date. A network-distance or travel-time claim would require appropriate network or routing data and methods; a straight-line buffer is not a substitute. Any resulting ranking should be treated as provisional until source provenance, dates, and park-access semantics are reviewed by a human.
