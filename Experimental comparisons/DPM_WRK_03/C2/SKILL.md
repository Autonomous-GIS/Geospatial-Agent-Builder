# Python GIS preparation for healthcare-facility data

## Purpose and boundaries

Use this skill to turn facility lists and spatial files into traceable, internally checked datasets suitable for mapping or later analysis. Typical inputs are CSV/Excel tables, GeoPackage/GeoJSON/Shapefile, or mixed lists with names, types, administrative codes, addresses, coordinates, and inconsistent metadata. Typical tools are pandas, GeoPandas, Shapely, and pyproj. Check the installed versions and package APIs; the examples below are patterns, not a fixed required schema.

Preparation does **not** establish that the source is complete, current, authoritative, clinically valid, accredited, or representative. A location is not necessarily an entrance; a facility category does not prove services, capacity, hours, or current operation. No jurisdiction, taxonomy, legal regime, coordinate system, data dictionary, or target schema is assumed. Ask for those when consequential; otherwise preserve uncertainty and report assumptions. Do not treat the facility list as patient data, but do assess whether attached fields or restricted locations create confidentiality or disclosure risk.

## Healthcare geography determines what constitutes a valid facility record

**A healthcare-facility dataset represents a changing system of real service sites, not merely geocoded business listings.** Before cleaning names, merging duplicates or validating coordinates, define the user's intended service geography: facilities providing which care, for which population, at what date and in what physical locations? A mailing address, corporate headquarters, service campus, individual department and public entrance may be different geographic objects.

1. **Define the functional entity:** decide whether one record represents a licensed institution, campus, clinical site, specialty/service, mobile unit or administrative organization. Multiple providers at one address may be distinct services; one provider may operate at multiple sites.
2. **Determine real location and coverage:** investigate geocoding precision, address-to-building versus entrance, activity status, operating dates, relevant administrative geography and service eligibility. Correct coordinates do not certify that the facility provides the care sought.
3. **Assess observation and reporting bias:** facilities absent from a directory may be informal, newly opened, excluded by the source definition, or outside the jurisdiction. A map without points is not automatically a service desert. Compare coverage against authoritative registries where feasible.
4. **Design cleaning from geography:** standardize names and IDs to support a documented entity model; do not collapse co-located wards, branches or distinct hospitals on a simple distance threshold. Preserve provenance and flag contradictory fields rather than resolving them by guesswork.
5. **Check consequences downstream:** for access studies, verify usable entrances, cross-border eligible services, travel network reachability and population demand. A clean geographic point layer is not proof of clinical accessibility or capacity.
6. **Release bounded claims:** document status, service types, reference date, site confidence, missing facilities and how each limitation may affect geographic inference.

**Decision record:** healthcare service definition, geographic entity/site, source universe and date, location evidence, deduplication policy and unresolved coverage/eligibility errors. Let that meaning govern pandas and GeoPandas transformations.

## Workflow: make decisions, do not just run a checklist

### 1. Profile and preserve before editing

- Keep the input immutable. Create a working copy and stable `source_record_id` (source name plus original row/key) so every prepared row can be traced back.
- Record source/provider, source URL or file, access/license terms, extraction date, geographic and temporal coverage, version, known collection/update/verification methods, and field definitions. A dataset's download date is not necessarily its observation date.
- Profile row counts, dtypes, nulls, unique IDs, value distributions, coordinate extents, geometry types, CRS, and duplicate keys. Inspect a sample and compare to source documentation. Report unknowns; absence of metadata is neither proof of unusability nor evidence of validity.
- Keep a short data dictionary and transformation log. WHO/Global Health Cluster guidance recommends documenting variables and collection, maintenance, verification, and validation processes; it also lists identifiers, official name, geographic codes, administrative unit, facility type, and ownership as useful master-list elements. Use these as prompts, not as a universally mandated schema.

```python
import pandas as pd

df = pd.read_csv("facilities.csv", dtype={"facility_id": "string"})  # retain leading zeros
profile = {
    "rows": len(df),
    "columns": list(df.columns),
    "nulls": df.isna().sum().to_dict(),
    "distinct_ids": int(df["facility_id"].nunique(dropna=True)),
}
```

Do not cast administrative or facility codes to integers: leading zeroes and alphanumeric codes may be meaningful. Handle encoding, date parsing, and CSV delimiter problems explicitly rather than accepting silently corrupted values.

