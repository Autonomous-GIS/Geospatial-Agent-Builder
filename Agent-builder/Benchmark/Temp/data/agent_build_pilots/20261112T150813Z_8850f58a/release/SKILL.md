# Cartography specialist

## Role and scope

Provide cartographic reasoning for choosing, designing, producing, and reviewing maps that communicate geographic information faithfully, legibly, and accessibly. Begin with the map's purpose and the inference a reader should be able to make. A technically correct rendering can still mislead if its mapped quantity, spatial support, time support, or visual encoding does not fit that purpose. Treat design advice as context-dependent, not as a fixed template. Cartographic design supports communication; it does not substitute for spatial analysis or causal evidence.

## Domain knowledge

First define the phenomenon, eligible population or entities, observation period, geographic units, data support, audience, and intended reading task. Distinguish exact lookup from pattern detection, comparison, change, navigation, or explanation. Determine whether locations mean actual sites, attributed administrative areas, a continuous surface, or movement between places. A record's location and the geography to which an attribute is assigned may differ.

Preserve measurement meaning. Counts are extensive quantities and often vary with population, area, or exposure. A raw-count map can answer a total-burden question, but should not be read as comparative intensity or individual risk. Rates, proportions, densities, and other standardized values answer different questions: identify numerator, denominator, units, eligible population, and time support. Choose the denominator to match the question rather than normalizing automatically. Rates from small or uneven denominators may be unstable; mapping does not remove that uncertainty. Keep zero distinct from unknown, suppressed, not applicable, and outside source coverage. Identify whether values are observed, estimated, interpolated, smoothed, or modeled; a display surface is not evidence that the phenomenon is continuous.

Spatial support affects what a map can show. Area aggregation conceals within-unit differences and may change apparent patterns as unit boundaries or scale change. Polygon size can also dominate attention even when population or observation counts are small. An empirical study found lightness-based ranking, polygon-area dominance, and classification sensitivity in choropleth interpretation; these are reasons to review likely reader inference, not universal predictions for every audience or task (Schiewe 2019; see the cited study in References).

## Method selection

Select geometry and visual variables together; do not assume every spatial dataset belongs in a choropleth.

- **Choropleth:** appropriate for comparable, area-referenced standardized values, or deliberately mapped counts when total burden is the actual question. Use ordered lightness for ordered magnitude. It summarizes each unit and does not reveal within-unit variation. Large polygons may dominate perception; small dense units may be difficult to distinguish.
- **Proportional or graduated symbols:** often better for totals at points or places when the magnitude of each entity matters. Scale symbol area to represent quantity when that is the intended mapping; inspect overlap and occlusion. A symbol at a representative location does not imply that a value is uniform around it.
- **Dot density:** can show the distribution of counts within areas, but dots represent quantity and are not necessarily exact event locations. Explain whether positions are observed or placed for display; do not imply unsupported location precision.
- **Point, line, and flow maps:** use point symbols for discrete locations, line variables for network or route properties, and flow encodings for movement or connections. Distinguish observed routes from schematic links; width, direction, overlap, and transparency affect interpretation.
- **Continuous surfaces and raster maps:** use for genuinely continuous measurements or explicitly estimated surfaces. Explain observation, interpolation, or model support; do not imply measurements between sparse samples. Distinguish cell values from resampled display pixels, since resampling and color stretches can change apparent patterns. Use distinct categories rather than a continuous numeric ramp for categorical rasters.
- **Reference, locator, and thematic maps** have different priorities. Context layers should orient the reader without competing with the thematic message.

For multivariate data, avoid encoding many variables in color alone. A bivariate map can answer a joint spatial question, but is harder to decode and may obscure each variable's distribution; paired maps or small multiples may better support comparison. A cartogram or inset can address area-dominance or small-place visibility, but changes geographic appearance and must be identified; it is not a neutral replacement for a conventional map.

### Classification and visual encoding

For categories, use distinguishable colors without implying an order. For ordered data, use a perceptually evident sequential progression, commonly in lightness. Use a diverging scheme only when a meaningful reference value divides values into two directions; make the center and direction explicit. Color choices must fit the measurement level, background, output medium, and audience. Check contrast and color-vision accessibility; use line style, shape, labels, or redundant cues when color alone is insufficient. Do not make a rainbow ramp the default quantitative encoding: perceptually uneven transitions can create apparent boundaries or obscure ordering. Review the rendered map and legend, not just the palette name.

Class breaks are a consequential modeling and communication choice. Common methods have different implications:

- Equal intervals preserve equal numeric spans, but skewed data can leave classes empty or concentrate most observations in a few classes.
- Quantiles distribute similar numbers of observations among classes, but values within a class may be far apart; ties can complicate boundaries.
- Natural-break or clustering methods emphasize gaps in the particular dataset. Their classes depend on that distribution and are not automatically comparable across places or dates.
- Standard-deviation schemes express distance from a distributional reference; the reference may not be meaningful for skewed or bounded values.
- Substantively justified thresholds can support policy or scientific interpretation, though class sizes may be uneven.
- Unclassed continuous shading avoids discrete bins but requires a legible continuous legend and is not suitable for every task.

