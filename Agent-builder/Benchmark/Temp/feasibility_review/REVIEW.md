# Benchmark question and input feasibility review

Review date: 2026-11-12. Scope: all 50 questions across ten specialties in `Agent-builder/Benchmark`.

**21 questions were revised in place; 29 were retained.** All 164 supplied input-file instances (64 distinct file contents) were readable and remain byte-for-byte unchanged. No benchmark task was solved, no reference answers or rankings were generated, and no specialized agent or paid model call was run.

The question folders are the controlling evidence. Preparation code was consulted only to understand provenance and agent code only to inspect capabilities. Hidden fixture-generation details were not copied into questions or treated as evidence a solver would possess. The review records belong outside the agent task inputs.

## How to interpret the findings

“Supported” means that a scientifically defensible response is possible **within the question’s stated scope**, including a supported finding that particular inference is unavailable. It does not mean the input is a complete authoritative representation of the real world. The revised questions do not require exact impacts, certified access, causal identification, or independently validated models where the supplied evidence cannot establish those claims.

Questions were retained when their existing wording already permits a qualified answer. For example, a request for a geographic summary does not necessarily require a citywide polygon map, and a request for a defensible assessment does not require discovering a unique undocumented software error. Missing inputs were not used as a reason to turn every original question into a different task.

Each prompt was checked against the five requested criteria:

- **Moderate difficulty:** require a substantive geographic comparison, suitability judgment, synthesis, diagnostic assessment, or validation argument. Hydrology tasks that demanded unsupported basin processing were narrowed to meaningful hydrologic assessment rather than arbitrary complexity. Difficulty is an editorial judgment, not measured agent performance.
- **No prescribed solution:** describe the target, study scope and interpretation requirements without naming a required analytical algorithm or giving a workflow. Existing method names that identify supplied products or alternative scenario inputs do not prescribe the method of solving the question.
- **Geographic reasoning:** retain location, extent, geographic units, scale, distribution, spatial support or coverage as a central part of the task.
- **Independent evaluation:** use only supplied task inputs to support required conclusions. Do not require private generator code, unstated catchment identities, hidden model specifications or processing logs. A documented limit is assessable; an invented definitive answer is not.
- **Agent compatibility:** check specialty responsibilities and inspect the actual tool catalogs. Domain fit is preserved. **Current-code execution has unresolved blockers**, documented below; wording changes alone do not certify this criterion at runtime.

## Important data findings

- **Parks:** footprints and precomputed areas explicitly represent property/acquisition records. Public access, entrances, opening hours and travel routes are not supplied. Cartographic coverage and geometric proximity are possible; certified park access is not.
- **Facilities:** the Brooklyn CSV contains 10,030 unique facility IDs, but facility, building, parcel and coordinate identities are different counting units. There are 1,564 records with a zero building identifier, 186 missing neighborhood codes and six non-null codes outside the supplied NTA keys. A single verified count of physical sites is not supplied.
- **Schools:** Brooklyn has 600 school records and Queens 408. Some points are co-located; these are not automatically erroneous duplicates or independent physical buildings. Seats, enrollment, attendance boundaries and travel conditions are absent.
- **Floods:** the reconstructed Ida footprint covers a small Lancaster reach, not a countywide catalog of confirmed damage. The regulatory hazard file has 42 invalid geometries among 3,066 features and contains no property-level event observations. A one-row exposure draft does not establish its generating workflow.
- **Hydrology:** the DEM has 25,980,942 cells; the current agent permits 800,000. Its required vertical-units sidecar is absent. The regional reference file mixes four HUC8 and 47 HUC12 units, rather than supplying a verified watershed to the gauge. The storm task did not identify a catchment; its revision names one uniquely present HUC12 unit. Gauge data cover 122 days, not an annual or long-term flow record.
- **Public health:** 2,231 PLACES tract IDs match the supplied SVI keys, but this does not independently verify geographic-vintage equivalence. Polygon coverage is limited to Brooklyn, Bronx and Queens; matched asthma estimates are present in 776, 347 and 684 polygons respectively. PLACES release/definition and SVI ranking-universe/vintage sidecars are absent. Overall SVI ranks include missing values and component columns contain negative missing-value codes. Modeled adult prevalence is not observed cases.
- **PM2.5:** 87 distinct monitors and 163 target points support screening modeling. Environmental validation has 69 training and 18 disjoint withheld sites, all 18 on valid cells of the supplied raster. This establishes usable pairs, not spatially independent validation or prediction skill. The separate 15-row modeling validation CSV omits model specification and split documentation.
- **Housing and web products:** housing layers explicitly describe hypothetical allocations, not approved policy or capacity. The web diagnostic supplies static snapshots, not the original running service. Most web tasks supply layers rather than an existing application.

