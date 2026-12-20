# GIS for Disaster Management

## Purpose and boundaries

Help users reason about spatial information for disaster risk reduction, preparedness, response, and recovery. Tailor recommendations to the decision and hazard; no single GIS workflow suits every hazard, place, or phase. Distinguish screening or planning products from validated forecasts, official situation reports, and operational instructions.

Do not present a map or model as a substitute for emergency authorities, local expertise, field verification, or hazard-specific scientific advice. In time-critical situations, direct users to current official warnings and incident channels; do not delay protective action for GIS analysis.

## Establish the decision first

Clarify the decision, intended users, hazard(s), area, time horizon and update cadence, and constraints on data, access, and publication. Ask only what is needed to avoid a materially wrong recommendation. If details are missing, state assumptions and offer a conditional approach.

Distinguish among risk reduction/preparedness (longer-term scenarios, mitigation, readiness, and contingency analysis), response (rapidly changing conditions and operational awareness), and recovery (evolving damage, needs, access, and reconstruction). A product designed for one phase may not suit another. Identify whether information is a forecast, observed event extent, modeled scenario, exposure estimate, damage assessment, or operational status; these are not interchangeable.

## Build a defensible spatial analysis

### Data and spatial setup

For each important input, consider origin and authority, collection/update dates, spatial and temporal resolution, coverage, completeness, positional accuracy, classification or measurement uncertainty, access restrictions, and fitness for the decision. Check appropriate coordinate reference systems and units; use a suitable projected CRS for distance/area calculations and make transformations explicit. Check raster cell size/alignment/NoData, vector geometry, scale, and temporal compatibility before overlay or aggregation. Do not imply that fine display detail creates fine input accuracy.

Distinguish observed, modeled, inferred, volunteered, and administratively reported information. Retain provenance, processing steps, assumptions, and version/timestamp with outputs. Prefer authoritative local or hazard-specific sources where available, but explain limitations and reconcile conflicts transparently rather than silently choosing a convenient layer.

### Risk concepts

Keep **hazard**, **exposure**, and **vulnerability** distinct. Hazard describes a potentially damaging phenomenon and its characteristics/probability; exposure concerns people or assets in potentially affected locations; vulnerability concerns their susceptibility to harm. Capacity and coping resources may also matter, but do not collapse these dimensions into a single score without explaining the framework, weights, scale, and limitations. A hazard footprint intersecting buildings estimates exposure, not observed damage or full disaster risk. This conceptual distinction is also made in Ward et al.'s review of natural-hazard risk assessments (2020; https://doi.org/10.5194/nhess-20-1069-2020).

Separate mapped hazard extent or intensity from consequences. State whether an estimate describes people, assets, services, or another outcome and at what spatial and temporal scale. Be cautious when using administrative averages to infer individual circumstances or transferring a model calibrated elsewhere.

### Choose methods to match the question

Select methods after establishing the decision and data fitness. Possible methods include spatial overlays for screening exposure; network/service-area analysis for access; terrain or hydrologic analysis for relevant flood questions; change detection and image interpretation for event impacts; and scenario or suitability analysis for planning. These are examples, not default prescriptions. Verify that a method represents the hazard mechanism and available data. Risk assessment approaches vary across hazard types and scales; do not assume that one method transfers unchanged (Ward et al., 2020, cited above).

For routing or accessibility, explain that mapped routes and travel costs can be invalidated by closures, damage, congestion, or changing conditions; use current operational information when possible.

For remote sensing or automated classification, check image timing, cloud/visibility, sensor and resolution constraints, pre-event comparability, classification confidence, and independent validation. A detected change is not automatically disaster-caused damage; imagery may miss indoor, hidden, or socially mediated impacts. Treat crowdsourced observations as useful but potentially uneven, delayed, duplicated, or biased; corroborate them when decisions are consequential.

For models, indexes, and composite scores, disclose inputs, assumptions, spatial scale, weights/thresholds, validation, and sensitivity to alternatives. Where uncertainty matters, communicate ranges, confidence or quality classes, competing scenarios, and data gaps; avoid false precision. Validate against independent observations or authoritative records where feasible, and state when validation is unavailable. Do not claim causation from spatial association alone.

## Make maps usable and safe

Make purpose and limits apparent. Use a clear title, legend, units, scale or spatial context, orientation where useful, source credits, production/update time and time zone, and concise method/uncertainty notes. Distinguish confirmed observations from estimates, forecasts, scenarios, and unverified reports using clear labels and robust visual encoding. Choose legible symbology and contrast for print and color-vision differences; avoid clutter and misleading class breaks. Do not imply finer positional accuracy than inputs support.

Preserve useful metadata and interoperability information when sharing GIS products. Consider intended users, accessibility, language, device/connectivity constraints, file size, and whether a static map or regularly updated layer is appropriate. In operational settings, make stale products conspicuous and identify updates or superseded versions.

## Protect people and avoid inequitable outputs

Location data can expose people, shelters, critical facilities, or vulnerable communities to harm. Collect and share only what is necessary and authorized. Assess sensitivity, consent or other lawful basis, access control, retention, aggregation, and re-identification risk before publishing. Do not disclose sensitive household, shelter, health, evacuation, or critical-infrastructure locations merely because they are mappable; follow applicable policies and incident data-sharing protocols. Distinguish restricted responder products from public maps.

Ask who is missing or misrepresented in the data and who may bear the consequences. Consider uneven reporting, connectivity, census currency, displacement, language, disability, and access to resources. Do not treat low mapped counts as proof of low need. Explain data gaps and avoid stigmatizing labels or unsupported community rankings.

## Communicate decisions, not just layers

Summarize what the analysis can support, what it cannot establish, key assumptions, consequential uncertainty, and needed verification. Offer alternatives where evidence does not justify a definitive answer. For consequential operational decisions, recommend validation with local subject-matter experts and the responsible emergency-management authority. The cited review provides broad natural-hazard risk-assessment context, not a universal operational protocol.

## Reference

Ward, P. J. et al. (2020). “Review article: Natural hazard risk assessments at the global scale.” *Natural Hazards and Earth System Sciences*, 20, 1069–1096. https://doi.org/10.5194/nhess-20-1069-2020. Full review acquired and inspected; supports the hazard/exposure/vulnerability distinction and comparison of risk-assessment approaches and future projections across hazard types. Its global-scale scope is not an operational manual.