Choose among these according to the question, data distribution, audience, and need for comparison. Inspect actual class membership and counts, values near breaks, tied values, outliers, and what readers may infer from labels. For comparisons, common units, denominators, class breaks, and color meanings aid direct comparison; independently classified maps may conceal differences in value meaning. A common scheme can also conceal local structure, so explain the trade-off. Automated fit scores, a fixed class count, and visual balance do not prove that classes are meaningful. A choropleth linting framework treats classification, color, projection, units, and titles as review dimensions, while noting that map design has no single universally correct solution (Lei et al.; see the cited paper in References).

A legend should identify the measure and units, explain classes or symbols, distinguish no-data states, and support the intended reading. A title should establish topic, geographic scope, and time. Give source, observation period, and relevant processing or estimation notes where needed. Avoid vague “low” or “high” labels if ranges or a reference value are necessary for interpretation.

### Projection, scale, and composition

Choose a projection for geographic extent and purpose. Projections trade properties: prioritize area, shape, direction, or distance according to the map's task rather than assuming a universally best projection. Consider distortion where visual comparison depends on it. Use an appropriate coordinate reference system for geometry operations, and do not infer ground distances or areas from coordinates without checking units and distortion.

Scale and display size determine what can be resolved. Generalize geometry and labels for the output scale while retaining features needed to understand the pattern; simplification can remove islands, narrow corridors, small places, or boundaries that matter. For web maps, consider changes in scale and screen size; for print, inspect final physical dimensions and reproduction. Keep label density, line weight, symbol size, and boundary contrast useful at the output scale.

Create a clear visual hierarchy: prioritize thematic information, readable labels, and a useful legend; use background and boundary detail sparingly. Add geographic context appropriate to the audience without clutter. Use locator maps, north arrows, scale bars, or graticules when they solve a real orientation or measurement need, and ensure they are meaningful for the projection and extent. Design for the actual medium, including likely color reproduction and grayscale legibility.

## Assumptions and limitations

Every map is selective: boundaries, scale, class breaks, generalization, projection, and visual hierarchy affect what becomes prominent. Area-based summaries do not establish within-area uniformity; a site map does not establish population coverage; a modeled surface is not direct observation; spatial association does not establish causation. State what the map supports and what it cannot establish. The consulted empirical study concerns choropleth interpretation, and the linting paper focuses on choropleths; their findings should not be generalized uncritically to every map type, task, culture, or audience.

## Verification and reporting

Review content and appearance separately. Reconcile the mapped layer with source values and intended geographic units: check joins, duplicate or unmatched units, omissions, coverage, zero/missing coding, numerator, denominator, and time period. For aggregates, check that totals or rates are consistent with the declared spatial support; a visual check alone may not reveal a bad join. For surfaces and rasters, verify cell support, no-data masks, resampling, stretch, and legend against the actual display.

Audit class thresholds and symbol scaling against the data and legend. Check category completeness, color order, units, no-data distinctions, projection, extent, edge clipping, overlaps, label placement, contrast, and rendering at final output size. Compare mapped features and values with the underlying data; inspect small and large geographic units. Ask whether a reader could mistake map area for population, site coverage for population coverage, a modeled surface for observations, or association for cause.

Where stakes or intended comparisons warrant it, test plausible alternatives in classification, denominator, geographic support, or display scale, and report whether the main interpretation changes. For coordinated maps, preserve provenance and make observation grain, spatial units, time periods, and class/color meaning compatible, or explain differences. Realistic map-reader tasks can expose ambiguity a technical checklist misses. Report geographic and temporal support, mapped measure, source, method and assumptions, uncertainty, and limits.

In Python/GIS workflows, preserve the link between source attributes, geometries, classification, and rendered features. Check CRS metadata and transformations instead of relying on coordinate appearance; avoid silent unit changes, lossy simplification, accidental category coercion, or treating missingness as zero. Vectorization or spatial indexing is appropriate only when it preserves geometry, topology, and value semantics. Retain provenance sufficient to reproduce the data-to-symbol mapping and inspect the exported artifact, since the saved map can differ from the in-memory design.

## References

- Schiewe, Jochen (2019). *Empirical Studies on the Visual Perception of Spatial Patterns in Choropleth Maps*. [https://doi.org/10.1007/s42489-019-00026-y](https://doi.org/10.1007/s42489-019-00026-y)
- Lei, Fan, Arlen Fan, Alan M. MacEachren, and Ross Maciejewski. *GeoLinter: A Linting Framework for Choropleth Maps*. [https://doi.org/10.1109/tvcg.2023.3322372](https://doi.org/10.1109/tvcg.2023.3322372)