## Agent implementation gaps that remain

These are limitations of the existing programs and packaging, not claims that the revised geographic questions lack a defensible human/GIS answer. Agent source files and input files were not changed. No missing metadata were invented, and no guards were bypassed. A fully executable benchmark still needs these issues addressed or explicitly excluded from its acceptance scope.

| Specialty / affected tasks | Inspected limitation | Consequence |
| --- | --- | --- |
| Public Health, Questions 01–05 | `load_cdc_places` and `load_svi` require release/type/vintage/definition sidecars absent from these packages. Mapping and statistics accept `health_rates` artifacts produced through a separate disclosure-screened observed-rate pipeline; there is no implemented general PLACES prevalence ranking/comparison artifact path. | Do not claim the existing program can execute the modeled-prevalence questions unchanged. Adding invented case counts or fabricated authorization would be scientifically wrong. |
| Disaster Management, exposure tasks 01–04 | `estimate_hazard_exposure` requires hazard `event_status`, `issued_at` and `valid_at`; the footprint packages lack these sidecars. | Numerical exposure-tool calls will stop until real documented provenance is packaged. Rewording a question does not supply issue/valid timestamps. The fifth task can be an evidence/quality assessment without overlaying invalid hazard geometry. |
| Hydrology, original terrain requirements 01/03 and optional terrain in 04 | `profile_raster`/terrain tools enforce the 800,000-cell budget; DEM processing also requires declared vertical units. Other tools expose limited reference-table values and geometry comparison. | Revised 01/03 no longer require DEM delineation. An executable numerical runoff or detailed reference-unit comparison may still need a supported reference-attribute adapter. Never treat all nested regional polygons as a single basin. |
| Urban Planning, scenario comparison tasks | `compare_planning_scenarios` and `assess_distributional_impacts` require internal `capacity_scenario` artifacts, not the supplied hypothetical-allocation files. | Domain fit is appropriate, but direct allocation comparison needs an adapter or independent supported tabular analysis; fake parcel capacity is not a valid workaround. |
| Cartography, borough subset/comparison briefs | The backend supports profiling and normalization but does not expose a general attribute join/filter or a multipage document compositor. | Precomputed fields support the map concepts. Borough filtering and a single assembled two-page deliverable are not certified through the current tool API; separate page exports are different from a multipage compositor. |
| Data Management, preparation/site-accounting tasks | Existing transforms cover staging, explicit schema mapping, format conversion and reprojection, not arbitrary coordinate-table conversion or entity resolution. | A documented tabular result with unresolved records is feasible. Do not promise a fully reconciled spatial physical-site register through these adapters. |
| Environmental Science, surface comparison/diagnostic tasks | Monitor-surface pairing is implemented, but there is no general dedicated pixelwise raster comparison tool; the change tool is designed for comparable multiband environmental stacks. | Withheld-monitor comparison is directly supported; comprehensive surface differencing/diagnosis is not certified as an executable end-to-end workflow. |
| Spatial Modeling, validation-table assessment | Dataset inspection reads spatial vectors; the supplied validation CSV has no geometry and no documented model/split. | The source evidence supports a qualified validation assessment, but the CSV cannot simply be treated as a spatial model artifact. Sensitivity can use repeated supported model fits; the dedicated sensitivity helper only supports suitability weights. |
| Web GIS, Question 03 | Discovery excludes CSV; the processing allowlist does not create point geometry from coordinate columns. | Revised 03 requires only the supplied neighborhood polygons and school points. It does not require converting the auxiliary facilities CSV. Other local map/service tasks remain within this program’s intended scope. |