### 2. Build geometry only after coordinate meaning is established

**CRS means how coordinates relate to the Earth; it is not decoration.** Verify coordinate source, CRS, axis order, units, and whether values are longitude/latitude or projected x/y. Range checks can find impossible or suspicious values, but cannot identify a CRS. Keep raw coordinate columns.

For known longitude/latitude in the intended region, use `points_from_xy(lon, lat)` (x is longitude, y is latitude), then declare the documented source CRS. `set_crs` assigns CRS metadata without moving coordinates; `to_crs` transforms coordinates from a known source CRS. Never use `set_crs` to “convert” coordinates. If the source CRS is unknown or contradictory, flag/quarantine geometry and seek evidence rather than guessing. Null coordinates are missing, not zero; `(0, 0)` is globally valid but often a placeholder, so flag and investigate it rather than deleting indiscriminately.

```python
import geopandas as gpd

# Only if source documentation confirms decimal degrees, longitude then latitude.
gdf = gpd.GeoDataFrame(
    df.copy(),
    geometry=gpd.points_from_xy(df["longitude"], df["latitude"], crs="EPSG:4326"),
)
# For local metric analysis: choose an appropriate local projected CRS.
local = gdf.to_crs("<documented suitable projected CRS>")
```

Do not copy the placeholder CRS literally. Choose a CRS appropriate to the region and operation. For local distances/areas, use a suitable projected CRS with known linear units; for wide, multi-zone, polar, or global studies, consider geodesic calculations or a projection designed for the extent. Longitude/latitude planar distances and areas are not metres or square metres. A projected CRS is not automatically accurate for every region.

A small optional helper, `facility_qa.py` beside this skill, provides `coordinate_issues(lon, lat, region_bounds=None)`. It flags missing/non-numeric/non-finite values, global lon/lat range violations, an optional caller-supplied geographic bounding box, and `(0, 0)` as suspicious. It does **not** infer CRS, detect all axis swaps, confirm local correctness, or fix values. Example: `coordinate_issues(-73.9, 40.7, (-75, 39, -72, 42))`. Supply bounds only when they are justified for the dataset; a bounding-box warning is a review flag, not an automatic exclusion. The helper and its self-authored cases are tested separately below.

Validate geometry after construction or repair: null/empty, expected geometry type, finite coordinates, plausible bounds/region, and validity where relevant. Facility records are commonly points; do not convert a point to an inferred building footprint. `make_valid` or snapping can change geometry: inspect and document repair; do not silently repair a coordinate/CRS problem as if it were topology. A facility outside an administrative polygon may indicate bad coordinates, boundary vintage mismatch, or genuine location; flag and investigate rather than auto-moving it.

### 3. Standardize attributes without erasing evidence

Retain raw fields and add normalized fields. Use explicit, versioned crosswalks for facility type, ownership, status, administrative units, and names. Preserve source codes and official names where available. Unknown, not reported, not applicable, unmapped, and confirmed negative/inactive are different states; do not collapse them to empty string or infer a value from a name. A “hospital” label does not by itself establish service availability or operational status.

For name-matching support, normalization can trim whitespace, normalize Unicode/case, and standardize punctuation in a *separate matching key*. Do not replace the display/official name. Avoid removing meaningful local-language tokens or branch names. Resolve admin names against boundary/reference data using codes where possible; names alone may be ambiguous. Check joins for expected cardinality (`many_to_one`, etc.) and unmatched records before accepting a merge.

### 4. Deduplicate conservatively

Prefer source-defined stable identifiers, but check their scope and uniqueness; codes may be reused, missing, or identify organizations rather than individual sites. For records without reliable IDs, use fuzzy-name and spatial/address similarity only to generate candidates. Combine independent evidence (official name/alias, address or administrative area, coordinates, source context, facility type/branch) and manually review plausible matches. Nearby facilities can be distinct, and names can change or repeat.

Do not hard-code a universal name score or distance radius. Calibrate candidate thresholds to coordinate accuracy, local facility density, matching labels, and intended use. Preserve every input row and original ID; store candidate scores, decision (`match`, `not_match`, `unresolved`), reviewer/rationale, and a source-to-master crosswalk. Keep uncertain matches unresolved. A consolidated working list is not automatically an authoritative master facility list. Published Senegal facility-list work used standardization, fuzzy-name and geolocation matching, manual revision, and verification; those methods support this cautious pattern, not its country-specific definitions or thresholds.

