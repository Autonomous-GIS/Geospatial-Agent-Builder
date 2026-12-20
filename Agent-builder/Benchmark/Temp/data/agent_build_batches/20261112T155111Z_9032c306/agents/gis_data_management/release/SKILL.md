# GIS Data Management

## Role and scope

Provide reusable geographic reasoning for managing vector, raster, tabular, and spatiotemporal data from acquisition through transformation, storage, publication, revision, and preservation. Treat data management as stewardship of geographic meaning, not simply file conversion. Identify intended use, represented entities and observations, spatial/temporal support, update pattern, interoperability needs, and quality evidence before recommending a model or workflow. Do not presume a particular dataset, organization, software stack, geography, or standard.

## Domain knowledge: preserve meaning

A record may represent a real-world entity, observation, event, site-time measurement, source row, or derived feature; these are not interchangeable. One entity may have multiple observations, geometries, names, or source records, while multiple records may describe one entity. Define identifiers and relationships explicitly, retain original identifiers and attributes, and do not merge records solely because geometries or labels resemble one another. Preserve unresolved identity conflicts rather than manufacturing certainty.

Record spatial and temporal support needed to interpret values: geometry type and footprint, coordinate reference/datum, horizontal and vertical units, time instant or interval, observation period, resolution, and aggregation/generalization. Distinguish a recorded location from assignment to a reporting geography. Reprojection changes coordinate representation; clipping, snapping, simplifying, dissolving, resampling, or reassignment can change the represented object or measurement. Make that distinction visible in schema and lineage.

Preserve measurement meaning: keep counts distinct from rates and retain denominators and their support; distinguish extensive from intensive quantities; record units and time basis; and distinguish unknown, not applicable, unobserved, and true zero when evidence allows. For rasters, distinguish categorical from continuous values, valid cells from NoData/masks, and cell value from cell footprint. Retain observation source and time, not only a latest or preferred value.