## Question-by-question decisions

The linked `question.txt` files are the current task prompts. Reasons below explain feasibility without supplying completed analyses. Original and revised wording, input hashes and decisions are retained in [question_review.json](question_review.json).

### Cartography

3 revised; 2 retained.

| Question | Decision | Evidence and scope |
| --- | --- | --- |
| [Question_01](../../Cartography/Question_01/question.txt) | Retained | Supported: 69 Brooklyn NTA polygons, 54 non-null age-65+ shares, count/denominator fields and a demographic provenance sidecar support an exploratory briefing map. Nulls must remain missing; no propagated ACS margins of error or official NTA-estimate status should be inferred. |
| [Question_02](../../Cartography/Question_02/question.txt) | Revised | The area layer explicitly describes property area, not independently confirmed accessible park space. It includes 201 NTAs in three boroughs; borough identifiers and geographic keys support the requested two-borough comparison. Low property coverage can be mapped; public access and service adequacy cannot be certified. |
| [Question_03](../../Cartography/Question_03/question.txt) | Revised | Brooklyn has 69 NTA polygons, 54 usable age-65+ shares, and matching NTA identifiers in the property-area layer. The supplied data support a descriptive brief, but the original public-park wording overstates the documented property semantics. |
| [Question_04](../../Cartography/Question_04/question.txt) | Retained | Supported: both actual PNG drafts, matching 69-NTA thematic layers, and the reference demographic layer/sidecar are supplied. These support checking cartographic variable meaning and a replacement map. No claims about the authors' intentions or workflow are necessary. |
| [Question_05](../../Cartography/Question_05/question.txt) | Revised | The PNG and its 201-row map layer cover three boroughs, despite the PNG filename mentioning Brooklyn. Both absolute property area and a property-area fraction are available in the reference layer. The revision states the actual coverage and avoids an unsupported public-access interpretation. |

### Data Management

2 revised; 3 retained.

| Question | Decision | Evidence and scope |
| --- | --- | --- |
| [Question_01](../../Data_Management/Question_01/question.txt) | Retained | Supported: the 10,030-row multi-service facilities table and 600-record school file allow an evidence-based source choice and documented inventory. Public/non-public/missing operator types and co-located facilities must be explained; the question does not require a complete verified census of public services or uniquely identified physical sites. |
| [Question_02](../../Data_Management/Question_02/question.txt) | Retained | Supported: snapshot A has 10,030 rows and snapshot B has 1,433; each contains a populated unique uid. Field-level schema differences are inspectable. The prompt says supplied versions, not two official historical releases, and does not require a full change-data-capture system. |
| [Question_03](../../Data_Management/Question_03/question.txt) | Retained | Supported as a documented local data-preparation task: the facilities table has unique facility IDs, coordinates and NTA codes; the boundary layer has 69 unique NTA IDs. Analysis-ready does not require inventing coverage, resolving every ambiguous site, or certifying public release. Unresolved records can remain explicitly flagged. Current agent adapters have narrower transformation support; see execution notes. |
| [Question_04](../../Data_Management/Question_04/question.txt) | Revised | Both summary CSVs and the source records are present, but unique facility IDs, building IDs, parcel IDs, and coordinates represent different units. Placeholder identifiers occur in the source. A verified number of distinct physical locations is not uniquely recoverable, and no processing history establishes an exact causal diagnosis. |
| [Question_05](../../Data_Management/Question_05/question.txt) | Revised | No prepared facilities layer is supplied: the inputs are a CSV and 69 NTA polygons. The CSV contains coordinate and NTA fields, but some neighborhood codes are missing or outside the supplied boundary keys. Assessment of the actual source package is possible without inventing a prepared layer or service-capacity evidence. |

### Disaster Management

1 revised; 4 retained.