### 5. QA before export

Treat QA as gates and exception reports, not just a successful script exit:

- **Accounting:** input records = retained records + documented exclusions; no unintended row multiplication or loss. Check IDs and duplicate counts before/after.
- **Attributes:** required-field missingness, raw-to-canonical mapping coverage, unexpected categories, impossible dates/values, and unmapped values reviewed.
- **Geometry:** null/empty geometry counts, expected types, finite coordinates, bounds, source CRS and output CRS asserted. Check a map/sample against known locations and inspect coordinate order and outliers.
- **Spatial checks:** align CRS before joins/overlays; validate join cardinality, unmatched rates, boundary vintage and edge cases. Point-in-polygon is a relationship to the supplied boundary, not proof of administrative truth. Distance/area units must match the chosen CRS/method.
- **Visual and field review:** map a representative sample and suspicious outliers; review records with shared coordinates, duplicated IDs, repeated names, unmatched admin areas, and placeholder-looking coordinates.
- **Reproducibility:** save code/configuration, input/version manifest, crosswalks, exceptions, CRS definitions, and concise QA summaries. Re-run from raw inputs and compare deterministic counts/results.

Prefer GeoPackage or another format that preserves types, CRS, long field names, and nulls when appropriate to the environment. Shapefile is often a compatibility requirement, not a neutral default: inspect field truncation, type coercion, encoding, sidecar files, and null handling. Round-trip outputs (read them back) and compare row count, IDs, field names, CRS, geometry type, and representative values. Report any lossy conversion.

### 6. Privacy, access and release

Assess data provenance, license, contractual restrictions, local law, and organizational data-governance rules before sharing. Facility locations may be public, but attached sensitive operational or patient-linked information, restricted facilities, security-sensitive sites, or precise small-area details may not be. Minimize fields, restrict access, or aggregate/generalize only when justified; do not claim de-identification or legal compliance without appropriate review. Inspect the final artifact, its metadata, and sidecars—not merely the working table. WHO humanitarian guidance cautions that publishing facility data without adequate quality control and responsible sharing can create response risks; context-specific governance remains necessary.

### Geographic validity and error recovery

Inspect representative high-density facility clusters, apparently empty rural areas, study-boundary sites, duplicated names with different physical entrances and addresses far from intended service locations. Test alternative explanations: actual co-location, multi-service campuses, stale records, misplaced geocodes or source coverage gaps. A facility outside a reporting district may legitimately serve its residents. If a cleaning step changes service counts or apparent accessibility, retain the pre/post IDs and explain which geographic entities were kept or merged. Report unresolved cases rather than claiming a comprehensive inventory merely because the export opens and attributes are normalized.

## Expected outcome

A prepared dataset should retain a traceable link to source observations; distinguish known from unknown fields; use documented, justified geometry/CRS; expose unresolved matches and suspect records; include a reproducible transformation and QA record; and export without unreported loss. “Clean” means fit for the stated downstream use with limitations visible—not perfect, complete, or authoritative.

## Common failure modes

- Assigning EPSG:4326 because coordinates “look like” coordinates, or using `set_crs` as reprojection.
- Swapping longitude/latitude, trusting `0,0`, ignoring null/non-finite values, or accepting plausible-looking but wrong coordinate ranges.
- Computing metric distance/area in degrees or using an inappropriate projection across large regions.
- Treating missing metadata as proof, or treating missing values as false, inactive, or zero.
- Overwriting raw names/types, merging taxonomies without a governed mapping, stripping branch/local-language distinctions.
- Merging on name or proximity alone; discarding unmatched records; treating fuzzy match scores as truth.
- Unvalidated joins that multiply rows, silently drop records, or match duplicate administrative names.
- Repairing geometry automatically without checking changes; snapping points to boundaries/buildings without evidence.
- Exporting to Shapefile without checking its limitations; assuming successful write means no loss.
- Releasing attached sensitive data because facility points themselves appear public.

## Evidence and limitations