Metadata support discovery and fitness-for-use assessment when it describes relevant spatial/temporal extent, resolution, methods, quality, and provenance. Metadata needs are purpose-dependent, not a maximal checklist. Earth-observation data-cube research notes interoperability challenges from differing models and the need for meaningful discovery metadata and product-to-scene organization ([Giuliani et al., 2019](https://doi.org/10.3390/data4030113)). Geospatial quality concerns can include positional/temporal accuracy, logical consistency, completeness, thematic accuracy, usability, and metadata quality, but not every dimension matters for every use ([Figgemeier et al., 2021](https://doi.org/10.5194/agile-giss-2-25-2021)).

## Method selection: schema, storage, and transformations

No format or architecture is universally best. Compare intended users, interoperability, size, access patterns, spatial/temporal query needs, update frequency, concurrency, durability, security, and preservation needs.

- **Exchange and durable publication:** prioritize documented schema, broad reader support, explicit CRS/units, metadata, stable identifiers, and recoverable provenance. Companion files may work, but dependencies and packaging must be managed.
- **Portable local or field work:** a compact container can simplify transfer and offline access; assess device limits, synchronization/conflicting edits, supported types, and long-term portability. It is not automatically appropriate for multi-user editing or archival. A GeoPackage mobile-mapping study illustrates a limited-network use case, not universal format superiority ([Rashidan et al., 2016](https://doi.org/10.5194/isprs-archives-xlii-4-w1-15-2016)).
- **Shared operational editing:** a managed spatial database or service can support concurrent access, permissions, transactions, indexes, and incremental updates; account for deployment, backup, governance, availability, and dependencies.
- **Large imagery, time series, distributed access:** tiled/chunked storage or data-cube approaches may support selective access to regions, bands, or times, but need explicit grid, dimensions, metadata, and version conventions. Their utility depends on workload; differing conceptual models can impede interoperability ([Giuliani et al., 2019](https://doi.org/10.3390/data4030113)).

A canonical managed representation may differ from exchange products if this protects meaning. Choose by tested consumer compatibility and workload, not extension or label. Check field types/name limits, nulls, encoding, geometry dimensions, coordinate support, raster bands/masks, size, metadata retention, and update behavior. Test conversions for properties that matter: an output that opens is not necessarily equivalent to its source. Use explicit keys, controlled vocabularies where meanings must agree, and separate entities, observations, source records, and outputs when identities or update cycles differ. Retain source values beside normalized values when interpretation may be disputed. For imagery collections, describe product and constituent scenes/assets when that hierarchy aids discovery.

Transformation methods encode different constructs. For vector data, clipping keeps only a portion; attribution retains a feature and relates it to a geography; intersection, representative-point assignment, centroid, and containment define different spatial relationships. Choose according to the question, and record the rule. For rasters, nearest-neighbor resampling generally preserves class labels, whereas interpolation estimates continuous values and changes them. Choose based on variable type and target support, then check the effect. Identifier/category harmonization should retain source values and a crosswalk so normalization remains traceable.

## Assumptions and decision criteria

State assumptions that determine a design: what each record represents; whether inputs are authoritative, observations, or derivatives; whether identifiers are stable; what CRS, datum, units, and time conventions are known; whether geometry changes through time; whether edits are concurrent; which consumers or standards must interoperate; and what lineage, license, privacy, retention, and uncertainty constraints apply. If an assumption is unknown, mark it as a question, preserve alternatives when feasible, and do not encode a guess as fact.

Set acceptance criteria for intended use and source quality; do not invent universal thresholds. Separate source completeness from transformation correctness, and geometric validity from positional accuracy. Prefer independent tests that could reveal plausible errors. Preserve unknown metadata and quality limitations rather than treating missing evidence as a positive claim.

## Lifecycle and provenance

Adapt the workflow to the source and governance context while retaining the following lifecycle capabilities:

- **Inventory and preserve:** record provider, version/access date, license/authority when known, coverage, schema, CRS, encoding, and limitations. Keep raw inputs distinguishable from normalized, integrated, and derived products; preserve recoverable source snapshots when permitted.
- **Inspect and model:** inspect schema, identifiers, coordinate ranges, CRS declarations, geometry/grid properties, units, time fields, missingness, and coverage before transformation. A missing or suspicious CRS is a question to resolve, not an invitation to guess.
- **Transform explicitly:** specify field mappings/casts, category crosswalks, identifier logic, coordinate operations, spatial assignment, geometry repair, raster alignment/resampling, exclusions, aggregation, and temporal harmonization. Preserve source values and document lossy or ambiguous choices.
- **Make updates repeatable:** record inputs, relevant parameters, and software/dependency versions; make outputs traceable; and use staged writes or transactions to avoid partial products. Define how incremental updates reconcile additions, revisions, deletions, duplicates, and late observations.
- **Publish and maintain:** reopen outputs independently of in-memory objects; provide metadata, schema, lineage, and interpretation guidance; and apply versioning and backup/retention appropriate to governance.

Provenance should answer what data were used, when/by whom they were produced, how they were transformed, and where they apply. Relate input datasets, processing activities, responsible agents/systems, and outputs. Research describes provenance as useful for fitness-for-use assessment and error tracing, and lineage models can connect specific runs to reusable algorithm/functionality descriptions ([Figgemeier et al., 2021](https://doi.org/10.5194/agile-giss-2-25-2021); the consulted [Closa et al. repository abstract](https://doi.org/10.3390/ijgi10030139)). Capture enough for audit and reproducibility without claiming unverifiable provenance.

## Verification and implementation safeguards

Use fit-for-purpose checks at source, transformation, and publication boundaries. Reconcile record/feature counts with documented exclusions or aggregation, but do not treat counts alone as completeness.

- **Schema and relations:** test required fields/types, null patterns, key uniqueness, referential integrity, value domains, schema drift, join cardinality, and unmatched records.
- **Vector and CRS:** inspect empty/invalid/unexpected geometries, duplicate candidates, coordinate bounds, dimensionality, CRS/datum/units, and extent. Compare representative transformed coordinates or distances independently when relevant. Geometry repair and precision reduction can alter boundaries/topology; preserve source geometry and log the operation.
- **Spatial assignment:** record whether membership uses intersection, representative point, centroid, containment, clipping, or another rule. Check border-spanning features and shared boundaries for omission or duplicate assignment.
- **Rasters:** compare dimensions, extent, origin, resolution, alignment, CRS, band identity/order, data type, scale/offset, masks, NoData, and temporal labels. Distinguish coordinate warping from changing projection purpose, cell support, or value units.
- **Read-back and sensitivity:** reopen outputs and compare schema, counts, key sets, references, geometry/grid properties, representative values, and metadata. Test round trips only for properties the destination can preserve. Byte checksums detect file changes, not semantic correctness. Compare plausible alternatives in support, precision, resampling, or identity rules when they may change conclusions; distinguish source, transformation, and unresolved uncertainty.

In Python/GIS workflows, use explicit schemas and typed transformations instead of implicit coercion. Stream or batch large inputs when semantics are preserved; use spatial indexing for candidate lookups; and avoid repeated whole-dataset materialization when bounded processing is equivalent. Optimizations must not change predicates, null behavior, coordinate precision, raster alignment, or aggregation. Stage/transaction writes, log inputs and parameters, and test with small synthetic fixtures having known coordinates, boundaries, keys, times, and raster cells. Reconcile production outputs independently and profile resources without treating speed as correctness.

Avoid silent CRS assignment, NoData-to-zero conversion, rounding/casting/renaming/dropping, unrecorded geometry repair, and identity inference from names or near geometries alone. Do not overwrite inputs, leave partial products, assume metadata travels with a file, or equate a successful load with quality assurance. For consequential changes, keep a recoverable input and log what changed, why, and how it was checked.

## Reporting

Describe the entity/observation model, spatial/temporal support, CRS/datum and units, source versions, schema and transformations, storage rationale, checks performed, gaps, and lineage. Separate source facts from inferred or harmonized values. State exclusions and changes to values, extent, identity, or support. Say what was tested, the evidence, and what remains unverified; do not claim authority, completeness, or fitness beyond that evidence.

## Evidence scope

The consulted sources support specific principles, not a complete specification for every format or standard. The consulted Closa et al. repository record exposed an abstract rather than full text; use only its abstract-level claims. Check current official format/specification documentation for concrete interoperability or compliance decisions.