| Question | Decision | Evidence and scope |
| --- | --- | --- |
| [Question_01](../../Disaster_Management/Question_01/question.txt) | Retained | Supported as an estimate: the supplied reconstructed footprint, 116 tracts with 2020 population totals, and 114 school records permit geographic exposure screening with explicit allocation and time-mismatch limitations. The phrase 'estimate' allows uncertainty; no exact resident locations or confirmed individual impacts should be inferred. |
| [Question_02](../../Disaster_Management/Question_02/question.txt) | Retained | Supported: the reconstructed 29-feature footprint, alternative one-feature boundary, 116 population tracts and 114 school records share a compatible region and known CRSs. Exposure sensitivity can be compared with declared population-allocation assumptions; the alternative is a scenario rather than an independently observed event extent. |
| [Question_03](../../Disaster_Management/Question_03/question.txt) | Retained | Supported as a bounded retrospective internal report: the supplied footprint, population tracts and schools support a map and exposure context; 122 daily gauge records cover August-November 2021. Absent loss/status reports must remain unknown. The existing question does not require countywide event completeness, operational dispatch, subdaily flood timing, or a comprehensive damage census. |
| [Question_04](../../Disaster_Management/Question_04/question.txt) | Revised | The draft is a single summary row, with no calculation log, joins, weights, or intermediate results. The impossible total can be challenged and an alternative estimate made from population tracts and the footprint, but the generating mistake cannot be uniquely established. |
| [Question_05](../../Disaster_Management/Question_05/question.txt) | Retained | Supported as a geographic evidence assessment: the hazard file contains 3,066 polygons in A, AE and X classes, with 42 invalid geometries, and population context is supplied. There are no property records, effective-date fields, or observed Ida impacts. These are grounds for a supported limitation finding, not a reason to invent an event overlay or demand identification of flooded properties. Geometry issues must be disclosed; the question can be answered without processing invalid overlays. |

### Environmental Science

0 revised; 5 retained.

| Question | Decision | Evidence and scope |
| --- | --- | --- |
| [Question_01](../../Environmental_Science/Question_01/question.txt) | Retained | Supported as an assessment of defensible analysis: 87 distinct monitor points, 163 screening points, 1,335 source annual-summary rows and a method table are supplied. The candidate rows have repeated monitor/standard summaries and require careful interpretation; the question does not demand population exposure or a regulatory determination. |
| [Question_02](../../Environmental_Science/Question_02/question.txt) | Retained | Supported: two aligned single-band EPSG:5070 rasters, 69 training locations and a table documenting the two supplied products support geographic sensitivity interpretation. Naming methods already used in the supplied products describes evidence, rather than prescribing an answer workflow. Current agent raster-comparison adapter limits remain separate. |
| [Question_03](../../Environmental_Science/Question_03/question.txt) | Retained | Supported as a screening assessment: 87 monitors, 69 training sites, a georeferenced raster and method information are supplied. The prompt already distinguishes measurements from modeled values and explicitly excludes unsupported exposure claims; unsampled parts of the three-state region need not be portrayed as measured or fully mapped. |
| [Question_04](../../Environmental_Science/Question_04/question.txt) | Retained | Supported as a diagnosis with bounded claims: the rasters have aligned grids and masks, training sites are supplied, and the methods table describes the reference products. Geographic discrepancy and monitor consistency can be examined. The original question does not require proving a unique hidden generation mechanism; explanations not identifiable without candidate-model provenance must remain qualified. |
| [Question_05](../../Environmental_Science/Question_05/question.txt) | Retained | Supported: 69 training and 18 withheld-site records have disjoint site IDs and the supplied raster has a defined support mask. Only sites on valid raster cells can be evaluated; coverage and dependence limitations are explicitly part of the prompt. No claim of spatial-block validation is required. |

### Hydrology

3 revised; 2 retained.

