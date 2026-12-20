
## 1. When additional knowledge should be provided

### 1. The task can be understood in more than one way

**When:** A request leaves open what should actually be measured, or two reasonable interpretations would produce different answers.

**Provide:** Clear definitions of the possible measures, what each one represents, and how to choose the measure that matches the user's question. Explain the geographic area, population, and time period each measure covers.

### 2. The calculation depends on a denominator or weighting choice

**When:** The task involves rates, densities, percentages, regional averages, or comparisons across differently sized places, and the choice of denominator or weighting could change the conclusion.

**Provide:** Knowledge of appropriate denominators and weighting, including when to use totals, averages, population weights, or area weights. Explain how sharing a denominator can create a misleading relationship.

### 3. The recorded location may not match the actual location

**When:** A dataset assigns places or features to an administrative area, but their coordinates or shapes may tell a different story.

**Provide:** Knowledge of the difference between geographic location and administrative labels, when to use each, and how to handle conflicting records without silently deleting them.

### 4. Geographic relationships can cross administrative boundaries

**When:** The answer depends on nearby services, environmental influences, travel, or other relationships that may extend outside the study area.

**Provide:** Knowledge of boundary effects and the distinction between *where results are reported* and *where relevant features must be searched for*. Explain when neighboring areas should be included.

### 5. Geographic features are split, combined, or assigned to areas

**When:** Roads, polygons, or other features cross multiple areas; boundaries overlap; or totals from smaller areas are compared with a larger area.

**Provide:** Knowledge of clipping, overlapping features, shared boundaries, double counting, and legitimate differences between geographic datasets. Explain how to check totals without forcing different geographic measurements to match.

### 6. Raster data require important measurement decisions

**When:** The task uses raster cells to calculate areas, averages, change, slopes, or values within boundaries, especially when grids have different resolutions or coordinate systems.

**Provide:** Knowledge of cell size and area, appropriate projections, missing cells, boundary-cell treatment, and how continuous and categorical rasters should be handled differently.

### 7. The meaning of source data is uncertain

**When:** Units, category codes, missing values, data definitions, or source quality are unclear—and those uncertainties affect how a value can be used.

**Provide:** Knowledge of the relevant data types and scientific meanings, along with ways to check source documentation. Explain what must remain unknown if the source does not establish it. Never substitute an assumption for verified metadata.

### 8. Multiple records may represent the same real-world thing

**When:** A dataset contains repeated observations, monitoring channels, duplicate geometries, or several records for one place or event.

**Provide:** Knowledge of how to distinguish a record from a site, person, feature, day, or event. Explain when records should be combined, counted separately, or treated as possible duplicates.

### 9. Not every recorded feature is suitable for the analysis

**When:** The data mix different types of facilities, services, infrastructure, statuses, or measurements, and only some are relevant to the actual question.

**Provide:** Knowledge of what the categories mean and which categories are appropriate for different research purposes. Explain that including every available record can answer the wrong question.

### 10. Observations or geographic statistics are not directly comparable

**When:** The task compares different places, years, instruments, observation periods, or statistical patterns, and ordinary summaries could be misleading.

**Provide:** Knowledge of comparable observation periods and measurements, spatial dependence, suitable spatial statistics when inference is requested, and the difference between descriptive patterns and evidence of statistically significant clustering. Do not add advanced methods when a descriptive answer is all that is needed.

### 11. A reasonable geographic choice could change the result

**When:** Results depend on distance thresholds, neighborhood definitions, map scale, representative points, raster resolution, or other choices with no single obvious setting.

**Provide:** Knowledge of what the choices mean, when different settings are defensible, and how to examine whether the main conclusion changes. Explain that a point representing an area does not necessarily represent every person in it.

### 12. The requested map or scientific conclusion could be misleading

**When:** A map could confuse totals with rates, imply values for unobserved areas, or exaggerate the effect of classification. Or the conclusion moves beyond what the observed data actually establish—for example, from proximity to access, association to causation, or monitoring sites to population-wide exposure.

**Provide:** Knowledge of appropriate map representations, limits of geographic evidence, and how to communicate uncertainty. If different methods answer different legitimate questions, explain their meanings rather than automatically declaring one best.

## 2. When additional knowledge is not required

### 1. The question already defines exactly what to measure

**Do not add knowledge when:** The geographic area, measure, units, population, time period, and intended interpretation are clear, and there is no important unresolved choice.

**Use instead:** The general agent and ordinary checks that the calculation follows the requested definition.

### 2. The source data are understood and suitable

**Do not add knowledge when:** Relevant fields, units, categories, locations, dates, and missing-value rules are documented and consistent with the question.

**Use instead:** The general agent, using the supplied definitions. More explanations of concepts the task has already settled are unlikely to help.

### 3. An established, straightforward GIS method answers the question

**Do not add knowledge when:** Routine filtering, joining, clipping, measuring, counting, ranking, or summarizing can answer a well-defined request without choosing among scientifically different methods.

**Use instead:** The existing method, implemented correctly. Do not introduce a more complex technique only because it is available.

### 4. The task asks only for a description of the observed data

**Do not add knowledge when:** A simple statistic, map, or geographic summary is sufficient and the user is not asking for causal, population-wide, or statistically significant conclusions.

**Use instead:** A clear descriptive result that stays within the data's actual coverage. More advanced spatial statistics are not automatically more scientific.

### 5. The method is appropriate but the calculation needs checking

**Do not add knowledge when:** The main concern is an implementation error, inaccurate totals, wrong units, missing output records, or inconsistent saved files—not a gap in geographic understanding.

**Use instead:** Verification: check inputs, counts, coordinate systems, calculations, and outputs. Additional domain knowledge is needed only if these checks expose a scientific choice that was misunderstood.

### 6. The real problem is missing evidence, not missing knowledge

**Do not add knowledge when:** The task requires unavailable data, source documentation, or measurements to support the requested conclusion.

**Use instead:** Obtain the missing evidence when possible, or report the limitation. A more detailed skill cannot create reliable data or justify an unsupported claim.