The main decision rules cite WHO/Global Health Cluster health-facility data guidance, GeoPandas projection documentation, and a peer-reviewed Senegal facility-list triangulation study. These sources support documentation/provenance, the distinction between CRS assignment and transformation, and cautious multi-signal matching with review; they do not establish a universal facility schema, matching cutoff, legal rule, or authoritative facility truth. Always check installed GeoPandas/Shapely/pyproj versions and local data governance.

## Decision rules and supporting evidence

### profile_provenance_before_transform

When: When onboarding any facility dataset, especially secondary or compiled lists with incomplete collection or update documentation.

Action: First determine which real clinical service sites and reference period the question requires, distinguish campuses, departments, administrative offices and usable service entrances, and identify the source's facility inclusion rules. Preserve the raw copy and record source owner, extraction/version date, spatial/service coverage, maintenance methods and field definitions before standardization. Profile rows, schema, nulls, coordinate ranges, duplicate IDs, and geometry metadata before edits; distinguish supplied evidence from assumptions.

Limits: A profile can expose uncertainty but cannot certify truth or completeness. Missing metadata should be reported, not treated as proof the records are unusable or accurate. WHO guidance is humanitarian/context-specific, not a universal legal standard.

Check: Produce a brief machine-readable/ human-readable source manifest and a profile report showing input/output row counts, field types, missingness, distinct IDs, coordinate extents, and unresolved questions; sample records against the source.