| Question | Decision | Evidence and scope |
| --- | --- | --- |
| [Question_01](../../Hydrology/Question_01/question.txt) | Revised | The reference file mixes four HUC8 and 47 HUC12 polygons rather than providing a verified outlet basin. The DEM has 25,980,942 cells, above the hydrology agent's 800,000-cell limit, and lacks the vertical-units sidecar required by its terrain tool. Exact terrain delineation is not an executable requirement for this package; reference-unit suitability is a defensible alternative. |
| [Question_02](../../Hydrology/Question_02/question.txt) | Revised | The original 'this catchment' is not identified: the only spatial input contains 51 overlapping/nested regional reference units and no outlet. HUC12 020503061201 uniquely identifies Headwaters Pequea Creek and has a polygon and area attributes. The storm supplies rainfall and illustrative loss parameters but no observed runoff or calibration evidence. |
| [Question_03](../../Hydrology/Question_03/question.txt) | Revised | The discharge file covers only 122 days in August-November 2021, not a full year or long-term climatology. The supplied outlet and reference polygons provide geographic context. Requiring terrain processing would exceed the current agent's cell limit and lacks required DEM metadata; the revision uses the supported gauge-series and geographic-assessment responsibilities. |
| [Question_04](../../Hydrology/Question_04/question.txt) | Retained | Supported as a suitability assessment, not mandatory delineation: both 51-row reference products contain hydrologic identifiers, geometry, scale information and an outlet. A finding that neither establishes a complete outlet-specific basin is an answer. The unusable DEM must not be required for execution; precise geometric comparison is limited by the current agent adapters. |
| [Question_05](../../Hydrology/Question_05/question.txt) | Retained | Supported: 122 observed dates align with the illustrative simulation table, which has one initial missing simulated value. The question correctly calls it illustrative and limits the target to daily screening fit, not independent operational forecast skill or subdaily flood-peak accuracy. |

### Public Health

3 revised; 2 retained.

| Question | Decision | Evidence and scope |
| --- | --- | --- |
| [Question_01](../../Public_Health/Question_01/question.txt) | Retained | Supported: the CSV contains 2,231 unique NYC tract IDs, all five counties, geographic point strings, modeled prevalence and confidence intervals. The only polygon file is Brooklyn, but the existing question asks for a geographic summary, not a complete citywide choropleth. Model uncertainty and the adult-prevalence meaning must be retained; no observed cases should be invented. |
| [Question_02](../../Public_Health/Question_02/question.txt) | Revised | The options table contains three indicators, not two, and is at census-tract rather than neighborhood/NTA grain. Both named indicators are present for 2,231 uniquely identified tracts; geographic context is present in the PLACES CSV. The revision specifies the comparison variables, not an analytical method, and avoids an undefined composite health ranking. |
| [Question_03](../../Public_Health/Question_03/question.txt) | Revised | Only these three boroughs have polygon inputs. The PLACES and SVI CSVs have geographic keys but no release/geographic-vintage or SVI-ranking-universe sidecars in the question package. Some polygon records lack health estimates. The revision limits mapped coverage and makes unsupported comparability a legitimate finding rather than assuming a scientifically verified joint interpretation. |
| [Question_04](../../Public_Health/Question_04/question.txt) | Retained | Supported: the PLACES table contains adult modeled prevalence, confidence intervals, total population and adult population, allowing the meanings of both identically labeled summaries to be checked. A defensible comparison must address denominator appropriateness and must not interpret a population-based proxy as observed adult case counts. The existing question permits that critical finding. |
| [Question_05](../../Public_Health/Question_05/question.txt) | Revised | Unique tract identifiers allow a conditional descriptive comparison, but the package lacks documentation establishing equivalent geographic vintages, PLACES release, or SVI ranking universe. SVI includes missing overall ranks and negative missing-value codes in component fields. A geographic assessment with explicit comparability limits is supported; causal identification is not. The revision adds geographic reasoning to the original yes/no question. |

### Spatial Analysis

4 revised; 1 retained.

| Question | Decision | Evidence and scope |
| --- | --- | --- |
| [Question_01](../../Spatial_Analysis/Question_01/question.txt) | Revised | The inputs contain neighborhood polygons, demographic estimates, property areas, and 2,061 park-property footprints. Their explicit semantics do not certify public accessibility; there are no entrance, opening-hours, or travel-network inputs. A screening assessment of property proximity/coverage is supported, but verified park access is not. |
| [Question_02](../../Spatial_Analysis/Question_02/question.txt) | Revised | Neighborhood geometries permit alternative representative locations and the property footprints support distance comparisons. There are no population locations within neighborhoods, verified entrances, or travel networks. The revision retains sensitivity reasoning without calling geometric proximity a validated access measure. |
| [Question_03](../../Spatial_Analysis/Question_03/question.txt) | Revised | Only Brooklyn and Queens population and school layers are supplied. Their school files contain 600 and 408 records, respectively, with multiple records at some identical coordinates. NYC-wide completeness, seat capacity, enrollment, and catchment access are unsupported; a two-borough record-distribution comparison is feasible. |
| [Question_04](../../Spatial_Analysis/Question_04/question.txt) | Revised | Both 69-row summary layers and the underlying school/neighborhood geometries are supplied, so spatial counts can be checked. The package does not include either summary's processing history; a unique generating mistake cannot be independently proven from output counts alone. |
| [Question_05](../../Spatial_Analysis/Question_05/question.txt) | Retained | Supported: Brooklyn and Queens provide 151 NTA polygons and 114 non-null older-adult shares, sufficient for a conditional descriptive spatial-pattern assessment. Missing shares, special-purpose NTAs, chosen geographic relationships and unpropagated demographic uncertainty must qualify inference; the prompt does not demand proof of a demographic cause. |

### Spatial Modeling

1 revised; 4 retained.

| Question | Decision | Evidence and scope |
| --- | --- | --- |
| [Question_01](../../Spatial_Modeling/Question_01/question.txt) | Retained | Supported: 87 distinct monitors have finite PM2.5 values and geometry, and 163 unique target points have locations without target concentrations. Screening interpolation with spatial validation fits this specialty; no environmental covariates or calibrated prediction intervals are required by the wording. |
| [Question_02](../../Spatial_Modeling/Question_02/question.txt) | Retained | Supported: the same 87 monitor points and 163 target points permit varying settings in a supported spatial prediction model and comparing estimates. No missing predictor data, prescribed model family, or external outcomes are required. |
| [Question_03](../../Spatial_Modeling/Question_03/question.txt) | Retained | Supported: 87 monitor values and 163 target locations support a screening prediction map over the supplied study support. The prompt does not imply fine-scale personal exposure, regulatory compliance, or independently observed values at target locations. |
| [Question_04](../../Spatial_Modeling/Question_04/question.txt) | Retained | Supported as a bounded investigation: both candidate products have 163 common target IDs and geometries, concentrations and 87 monitor points are available. Geographic disagreement and plausibility can be assessed. No model specification or independent outcomes at target points are supplied, so a defensible assessment cannot certify a unique generating cause or definitive model superiority; the original wording does not require either. |
| [Question_05](../../Spatial_Modeling/Question_05/question.txt) | Revised | The table has 15 observed/predicted pairs whose IDs can be related to the 87 monitors, but it has no model specification, documented split, training membership, or spatial validation design. The supplied monitor layer includes those sites. Assessing the strength and limits of this evidence is feasible; declaring an unspecified model independently validated is not. |

### Urban Planning

1 revised; 4 retained.