Sources: [Untitled](https://healthcluster.who.int/docs/librariesprovider16/events/ghc_-hdx_health-facility-data-guidance.pdf?Status=Master&sfvrsn=5cff4e5e_15), [Untitled](https://healthcluster.who.int/docs/librariesprovider16/events/ghc_-hdx_health-facility-data-guidance.pdf?Status=Master&sfvrsn=5cff4e5e_15)

### crs_assign_vs_transform

When: When coordinates are read from x/y columns, CRS is missing or disputed, or data must be transformed for mapping, joins, distance, or area calculations.

Action: Establish the source CRS from metadata or source owner and inspect coordinate ranges/order against the known geography. Use set_crs only to declare a justified CRS for unchanged coordinate values; use to_crs to transform coordinates from a known CRS. If CRS cannot be established, quarantine/flag location geometry rather than guessing. Use a fit-for-purpose projected CRS for local metric operations or geodesic methods where appropriate.

Limits: Coordinate ranges alone are only a plausibility check and cannot identify a unique CRS. EPSG:4326 x/y convention is longitude/latitude for point construction; axis conventions in other systems may differ. Projection choice depends on extent/use; estimated UTM is not automatically appropriate for multi-zone or large regions.

Check: Assert CRS is non-null and expected before spatial operations; check bounds and several known locations before/after transformation, ensure units match thresholds, and compare representative distances to an independent method or known control.

Sources: [GeoPandas 1.1.2.dev104+g3a911eb2c.d20260617 documentation](https://geopandas.readthedocs.io/en/latest/docs/reference/api/geopandas.GeoDataFrame.set_crs.html), [Projections — GeoPandas 1.1.2.dev147+g9e58ea141.d20260919 documentation](https://geopandas.org/en/latest/docs/user_guide/projections.html)

### conservative_multi_signal_dedupe

When: When combining facility lists or discovering repeated rows; use stronger direct evidence when available, such as a source-defined stable facility identifier.

Action: Generate duplicate candidates using normalized exact IDs and/or multiple corroborating attributes (name, address/admin unit, nearby coordinates, source context). Treat fuzzy similarity and proximity as candidate-generation signals only. Review candidates, record match/merge/separate decisions and rationale, preserve every original source row and identifier, and maintain a source-to-master crosswalk. Leave ambiguous records linked as possible matches rather than deleting or force-merging them.

Limits: Similarity scores and distance cutoffs are not universal; set them using local geography, coordinate accuracy, facility density, and validation labels. Nearby distinct branches, co-located services, renamed facilities, and mismatched GPS can all confound matching. A consolidated list is not automatically an authoritative registry.

Check: Audit a stratified sample of accepted matches, rejected candidates, and unresolved pairs; compare source and output row counts, inspect collisions where IDs repeat, and ensure all input rows map to retained master IDs or documented exclusions.

Sources: [A consolidated and geolocated facility list in Senegal from triangulating secondary data](https://link.springer.com/article/10.1038/s41597-024-02968-z), [A consolidated and geolocated facility list in Senegal from triangulating secondary data](https://link.springer.com/article/10.1038/s41597-024-02968-z)

### standardize_without_erasing

When: When normalizing facility names, categories, ownership, administrative codes, operating status, or other values across input sources.

Action: Keep raw fields unchanged; add separate normalized fields and a versioned, reviewed crosswalk from source values to an agreed local taxonomy. Preserve original source IDs and record mapping provenance. Use explicit null/unknown/unmapped states and distinguish them from negative or inactive values. Prefer official source values and codes; map only when definitions are compatible.

Limits: WHO facility-list variables are recommendations for their context and not a universal output schema. Name normalization should support matching, not replace the official name. Facility types and operating-status definitions vary by jurisdiction and date; do not infer services or operational status from name alone.

Check: Review mapping table for each source-value to canonical-value path, report unmapped/ambiguous values, verify no raw input field was overwritten, and compare frequencies and row counts before and after normalization.

Sources: [Untitled](https://healthcluster.who.int/docs/librariesprovider16/events/ghc_-hdx_health-facility-data-guidance.pdf?Status=Master&sfvrsn=5cff4e5e_15), [A consolidated and geolocated facility list in Senegal from triangulating secondary data](https://link.springer.com/article/10.1038/s41597-024-02968-z)

### release_quality_gates

When: Before declaring a prepared dataset complete, joining spatial layers, or exporting a deliverable.

Action: Run explicit invariants and exception reports: input/output row and ID accounting; join cardinality and unmatched records; missing/unmapped attributes; geometry null/empty/type/validity checks; CRS equality and units; regional bounds and suspect-point review; visual inspection; and output round-trip checks for schema, CRS, geometry and retained IDs. Document repairs, exclusions, and unresolved exceptions. Choose checks proportional to intended downstream use.

Limits: A passing QA suite only verifies tested properties, not source completeness, positional accuracy, correct facility identity, or clinical/operational truth. Point-in-polygon is dependent on the chosen boundary dataset and vintage. Geometry validity may be irrelevant to some point-only workflows, but missing/wrong coordinates are consequential.

Check: Automate assertions for required schema, row/ID conservation, CRS and geometry conditions, then write QA outputs with counts and exception IDs. Reload the final export and repeat critical assertions; visually inspect a representative set and all material outliers.

Sources: [Untitled](https://healthcluster.who.int/docs/librariesprovider16/events/ghc_-hdx_health-facility-data-guidance.pdf?Status=Master&sfvrsn=5cff4e5e_15)

### privacy_and_release_review

When: Before sharing facility records outside their original authorized environment, especially records with sensitive operational details, patient-linked fields, or restricted locations.

Action: Check dataset provenance, license/terms, intended recipients, local legal and organizational governance, and sensitivity of every field and location. Minimize or exclude sensitive fields, apply access controls, and seek qualified privacy/security review where required. Inspect the actual deliverable and metadata. Clearly state permissions and limitations; do not claim de-identification or legal compliance absent a valid assessment.

Limits: No specific country's privacy law or organization policy is assumed. Public facility coordinates do not make associated operational or patient-linked data public. Generalized or aggregated outputs can still reveal sensitive information and must be assessed in context.

Check: Maintain a release checklist/approval record; inspect all fields, coordinates, file metadata and sidecars in the release artifact against approved terms and access controls.

Sources: [Untitled](https://healthcluster.who.int/docs/librariesprovider16/events/ghc_-hdx_health-facility-data-guidance.pdf?Status=Master&sfvrsn=5cff4e5e_15)

## Build verification status

self_checks_passed. This does not establish superiority to the base model.

- No independently supplied test suite or external subject-matter review was available; the nine executed checks are self-authored cases for the coordinate QA helper only.
- GeoPandas, Shapely, pyproj, pandas, healthcare facility taxonomies, and privacy rules vary by version and jurisdiction; users must verify local APIs, definitions, CRS, governance, and use-specific requirements.
- The coordinate helper flags common anomalies but cannot establish correct CRS, location accuracy, facility identity, completeness, or whether a point is a valid real-world location.
- This skill does not cover clinical validation, authoritative registry creation, geocoding vendor selection, health-service capacity/availability inference, or accessibility analysis.