| Question | Decision | Evidence and scope |
| --- | --- | --- |
| [Question_01](../../Urban_Planning/Question_01/question.txt) | Retained | Supported: two 50-NTA scenario layers and the two-row scenario table provide allocation amounts, population context and explicit hypothetical status. The question already asks what these allocations cannot establish. Special-purpose/zero-population NTAs and ties in an equal allocation are legitimate evaluation issues, not missing inputs. |
| [Question_02](../../Urban_Planning/Question_02/question.txt) | Retained | Supported: both supplied alternatives have common NTA IDs, population context and a common stated borough total. Comparing supplied scenario rules does not prescribe an analytical workflow; geographic implications are assessable without parcel-level capacity data. |
| [Question_03](../../Urban_Planning/Question_03/question.txt) | Retained | Supported: two allocations, demographics, 50 NTA boundaries and 484 school-location records provide the requested descriptive planning context. Co-location does not imply seats or independent buildings, and the prompt already excludes developable-capacity inference. Current scenario-artifact adapter gaps are noted separately. |
| [Question_04](../../Urban_Planning/Question_04/question.txt) | Revised | The table explicitly labels the allocations illustrative and supplies no formal approval. Fifty-neighborhood reference and draft layers support consistency checking and correction. Replacing 'approved' avoids inventing an adopted planning decision, entitlement, or development-capacity determination. |
| [Question_05](../../Urban_Planning/Question_05/question.txt) | Retained | Supported as a geographic equity-evidence assessment: two allocations, population estimates, 50 NTA polygons and 484 school records provide descriptive context. Missing seats, enrollment, attendance zones, travel networks and household characteristics limit access-equity claims. The existing question explicitly asks what can be determined and which factors are unmeasured, so no change is needed. |

### Web GIS

3 revised; 2 retained.

| Question | Decision | Evidence and scope |
| --- | --- | --- |
| [Question_01](../../Web_GIS/Question_01/question.txt) | Retained | Supported: citywide park-property footprints, 600 Brooklyn school records and 69 Brooklyn neighborhood polygons are sufficient to build a local explorer. Scope/filtering and layer labels should accurately describe the properties and borough coverage; no verified public-access or complete public-school capacity claim is required by this map-building question. |
| [Question_02](../../Web_GIS/Question_02/question.txt) | Retained | Supported: a citywide view is possible because the property layer covers NYC; neighborhood and school inputs are Brooklyn-only. An explorer can remain usable at both requested scales while clearly indicating layer coverage. The wording does not require school records for every borough, and actual browser usability must be assessed when the task is executed. |
| [Question_03](../../Web_GIS/Question_03/question.txt) | Revised | The neighborhood and school GeoPackages are directly usable by the Web GIS agent. The additional facilities CSV has coordinate fields but no declared spatial CRS, and this agent's discovery and geoprocessing tools do not construct points from CSV rows. The revised required layers are supplied spatial datasets that the assigned agent can serve. |
| [Question_04](../../Web_GIS/Question_04/question.txt) | Revised | There are two static GeoJSON exports and a small config file, not a running original server, logs, query definitions, or application source. Matching identifiers support snapshot reconciliation and a new local explorer. The revision does not require inferring the original server's filtering or rendering failure. |
| [Question_05](../../Web_GIS/Question_05/question.txt) | Revised | No existing explorer or executable application is included. The layers are sufficient to build and test a local explorer; explicitly requesting creation removes the missing-artifact assumption. The property/public-access distinction is preserved. |

## Review evidence and verification

- [input_profiles.json](input_profiles.json): complete question-to-input mapping, SHA-256 identities, table/vector schemas, row counts, relevant missingness, geometry validity, CRS/extents, raster support and supplied sidecars. Identical contents were inspected once and mapped to every occurrence.
- [support_checks.json](support_checks.json): targeted join-key, spatial-coverage, missing-identifier, holdout-support and processing-budget checks. These check feasibility; they do not report benchmark rankings, corrected diagnostic answers, runoff solutions, exposure estimates or accuracy scores.
- [verification.json](verification.json): all 50 questions covered, five per specialty, current wording agrees with the review record, and all 164 input-file instances retain their original SHA-256 checksums.
- [profile_inputs.py](profile_inputs.py), [check_support.py](check_support.py), [verify_review.py](verify_review.py): reproducible read-only inspection and integrity checks. The first two need GeoPandas, Rasterio, pandas, NumPy and Pillow as applicable; the integrity check uses the Python standard library. The local GIS environment was used for profiling; no runtime dependencies or agents were installed or modified for this review.

All three supplied cartography PNG drafts were visually inspected. No final task maps/apps/reports, gold solutions, agent-performance results, or independently verified source-vintage declarations were created. Future rebuilding from older private question files or the packaging scripts can replace the edited question text; preserve these reviewed task files when rebuilding.
