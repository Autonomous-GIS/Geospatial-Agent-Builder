# Empirical Knowledge-Allocation Policies for an Automated GIS Agent Builder

**Purpose:** Decide what reusable geographic knowledge to build into a specialized agent **before** that agent sees any future task statement, input file, geographic anomalies, or method-selection problem.

### How evidence is used for the policies

1. **Prioritize appropriate method choice.** A richer narrative or more tests should not override a scientifically weaker geographic estimand.
2. **Separate three possible needs:** missing geographic concepts; insufficient implementation/verification; weak scientific reporting. Do not reflexively respond to all three with more domain theory.
3. **Compare all three conditions.** If C1 improves over C0 but C2 scarcely improves over C1, choose a concise module; an unchanged C2–C1 result does **not** mean no skill is needed.
4. **Treat regressions as constraints.** If one condition chooses the wrong geography, population, observation duration or measurement, include a principle preventing that failure; do not declare an unconditional winner from totals.
5. **Prefer modules reusable across categories.** Thirty responsibility categories should not become thirty repetitive, step-by-step task recipes.

## The 30-category knowledge-allocation matrix

These are **default construction choices**, made without inspecting any future question or dataset:

- **General agent + shared checks:** no distinct additional geographic theory skill is justified by these comparisons; retain ordinary GIS and software verification/reporting.
- **Compact targeted knowledge:** add a concise, reusable set of GIScience concepts and method alternatives for this responsibility; detailed specialist text is not clearly justified.
- **Richer targeted knowledge:** add a more developed, still focused account of geographic constructs, competing methods, assumptions and pitfalls. This **does not** mean a longer procedural recipe or that C2 always wins.

These recommendations are **provisional**. They reflect the balance of method-selection changes, process gains and documented scientific regressions, not a statistically fitted decision threshold. All agents retain shared checks and reporting obligations; “general” is not “unvalidated.”
The names in the module column are **capabilities**, not mandatory new files. Under “General agent + shared checks,” they should be satisfied by the base agent’s existing instructions/tests; do not attach a separate domain-specific skill unless later independent evidence shows that this is needed.


| Responsibility category | Default knowledge allocation | Reusable modules to make available | C2 vs C1: method better/unchanged/worse (out of 5) |
|---|---|---|---:|
| [CAR_DIA](#car_dia--diagnosis--recovery) | Compact targeted knowledge | Geographic boundaries & scale; Map meaning & design; GIS algorithm testing | 2/1/2 |
| [CAR_PAR](#car_par--assumptions--parameter-reasoning) | Compact targeted knowledge | Map meaning & design; Temporal comparability; Parameter sensitivity | 1/4/0 |
| [CAR_SEL](#car_sel--selection--method-choice) | Richer targeted knowledge | Measurement & denominators; Map meaning & design; Service/feature eligibility | 2/3/0 |
| [CAR_VAL](#car_val--validation--verification) | Compact targeted knowledge | Map meaning & design; GIS algorithm testing; Temporal comparability | 1/3/1 |
| [CAR_WRK](#car_wrk--multi-step-workflow-construction) | Compact targeted knowledge | Map meaning & design; Workflow integrity; Measurement & denominators | 1/3/1 |
| [DPM_DIA](#dpm_dia--diagnosis--recovery) | Compact targeted knowledge | Entities & observations; Geographic boundaries & scale; Rasters & projections | 0/4/1 |
| [DPM_PAR](#dpm_par--assumptions--parameter-reasoning) | Compact targeted knowledge | Entities & observations; Temporal comparability; Rasters & projections | 1/4/0 |
| [DPM_SEL](#dpm_sel--selection--method-choice) | Richer targeted knowledge | Entities & observations; Geographic boundaries & scale; Service/feature eligibility | 3/2/0 |
| [DPM_VAL](#dpm_val--validation--verification) | General agent + shared checks | GIS algorithm testing; Entities & observations | 0/5/0 |
| [DPM_WRK](#dpm_wrk--multi-step-workflow-construction) | Compact targeted knowledge | Workflow integrity; Geographic boundaries & scale; Entities & observations | 0/4/1 |
| [FND_DIA](#fnd_dia--diagnosis--recovery) | Richer targeted knowledge | Measurement & denominators; Rasters & projections; Temporal comparability | 2/3/0 |
| [FND_PAR](#fnd_par--assumptions--parameter-reasoning) | Compact targeted knowledge | Parameter sensitivity; Geographic boundaries & scale; Rasters & projections | 0/5/0 |
| [FND_SEL](#fnd_sel--selection--method-choice) | Richer targeted knowledge | Measurement & denominators; Service/feature eligibility; Geographic boundaries & scale | 3/1/1 |
| [FND_VAL](#fnd_val--validation--verification) | Compact targeted knowledge | GIS algorithm testing; Geographic boundaries & scale | 0/5/0 |
| [FND_WRK](#fnd_wrk--multi-step-workflow-construction) | General agent + shared checks | Workflow integrity; GIS algorithm testing | 0/5/0 |
| [PRG_DIA](#prg_dia--diagnosis--recovery) | Richer targeted knowledge | GIS algorithm testing; Rasters & projections; Geographic boundaries & scale | 2/2/1 |
| [PRG_PAR](#prg_par--assumptions--parameter-reasoning) | General agent + shared checks | GIS algorithm testing; Parameter sensitivity | 1/4/0 |
| [PRG_SEL](#prg_sel--selection--method-choice) | General agent + shared checks | GIS algorithm testing; Workflow integrity | 0/5/0 |
| [PRG_VAL](#prg_val--validation--verification) | Compact targeted knowledge | GIS algorithm testing; Scientific reporting | 1/4/0 |
| [PRG_WRK](#prg_wrk--multi-step-workflow-construction) | Compact targeted knowledge | Workflow integrity; GIS algorithm testing; Rasters & projections | 0/5/0 |
| [SAM_DIA](#sam_dia--diagnosis--recovery) | Compact targeted knowledge | Spatial inference; Measurement & denominators; Geographic boundaries & scale | 0/4/1 |
| [SAM_PAR](#sam_par--assumptions--parameter-reasoning) | Richer targeted knowledge | Parameter sensitivity; Geographic boundaries & scale; Service/feature eligibility | 3/1/1 |
| [SAM_SEL](#sam_sel--selection--method-choice) | Compact targeted knowledge | Spatial inference; Measurement & denominators; Service/feature eligibility | 1/3/1 |
| [SAM_VAL](#sam_val--validation--verification) | Richer targeted knowledge | Spatial inference; Parameter sensitivity; GIS algorithm testing | 2/2/1 |
| [SAM_WRK](#sam_wrk--multi-step-workflow-construction) | Richer targeted knowledge | Spatial inference; Rasters & projections; Geographic boundaries & scale | 3/2/0 |
| [VAI_DIA](#vai_dia--diagnosis--recovery) | Compact targeted knowledge | Geographic boundaries & scale; Temporal comparability; Scientific reporting | 1/4/0 |
| [VAI_PAR](#vai_par--assumptions--parameter-reasoning) | Compact targeted knowledge | Measurement & denominators; Parameter sensitivity; Service/feature eligibility | 0/5/0 |
| [VAI_SEL](#vai_sel--selection--method-choice) | Richer targeted knowledge | Service/feature eligibility; Temporal comparability; Spatial inference | 2/3/0 |
| [VAI_VAL](#vai_val--validation--verification) | Richer targeted knowledge | Spatial inference; Scientific reporting; GIS algorithm testing | 2/3/0 |
| [VAI_WRK](#vai_wrk--multi-step-workflow-construction) | Richer targeted knowledge | Geographic boundaries & scale; Workflow integrity; Measurement & denominators | 2/3/0 |

### Cases where the general agent needs no additional domain-theory skill

**DPM_VAL, FND_WRK, PRG_PAR, PRG_SEL**. This is a *method-knowledge* decision only: keep reusable geographic integrity checks, software tests and traceable scientific reporting. The general baseline was not flawless; these are the categories with the least clear justification for an additional domain-theory skill, not evidence that a skill can never help. Do not infer that the general agent will always complete all future work correctly.

## 4. Category-by-category construction policies and their counterexamples

**How to read this section:** “Default allocation” is what the Agent Builder should *prepare in advance* for that responsibility. “General sufficiency” identifies the part of the role that can remain with the general agent. “Evidence and caution” states the scope and counterexamples; this is *not* a rule about whether future data will have a problem.

### CAR — Cartography & Visualization

#### CAR_DIA — Diagnosis & Recovery

**Builder allocation:** Compact targeted knowledge. **Practical emphasis:** Focused geographic knowledge, with checks.

**Reusable modules:** Geographic boundaries & scale; Map meaning & design; GIS algorithm testing.

**Knowledge to build in:** Geographic membership versus source labels; preserving actual feature locations; duplicate/overlap meaning; map-denominator and classification consistency.

**Construction-time policy:** Equip a cartographic diagnosis agent to detect when a map misrepresents its underlying geographic inventory. Give it alternative geographic definitions and checks for feature omission, displacement, and inconsistent map quantities—not a preset remedy.

**What the general agent can handle:** Ordinary thematic joins and map drawing need no extra cartographic theory; the comparison suggests that identifying the **source of a misleading map** is a distinct capability.

**Evidence and constraint:** Richer knowledge is not unconditionally superior: C1 handled partially overlapping road linework better in CAR_DIA_02, while C2 changed the comparison estimand in CAR_DIA_05.
**Experimental signal:** C1 vs C0 6/4/5; C2 vs C0 12/2/1; C2 vs C1 7/6/2 (each out of 15 criterion judgments; values are Better/Unchanged/Worse). Direct C2–C1 **method selection**: 2/1/2 (out of five questions).

**Examples:** [CAR_DIA_01](https://github.com/Autonomous-GIS/GIS-task-builder/tree/real-gis-datasets-v1/Benchmark/real_data_v1/experiments/revised_family10/runs/benchmark_150_consolidated/CAR_DIA_01), [CAR_DIA_02](https://github.com/Autonomous-GIS/GIS-task-builder/tree/real-gis-datasets-v1/Benchmark/real_data_v1/experiments/revised_family10/runs/benchmark_150_consolidated/CAR_DIA_02), [CAR_DIA_05](https://github.com/Autonomous-GIS/GIS-task-builder/tree/real-gis-datasets-v1/Benchmark/real_data_v1/experiments/revised_family10/runs/benchmark_150_consolidated/CAR_DIA_05).

#### CAR_PAR — Assumptions & Parameter Reasoning

**Builder allocation:** Compact targeted knowledge. **Practical emphasis:** Compact cartographic knowledge plus stronger checks.

**Reusable modules:** Map meaning & design; Temporal comparability; Parameter sensitivity.

**Knowledge to build in:** What color breaks, map illumination, missing-value symbology, and monitoring products mean; which visual parameters can be compared independently; uncertainty in units.

**Construction-time policy:** Provide principles for interpreting cartographic parameters and keeping comparisons meaningful. The agent should be able to state what a visual choice changes, and what cannot be inferred from its appearance.

**What the general agent can handle:** The general agent is often capable of selecting familiar map methods. Additional material is more valuable for controlled comparisons and evidence-faithful reporting than for introducing new map techniques.

**Evidence and constraint:** Only one of five C2-versus-C1 method judgments favored C2; the main extra gains were in process and reporting.
**Experimental signal:** C1 vs C0 7/7/1; C2 vs C0 11/4/0; C2 vs C1 9/6/0 (each out of 15 criterion judgments; values are Better/Unchanged/Worse). Direct C2–C1 **method selection**: 1/4/0 (out of five questions).

**Examples:** [CAR_PAR_01](https://github.com/Autonomous-GIS/GIS-task-builder/tree/real-gis-datasets-v1/Benchmark/real_data_v1/experiments/revised_family10/runs/benchmark_150_consolidated/CAR_PAR_01), [CAR_PAR_02](https://github.com/Autonomous-GIS/GIS-task-builder/tree/real-gis-datasets-v1/Benchmark/real_data_v1/experiments/revised_family10/runs/benchmark_150_consolidated/CAR_PAR_02), [CAR_PAR_05](https://github.com/Autonomous-GIS/GIS-task-builder/tree/real-gis-datasets-v1/Benchmark/real_data_v1/experiments/revised_family10/runs/benchmark_150_consolidated/CAR_PAR_05).

#### CAR_SEL — Selection & Method Choice

**Builder allocation:** Richer targeted knowledge. **Practical emphasis:** Focused map-semantics knowledge.

**Reusable modules:** Measurement & denominators; Map meaning & design; Service/feature eligibility.

**Knowledge to build in:** Difference between counts, density and provision; eligible versus all recorded features; location-based versus attributed geography; zero versus unavailable; class-meaning and map-area effects.

**Construction-time policy:** Prepare the map-selection agent to choose a representation whose geographic numerator, denominator, and population match the question the map can legitimately answer.

**What the general agent can handle:** Common choropleths and counts can be selected without elaborate instruction when their scientific interpretation is stable. Do not force advanced cartography into routine maps.

**Evidence and constraint:** C1 sometimes offered a stronger spatial audit than C2 even where C2’s final map was clearer (CAR_SEL_05).
**Experimental signal:** C1 vs C0 5/7/3; C2 vs C0 11/4/0; C2 vs C1 8/6/1 (each out of 15 criterion judgments; values are Better/Unchanged/Worse). Direct C2–C1 **method selection**: 2/3/0 (out of five questions).

**Examples:** [CAR_SEL_02](https://github.com/Autonomous-GIS/GIS-task-builder/tree/real-gis-datasets-v1/Benchmark/real_data_v1/experiments/revised_family10/runs/benchmark_150_consolidated/CAR_SEL_02), [CAR_SEL_04](https://github.com/Autonomous-GIS/GIS-task-builder/tree/real-gis-datasets-v1/Benchmark/real_data_v1/experiments/revised_family10/runs/benchmark_150_consolidated/CAR_SEL_04), [CAR_SEL_05](https://github.com/Autonomous-GIS/GIS-task-builder/tree/real-gis-datasets-v1/Benchmark/real_data_v1/experiments/revised_family10/runs/benchmark_150_consolidated/CAR_SEL_05).

#### CAR_VAL — Validation & Verification

**Builder allocation:** Compact targeted knowledge. **Practical emphasis:** General map methods plus a compact QA checklist.

**Reusable modules:** Map meaning & design; GIS algorithm testing; Temporal comparability.

**Knowledge to build in:** Map-to-data reconciliation, source coverage and missing sites, class-break audits, raster-versus-display support, consistent observation duration.

**Construction-time policy:** Make map validation an explicit shared capability: the agent should be able to verify that the map represents the selected geographic units, source values, and actual measurement support.

**What the general agent can handle:** The general agent usually chose the same validation **method** as skilled agents; the builder need not automatically attach a long cartographic theory skill.

**Evidence and constraint:** C1 beat C2 on identifying a vanished monitoring site and on source caveats in some cases; richer checks can still leave a core coverage error.
**Experimental signal:** C1 vs C0 8/7/0; C2 vs C0 7/6/2; C2 vs C1 6/4/5 (each out of 15 criterion judgments; values are Better/Unchanged/Worse). Direct C2–C1 **method selection**: 1/3/1 (out of five questions).

**Examples:** [CAR_VAL_01](https://github.com/Autonomous-GIS/GIS-task-builder/tree/real-gis-datasets-v1/Benchmark/real_data_v1/experiments/revised_family10/runs/benchmark_150_consolidated/CAR_VAL_01), [CAR_VAL_03](https://github.com/Autonomous-GIS/GIS-task-builder/tree/real-gis-datasets-v1/Benchmark/real_data_v1/experiments/revised_family10/runs/benchmark_150_consolidated/CAR_VAL_03), [CAR_VAL_05](https://github.com/Autonomous-GIS/GIS-task-builder/tree/real-gis-datasets-v1/Benchmark/real_data_v1/experiments/revised_family10/runs/benchmark_150_consolidated/CAR_VAL_05).

#### CAR_WRK — Multi-step Workflow Construction

**Builder allocation:** Compact targeted knowledge. **Practical emphasis:** Focused map-integration knowledge plus checks.

**Reusable modules:** Map meaning & design; Workflow integrity; Measurement & denominators.

**Knowledge to build in:** Maintaining consistent study areas, observation grain, denominators and layer provenance across coordinated maps; no-data versus low/no observed value; reproducible map-value links.

**Construction-time policy:** Supply knowledge about compatibility of multiple geographic representations so coordinated products tell a consistent story. Add cross-output checks and a requirement to explain map disagreement.

**What the general agent can handle:** Routine map exporting and basic joins do not require a specialist skill; the added capability is cross-map scientific coherence.

**Evidence and constraint:** C2 improved processes and reports but used an inappropriate water-inclusive developed-land denominator in CAR_WRK_01.
**Experimental signal:** C1 vs C0 5/7/3; C2 vs C0 12/2/1; C2 vs C1 10/4/1 (each out of 15 criterion judgments; values are Better/Unchanged/Worse). Direct C2–C1 **method selection**: 1/3/1 (out of five questions).

**Examples:** [CAR_WRK_01](https://github.com/Autonomous-GIS/GIS-task-builder/tree/real-gis-datasets-v1/Benchmark/real_data_v1/experiments/revised_family10/runs/benchmark_150_consolidated/CAR_WRK_01), [CAR_WRK_02](https://github.com/Autonomous-GIS/GIS-task-builder/tree/real-gis-datasets-v1/Benchmark/real_data_v1/experiments/revised_family10/runs/benchmark_150_consolidated/CAR_WRK_02), [CAR_WRK_05](https://github.com/Autonomous-GIS/GIS-task-builder/tree/real-gis-datasets-v1/Benchmark/real_data_v1/experiments/revised_family10/runs/benchmark_150_consolidated/CAR_WRK_05).

### DPM — Data Preparation & Management

#### DPM_DIA — Diagnosis & Recovery

**Builder allocation:** Compact targeted knowledge. **Practical emphasis:** Compact geographic data-diagnosis knowledge.

**Reusable modules:** Entities & observations; Geographic boundaries & scale; Rasters & projections.

**Knowledge to build in:** Physical feature identity, record lineage, actual geometry versus source county tags, repeated observations, coordinate and key conflicts, categorical versus continuous raster rules.

**Construction-time policy:** Equip a data-diagnosis agent to distinguish genuine data problems from legitimate multiple representations, and to preserve questionable records for review instead of silently discarding them.

**What the general agent can handle:** Basic key, null and geometry checks are already widely handled. Prefer a short diagnostic concept library over an automatically enlarged skill.

**Evidence and constraint:** C1’s spatially exhaustive road inventory was superior to C2’s tag-restricted subset in DPM_DIA_01.
**Experimental signal:** C1 vs C0 7/7/1; C2 vs C0 8/6/1; C2 vs C1 4/8/3 (each out of 15 criterion judgments; values are Better/Unchanged/Worse). Direct C2–C1 **method selection**: 0/4/1 (out of five questions).

**Examples:** [DPM_DIA_01](https://github.com/Autonomous-GIS/GIS-task-builder/tree/real-gis-datasets-v1/Benchmark/real_data_v1/experiments/revised_family10/runs/benchmark_150_consolidated/DPM_DIA_01), [DPM_DIA_02](https://github.com/Autonomous-GIS/GIS-task-builder/tree/real-gis-datasets-v1/Benchmark/real_data_v1/experiments/revised_family10/runs/benchmark_150_consolidated/DPM_DIA_02), [DPM_DIA_03](https://github.com/Autonomous-GIS/GIS-task-builder/tree/real-gis-datasets-v1/Benchmark/real_data_v1/experiments/revised_family10/runs/benchmark_150_consolidated/DPM_DIA_03).

#### DPM_PAR — Assumptions & Parameter Reasoning

**Builder allocation:** Compact targeted knowledge. **Practical emphasis:** Compact measurement-support knowledge plus tests.

**Reusable modules:** Entities & observations; Temporal comparability; Rasters & projections.

**Knowledge to build in:** Observation unit and time support, stream comparability, raster target-grid meaning, categorical labels and NoData, geographic identifiers, non-equivalence of co-located points.

**Construction-time policy:** Provide the conceptual choices involved in defining data preparation parameters and how to test that a parameter preserves the intended observation or geometry.

**What the general agent can handle:** The baseline often chose sound preparation methods; a small set of measurement and support safeguards is preferable to a complete specialist reference.

**Evidence and constraint:** C1 tested more geographic grouping scales in DPM_PAR_05; more auditing in C2 did not imply a universally better parameter decision.
**Experimental signal:** C1 vs C0 3/10/2; C2 vs C0 8/6/1; C2 vs C1 7/7/1 (each out of 15 criterion judgments; values are Better/Unchanged/Worse). Direct C2–C1 **method selection**: 1/4/0 (out of five questions).

**Examples:** [DPM_PAR_01](https://github.com/Autonomous-GIS/GIS-task-builder/tree/real-gis-datasets-v1/Benchmark/real_data_v1/experiments/revised_family10/runs/benchmark_150_consolidated/DPM_PAR_01), [DPM_PAR_02](https://github.com/Autonomous-GIS/GIS-task-builder/tree/real-gis-datasets-v1/Benchmark/real_data_v1/experiments/revised_family10/runs/benchmark_150_consolidated/DPM_PAR_02), [DPM_PAR_05](https://github.com/Autonomous-GIS/GIS-task-builder/tree/real-gis-datasets-v1/Benchmark/real_data_v1/experiments/revised_family10/runs/benchmark_150_consolidated/DPM_PAR_05).

#### DPM_SEL — Selection & Method Choice

**Builder allocation:** Richer targeted knowledge. **Practical emphasis:** Targeted richer knowledge about GIS data models.

**Reusable modules:** Entities & observations; Geographic boundaries & scale; Service/feature eligibility.

**Knowledge to build in:** Design of entities versus observations, geographic assignment alongside original source attributes, reversible lineage, eligibility of analytical records, and reusable spatial/tabular schemas.

**Construction-time policy:** Give the agent a conceptual data model for the phenomena its outputs represent. Preserve distinct observation streams and conflicting administrative/spatial identities rather than flattening them for immediate convenience.

**What the general agent can handle:** The general agent can create ordinary layers and join tables; deeper knowledge becomes useful when selecting the model that future analyses must reuse.

**Evidence and constraint:** C2’s more complete data model sometimes traded off eligibility screening or had weaker individual checks; method advantages should be reviewed per modeled entity.
**Experimental signal:** C1 vs C0 5/10/0; C2 vs C0 11/2/2; C2 vs C1 10/3/2 (each out of 15 criterion judgments; values are Better/Unchanged/Worse). Direct C2–C1 **method selection**: 3/2/0 (out of five questions).

**Examples:** [DPM_SEL_01](https://github.com/Autonomous-GIS/GIS-task-builder/tree/real-gis-datasets-v1/Benchmark/real_data_v1/experiments/revised_family10/runs/benchmark_150_consolidated/DPM_SEL_01), [DPM_SEL_04](https://github.com/Autonomous-GIS/GIS-task-builder/tree/real-gis-datasets-v1/Benchmark/real_data_v1/experiments/revised_family10/runs/benchmark_150_consolidated/DPM_SEL_04), [DPM_SEL_05](https://github.com/Autonomous-GIS/GIS-task-builder/tree/real-gis-datasets-v1/Benchmark/real_data_v1/experiments/revised_family10/runs/benchmark_150_consolidated/DPM_SEL_05).

#### DPM_VAL — Validation & Verification

**Builder allocation:** General agent + shared checks. **Practical emphasis:** General methods plus shared data-verification practices.

**Reusable modules:** GIS algorithm testing; Entities & observations.

**Knowledge to build in:** Stable key and geometry checks, independent spatial/source assignment comparison, read-back of files, exclusion accounting, unverified provenance and source-quality limits.

**Construction-time policy:** Do not presume new specialist knowledge is needed to select validation methods. Equip the agent with common spatial data QA tests and uncertainty reporting.

**What the general agent can handle:** Across these five questions, **all C1/C2 method selections were unchanged relative to C0**. The main gains were better checking and communication.

**Evidence and constraint:** Some richer runs omitted checks that simpler runs performed; a larger validation skill should not replace a verified test checklist.
**Experimental signal:** C1 vs C0 4/11/0; C2 vs C0 6/8/1; C2 vs C1 2/12/1 (each out of 15 criterion judgments; values are Better/Unchanged/Worse). Direct C2–C1 **method selection**: 0/5/0 (out of five questions).

**Examples:** [DPM_VAL_01](https://github.com/Autonomous-GIS/GIS-task-builder/tree/real-gis-datasets-v1/Benchmark/real_data_v1/experiments/revised_family10/runs/benchmark_150_consolidated/DPM_VAL_01), [DPM_VAL_02](https://github.com/Autonomous-GIS/GIS-task-builder/tree/real-gis-datasets-v1/Benchmark/real_data_v1/experiments/revised_family10/runs/benchmark_150_consolidated/DPM_VAL_02), [DPM_VAL_05](https://github.com/Autonomous-GIS/GIS-task-builder/tree/real-gis-datasets-v1/Benchmark/real_data_v1/experiments/revised_family10/runs/benchmark_150_consolidated/DPM_VAL_05).

#### DPM_WRK — Multi-step Workflow Construction

**Builder allocation:** Compact targeted knowledge. **Practical emphasis:** Compact geographic-integration knowledge plus strong QA.

**Reusable modules:** Workflow integrity; Geographic boundaries & scale; Entities & observations.

**Knowledge to build in:** County/tract support, attribution of border-crossing features, avoiding shared-boundary inflation, preserving facility category and observation lineage, round-trip export audits.

**Construction-time policy:** Prepare the agent to integrate sources with different geographic and entity definitions, and keep separate checks for feature completeness, area accounting and category meaning.

**What the general agent can handle:** Routine GIS joins/exports require no expanded skill; the builder should prioritize integration checks before extra theoretical detail.

**Evidence and constraint:** Neither C1 nor C2 solved both cross-boundary inclusion and shared-edge double counting in DPM_WRK_02; C2 also misreported a facility type in DPM_WRK_03.
**Experimental signal:** C1 vs C0 6/8/1; C2 vs C0 10/3/2; C2 vs C1 5/8/2 (each out of 15 criterion judgments; values are Better/Unchanged/Worse). Direct C2–C1 **method selection**: 0/4/1 (out of five questions).

**Examples:** [DPM_WRK_02](https://github.com/Autonomous-GIS/GIS-task-builder/tree/real-gis-datasets-v1/Benchmark/real_data_v1/experiments/revised_family10/runs/benchmark_150_consolidated/DPM_WRK_02), [DPM_WRK_03](https://github.com/Autonomous-GIS/GIS-task-builder/tree/real-gis-datasets-v1/Benchmark/real_data_v1/experiments/revised_family10/runs/benchmark_150_consolidated/DPM_WRK_03), [DPM_WRK_05](https://github.com/Autonomous-GIS/GIS-task-builder/tree/real-gis-datasets-v1/Benchmark/real_data_v1/experiments/revised_family10/runs/benchmark_150_consolidated/DPM_WRK_05).

### FND — Fundamental GIS

#### FND_DIA — Diagnosis & Recovery

**Builder allocation:** Richer targeted knowledge. **Practical emphasis:** Focused geographic measurement knowledge plus checks.

**Reusable modules:** Measurement & denominators; Rasters & projections; Temporal comparability.

**Knowledge to build in:** Geographic denominators and aggregation meaning, pixel area versus pixel count, cross-grid support, observation-duration comparability, unverified physical units.

**Construction-time policy:** Give a fundamental GIS diagnosis agent knowledge to recognize when a numerically correct result measures a different geographic quantity from the intended one.

**What the general agent can handle:** Straightforward rank/join errors are within general capability. Add targeted measurement concepts because several failures were conceptual rather than coding faults.

**Evidence and constraint:** C1’s explicit spatial-support checks sometimes remained valuable; not every C2 process advantage represents a superior method.
**Experimental signal:** C1 vs C0 3/10/2; C2 vs C0 10/5/0; C2 vs C1 10/5/0 (each out of 15 criterion judgments; values are Better/Unchanged/Worse). Direct C2–C1 **method selection**: 2/3/0 (out of five questions).

**Examples:** [FND_DIA_02](https://github.com/Autonomous-GIS/GIS-task-builder/tree/real-gis-datasets-v1/Benchmark/real_data_v1/experiments/revised_family10/runs/benchmark_150_consolidated/FND_DIA_02), [FND_DIA_04](https://github.com/Autonomous-GIS/GIS-task-builder/tree/real-gis-datasets-v1/Benchmark/real_data_v1/experiments/revised_family10/runs/benchmark_150_consolidated/FND_DIA_04), [FND_DIA_05](https://github.com/Autonomous-GIS/GIS-task-builder/tree/real-gis-datasets-v1/Benchmark/real_data_v1/experiments/revised_family10/runs/benchmark_150_consolidated/FND_DIA_05).

#### FND_PAR — Assumptions & Parameter Reasoning

**Builder allocation:** Compact targeted knowledge. **Practical emphasis:** Compact GIS principles; optionally add validation tests.

**Reusable modules:** Parameter sensitivity; Geographic boundaries & scale; Rasters & projections.

**Knowledge to build in:** Buffer and overlay meaning, eligible feature classes, geometric shape metrics, slope units, proximity scale, sensitivity when different choices represent different constructs.

**Construction-time policy:** Supply a concise explanation of the parameter families used in fundamental GIS operations and the scientific quantity each parameter measures. Do not prescribe a single threshold or geometry policy.

**What the general agent can handle:** A concise skill already provided much of the observed benefit; detailed knowledge changed **none** of the five C1-versus-C2 method selections.

**Evidence and constraint:** Road-development “co-location” can legitimately be measured by different supports; a rule must not force one estimand in FND_PAR_04.
**Experimental signal:** C1 vs C0 10/4/1; C2 vs C0 12/3/0; C2 vs C1 6/9/0 (each out of 15 criterion judgments; values are Better/Unchanged/Worse). Direct C2–C1 **method selection**: 0/5/0 (out of five questions).

**Examples:** [FND_PAR_01](https://github.com/Autonomous-GIS/GIS-task-builder/tree/real-gis-datasets-v1/Benchmark/real_data_v1/experiments/revised_family10/runs/benchmark_150_consolidated/FND_PAR_01), [FND_PAR_03](https://github.com/Autonomous-GIS/GIS-task-builder/tree/real-gis-datasets-v1/Benchmark/real_data_v1/experiments/revised_family10/runs/benchmark_150_consolidated/FND_PAR_03), [FND_PAR_04](https://github.com/Autonomous-GIS/GIS-task-builder/tree/real-gis-datasets-v1/Benchmark/real_data_v1/experiments/revised_family10/runs/benchmark_150_consolidated/FND_PAR_04).

#### FND_SEL — Selection & Method Choice

**Builder allocation:** Richer targeted knowledge. **Practical emphasis:** Targeted geographic method knowledge, with safeguards.

**Reusable modules:** Measurement & denominators; Service/feature eligibility; Geographic boundaries & scale.

**Knowledge to build in:** Support-matched ratios and area, geographic eligibility of destinations, proper feature denominator, acceptable origin/geography proxies, source-versus-spatial membership.

**Construction-time policy:** Provide principles for choosing a GIS method that matches the study construct, including how eligibility, spatial support, and the meaning of proximity differ from an indiscriminate feature inventory.

**What the general agent can handle:** Common overlays can be run generally, but the selection of what to measure is often the substantive weakness.

**Evidence and constraint:** C2 selected all hospital types as primary access destinations in FND_SEL_01; C1’s acute-care restriction was scientifically more appropriate.
**Experimental signal:** C1 vs C0 5/8/2; C2 vs C0 12/2/1; C2 vs C1 9/4/2 (each out of 15 criterion judgments; values are Better/Unchanged/Worse). Direct C2–C1 **method selection**: 3/1/1 (out of five questions).

**Examples:** [FND_SEL_01](https://github.com/Autonomous-GIS/GIS-task-builder/tree/real-gis-datasets-v1/Benchmark/real_data_v1/experiments/revised_family10/runs/benchmark_150_consolidated/FND_SEL_01), [FND_SEL_02](https://github.com/Autonomous-GIS/GIS-task-builder/tree/real-gis-datasets-v1/Benchmark/real_data_v1/experiments/revised_family10/runs/benchmark_150_consolidated/FND_SEL_02), [FND_SEL_04](https://github.com/Autonomous-GIS/GIS-task-builder/tree/real-gis-datasets-v1/Benchmark/real_data_v1/experiments/revised_family10/runs/benchmark_150_consolidated/FND_SEL_04).

#### FND_VAL — Validation & Verification

**Builder allocation:** Compact targeted knowledge. **Practical emphasis:** General GIS methods plus targeted spatial verification.

**Reusable modules:** GIS algorithm testing; Geographic boundaries & scale.

**Knowledge to build in:** Independent distance/geographic-unit checks, input/output partition conservation, geometry topology tests, known-unit uncertainty, completeness of nearest candidates.

**Construction-time policy:** Use a reusable GIS verification toolkit rather than a new method-selection curriculum; teach what a spatial QA test establishes and cannot establish.

**What the general agent can handle:** In all five direct C2–C1 comparisons, method selection was unchanged. Improvement concentrated in executed checks and documentation.

**Evidence and constraint:** Matching calculated outputs is not independent validation of source accuracy or geographic relevance.
**Experimental signal:** C1 vs C0 8/7/0; C2 vs C0 11/4/0; C2 vs C1 5/10/0 (each out of 15 criterion judgments; values are Better/Unchanged/Worse). Direct C2–C1 **method selection**: 0/5/0 (out of five questions).

**Examples:** [FND_VAL_01](https://github.com/Autonomous-GIS/GIS-task-builder/tree/real-gis-datasets-v1/Benchmark/real_data_v1/experiments/revised_family10/runs/benchmark_150_consolidated/FND_VAL_01), [FND_VAL_03](https://github.com/Autonomous-GIS/GIS-task-builder/tree/real-gis-datasets-v1/Benchmark/real_data_v1/experiments/revised_family10/runs/benchmark_150_consolidated/FND_VAL_03), [FND_VAL_05](https://github.com/Autonomous-GIS/GIS-task-builder/tree/real-gis-datasets-v1/Benchmark/real_data_v1/experiments/revised_family10/runs/benchmark_150_consolidated/FND_VAL_05).

#### FND_WRK — Multi-step Workflow Construction

**Builder allocation:** General agent + shared checks. **Practical emphasis:** General GIS methods plus reproducible workflow checks.

**Reusable modules:** Workflow integrity; GIS algorithm testing.

**Knowledge to build in:** Source definition, ordering of joins/overlays, preserving counts, intermediate-footprint checks, separately reporting numerical and geographic uncertainty.

**Construction-time policy:** Treat workflow reproducibility and auditable intermediate geographic units as default agent capabilities; do not enlarge the basic method syllabus unless other responsibilities warrant it.

**What the general agent can handle:** All C1/C2 method choices matched C0 across these five questions; C2 improved execution checking rather than inventing better base algorithms.

**Evidence and constraint:** Good workflow QA is still required even if the method is ordinary; “general” must not mean unverified.
**Experimental signal:** C1 vs C0 6/8/1; C2 vs C0 9/6/0; C2 vs C1 4/11/0 (each out of 15 criterion judgments; values are Better/Unchanged/Worse). Direct C2–C1 **method selection**: 0/5/0 (out of five questions).

**Examples:** [FND_WRK_01](https://github.com/Autonomous-GIS/GIS-task-builder/tree/real-gis-datasets-v1/Benchmark/real_data_v1/experiments/revised_family10/runs/benchmark_150_consolidated/FND_WRK_01), [FND_WRK_03](https://github.com/Autonomous-GIS/GIS-task-builder/tree/real-gis-datasets-v1/Benchmark/real_data_v1/experiments/revised_family10/runs/benchmark_150_consolidated/FND_WRK_03), [FND_WRK_05](https://github.com/Autonomous-GIS/GIS-task-builder/tree/real-gis-datasets-v1/Benchmark/real_data_v1/experiments/revised_family10/runs/benchmark_150_consolidated/FND_WRK_05).

### PRG — Programming & Automation

#### PRG_DIA — Diagnosis & Recovery

**Builder allocation:** Richer targeted knowledge. **Practical emphasis:** Focused geographic algorithm knowledge plus independent tests.

**Reusable modules:** GIS algorithm testing; Rasters & projections; Geographic boundaries & scale.

**Knowledge to build in:** Spatial partition semantics, cell-area weighting, native raster block and edge rules, representative-point semantics, geodesic versus projected distance.

**Construction-time policy:** Teach the difference between computational equivalence and geographic equivalence. Require tests against a direct spatial reference or a small geometry with known output.

**What the general agent can handle:** Ordinary debugging is general-purpose; geographic operations need focused principles when an optimized algorithm could silently change the measured quantity.

**Evidence and constraint:** C2’s whole-feature anchor-tile allocation in PRG_DIA_01 was computationally coherent but did **not** represent actual road length within each tile.
**Experimental signal:** C1 vs C0 6/8/1; C2 vs C0 11/3/1; C2 vs C1 7/5/3 (each out of 15 criterion judgments; values are Better/Unchanged/Worse). Direct C2–C1 **method selection**: 2/2/1 (out of five questions).

**Examples:** [PRG_DIA_01](https://github.com/Autonomous-GIS/GIS-task-builder/tree/real-gis-datasets-v1/Benchmark/real_data_v1/experiments/revised_family10/runs/benchmark_150_consolidated/PRG_DIA_01), [PRG_DIA_02](https://github.com/Autonomous-GIS/GIS-task-builder/tree/real-gis-datasets-v1/Benchmark/real_data_v1/experiments/revised_family10/runs/benchmark_150_consolidated/PRG_DIA_02), [PRG_DIA_03](https://github.com/Autonomous-GIS/GIS-task-builder/tree/real-gis-datasets-v1/Benchmark/real_data_v1/experiments/revised_family10/runs/benchmark_150_consolidated/PRG_DIA_03).

#### PRG_PAR — Assumptions & Parameter Reasoning

**Builder allocation:** General agent + shared checks. **Practical emphasis:** General algorithms plus parameter-aware test patterns.

**Reusable modules:** GIS algorithm testing; Parameter sensitivity.

**Knowledge to build in:** Parameter semantics for origins, units, resampling, geometry boundary predicates and raster inclusion; synthetic fixtures, sensitivity and independent reference calculations.

**Construction-time policy:** Give the programming agent a small suite of geographic parameter test patterns, not a lengthy additional method-selection skill.

**What the general agent can handle:** Four of five C2-versus-C1 method selections were unchanged; C2’s main edge was running clearer tests and explaining effects.

**Evidence and constraint:** Changing a distance origin or threshold changes the question, not just the implementation (PRG_PAR_01).
**Experimental signal:** C1 vs C0 4/10/1; C2 vs C0 11/4/0; C2 vs C1 7/8/0 (each out of 15 criterion judgments; values are Better/Unchanged/Worse). Direct C2–C1 **method selection**: 1/4/0 (out of five questions).

**Examples:** [PRG_PAR_01](https://github.com/Autonomous-GIS/GIS-task-builder/tree/real-gis-datasets-v1/Benchmark/real_data_v1/experiments/revised_family10/runs/benchmark_150_consolidated/PRG_PAR_01), [PRG_PAR_04](https://github.com/Autonomous-GIS/GIS-task-builder/tree/real-gis-datasets-v1/Benchmark/real_data_v1/experiments/revised_family10/runs/benchmark_150_consolidated/PRG_PAR_04), [PRG_PAR_05](https://github.com/Autonomous-GIS/GIS-task-builder/tree/real-gis-datasets-v1/Benchmark/real_data_v1/experiments/revised_family10/runs/benchmark_150_consolidated/PRG_PAR_05).

#### PRG_SEL — Selection & Method Choice

**Builder allocation:** General agent + shared checks. **Practical emphasis:** General programming and GIS methods; no routine deep skill.

**Reusable modules:** GIS algorithm testing; Workflow integrity.

**Knowledge to build in:** Reusable algorithmic patterns: spatial indexing, chunked reads, valid-pixel denominators, deterministic ties and bounded memory. Keep them in the agent’s general engineering toolkit.

**Construction-time policy:** Use standard algorithm-selection capability and basic profiling/testing. Do not add a rich domain skill solely because the job is geospatial programming.

**What the general agent can handle:** C2 showed **no method-selection advantage over C1 in any of five cases**, and one process regression; basic design was already established by C1 and often C0.

**Evidence and constraint:** A simple skill still improved implementation in some runs relative to C0; this is not evidence that testing or performance engineering are unnecessary.
**Experimental signal:** C1 vs C0 7/7/1; C2 vs C0 9/6/0; C2 vs C1 2/12/1 (each out of 15 criterion judgments; values are Better/Unchanged/Worse). Direct C2–C1 **method selection**: 0/5/0 (out of five questions).

**Examples:** [PRG_SEL_01](https://github.com/Autonomous-GIS/GIS-task-builder/tree/real-gis-datasets-v1/Benchmark/real_data_v1/experiments/revised_family10/runs/benchmark_150_consolidated/PRG_SEL_01), [PRG_SEL_02](https://github.com/Autonomous-GIS/GIS-task-builder/tree/real-gis-datasets-v1/Benchmark/real_data_v1/experiments/revised_family10/runs/benchmark_150_consolidated/PRG_SEL_02), [PRG_SEL_04](https://github.com/Autonomous-GIS/GIS-task-builder/tree/real-gis-datasets-v1/Benchmark/real_data_v1/experiments/revised_family10/runs/benchmark_150_consolidated/PRG_SEL_04).

#### PRG_VAL — Validation & Verification

**Builder allocation:** Compact targeted knowledge. **Practical emphasis:** Focused geographic software-testing knowledge.

**Reusable modules:** GIS algorithm testing; Scientific reporting.

**Knowledge to build in:** Cross-representation invariants, synthetic geometry and raster fixtures, mutation tests, spatial reference comparisons, projection/footprint/identity correctness.

**Construction-time policy:** Equip the programming agent to test whether implementations preserve geographic meaning, not merely whether code executes and totals appear plausible.

**What the general agent can handle:** The general agent can write routine tests; the observed gains concerned geographic-specific test coverage and the strength of QA evidence.

**Evidence and constraint:** C1 sometimes matched C2 in validation method; richer tests should be selected for what they reveal rather than their number.
**Experimental signal:** C1 vs C0 6/7/2; C2 vs C0 13/2/0; C2 vs C1 7/8/0 (each out of 15 criterion judgments; values are Better/Unchanged/Worse). Direct C2–C1 **method selection**: 1/4/0 (out of five questions).

**Examples:** [PRG_VAL_01](https://github.com/Autonomous-GIS/GIS-task-builder/tree/real-gis-datasets-v1/Benchmark/real_data_v1/experiments/revised_family10/runs/benchmark_150_consolidated/PRG_VAL_01), [PRG_VAL_03](https://github.com/Autonomous-GIS/GIS-task-builder/tree/real-gis-datasets-v1/Benchmark/real_data_v1/experiments/revised_family10/runs/benchmark_150_consolidated/PRG_VAL_03), [PRG_VAL_05](https://github.com/Autonomous-GIS/GIS-task-builder/tree/real-gis-datasets-v1/Benchmark/real_data_v1/experiments/revised_family10/runs/benchmark_150_consolidated/PRG_VAL_05).

#### PRG_WRK — Multi-step Workflow Construction

**Builder allocation:** Compact targeted knowledge. **Practical emphasis:** General GIS method selection plus stronger workflow QA.

**Reusable modules:** Workflow integrity; GIS algorithm testing; Rasters & projections.

**Knowledge to build in:** Rebuild scripts, bounded rasters, output read-back, consistent unit/provenance metadata, synthetic derivative tests and source-to-output count reconciliation.

**Construction-time policy:** Include software reproducibility and scientific QA as shared construction-time capabilities. Extend the GIS concept base only for operations whose semantics the agent might otherwise change.

**What the general agent can handle:** All five C2-versus-C1 method selections were unchanged; C2 improvements concentrated on tests and reporting.

**Evidence and constraint:** C2’s better process is not proof that more geographic theory was necessary; reproducibility and stronger controls can explain much of the difference.
**Experimental signal:** C1 vs C0 9/6/0; C2 vs C0 12/3/0; C2 vs C1 7/8/0 (each out of 15 criterion judgments; values are Better/Unchanged/Worse). Direct C2–C1 **method selection**: 0/5/0 (out of five questions).

**Examples:** [PRG_WRK_01](https://github.com/Autonomous-GIS/GIS-task-builder/tree/real-gis-datasets-v1/Benchmark/real_data_v1/experiments/revised_family10/runs/benchmark_150_consolidated/PRG_WRK_01), [PRG_WRK_02](https://github.com/Autonomous-GIS/GIS-task-builder/tree/real-gis-datasets-v1/Benchmark/real_data_v1/experiments/revised_family10/runs/benchmark_150_consolidated/PRG_WRK_02), [PRG_WRK_04](https://github.com/Autonomous-GIS/GIS-task-builder/tree/real-gis-datasets-v1/Benchmark/real_data_v1/experiments/revised_family10/runs/benchmark_150_consolidated/PRG_WRK_04).

### SAM — Spatial Analysis & Modeling

#### SAM_DIA — Diagnosis & Recovery

**Builder allocation:** Compact targeted knowledge. **Practical emphasis:** Concise spatial-analysis knowledge; do not automatically expand.

**Reusable modules:** Spatial inference; Measurement & denominators; Geographic boundaries & scale.

**Knowledge to build in:** Spatial units and denominators, line/area attribution, time-aligned series, adjacency versus proximity, spatial statistical diagnosis and checks of misleading aggregated patterns.

**Construction-time policy:** Give the agent a short scientific diagnostic vocabulary and examples of how geographic constructs differ. Use a separate general QA capability for checking numeric implementation.

**What the general agent can handle:** C1 already improved substantially over C0. C2 and C1 were unchanged on **13 of 15 criteria**, with no clear richer-skill method benefit.

**Evidence and constraint:** The data support “compact knowledge is usually enough” more than either “no knowledge” or “rich knowledge is always better”.
**Experimental signal:** C1 vs C0 12/3/0; C2 vs C0 12/3/0; C2 vs C1 1/13/1 (each out of 15 criterion judgments; values are Better/Unchanged/Worse). Direct C2–C1 **method selection**: 0/4/1 (out of five questions).

**Examples:** [SAM_DIA_01](https://github.com/Autonomous-GIS/GIS-task-builder/tree/real-gis-datasets-v1/Benchmark/real_data_v1/experiments/revised_family10/runs/benchmark_150_consolidated/SAM_DIA_01), [SAM_DIA_02](https://github.com/Autonomous-GIS/GIS-task-builder/tree/real-gis-datasets-v1/Benchmark/real_data_v1/experiments/revised_family10/runs/benchmark_150_consolidated/SAM_DIA_02), [SAM_DIA_05](https://github.com/Autonomous-GIS/GIS-task-builder/tree/real-gis-datasets-v1/Benchmark/real_data_v1/experiments/revised_family10/runs/benchmark_150_consolidated/SAM_DIA_05).

#### SAM_PAR — Assumptions & Parameter Reasoning

**Builder allocation:** Richer targeted knowledge. **Practical emphasis:** Targeted, richer spatial parameter knowledge.

**Reusable modules:** Parameter sensitivity; Geographic boundaries & scale; Service/feature eligibility.

**Knowledge to build in:** Spatial support and scale, external rings versus inclusive buffers, service eligibility, road inventory choice, topology, bandwidth, spatial dependence and sensitivity meaning.

**Construction-time policy:** Build explicit knowledge of how alternative spatial parameters change the estimand and how geographic conclusions can be stress-tested across defensible alternatives.

**What the general agent can handle:** General parameter choice is a starting point, but C2 repeatedly improved the problem-solving process and some method decisions compared with C1.

**Evidence and constraint:** C1’s *external* neighborhood rings more directly isolated surrounding context than C2’s inclusive buffers in SAM_PAR_05; do not promote one generic buffer recipe.
**Experimental signal:** C1 vs C0 9/5/1; C2 vs C0 12/3/0; C2 vs C1 10/4/1 (each out of 15 criterion judgments; values are Better/Unchanged/Worse). Direct C2–C1 **method selection**: 3/1/1 (out of five questions).

**Examples:** [SAM_PAR_02](https://github.com/Autonomous-GIS/GIS-task-builder/tree/real-gis-datasets-v1/Benchmark/real_data_v1/experiments/revised_family10/runs/benchmark_150_consolidated/SAM_PAR_02), [SAM_PAR_04](https://github.com/Autonomous-GIS/GIS-task-builder/tree/real-gis-datasets-v1/Benchmark/real_data_v1/experiments/revised_family10/runs/benchmark_150_consolidated/SAM_PAR_04), [SAM_PAR_05](https://github.com/Autonomous-GIS/GIS-task-builder/tree/real-gis-datasets-v1/Benchmark/real_data_v1/experiments/revised_family10/runs/benchmark_150_consolidated/SAM_PAR_05).

#### SAM_SEL — Selection & Method Choice

**Builder allocation:** Compact targeted knowledge. **Practical emphasis:** Concise spatial-model interpretation with strong method guardrails.

**Reusable modules:** Spatial inference; Measurement & denominators; Service/feature eligibility.

**Knowledge to build in:** Study construct versus spatial statistic, shared-denominator artifacts, geographic units, local/global spatial association, spatial weights and when descriptive results are sufficient.

**Construction-time policy:** Teach the agent how to choose the simplest spatial model that tests the actual geographic claim. Richer inference should be optional and justified, not a default sign of expertise.

**What the general agent can handle:** C2 showed **no method gain over C0** in these five questions and was worse than C1 in some scientific reporting; general/common statistical method selection often sufficed.

**Evidence and constraint:** In SAM_SEL_02, C1 correctly examined the common land-area denominator while C2 emphasized an apparently strong but potentially denominator-driven correlation.
**Experimental signal:** C1 vs C0 7/7/1; C2 vs C0 8/5/2; C2 vs C1 3/9/3 (each out of 15 criterion judgments; values are Better/Unchanged/Worse). Direct C2–C1 **method selection**: 1/3/1 (out of five questions).

**Examples:** [SAM_SEL_01](https://github.com/Autonomous-GIS/GIS-task-builder/tree/real-gis-datasets-v1/Benchmark/real_data_v1/experiments/revised_family10/runs/benchmark_150_consolidated/SAM_SEL_01), [SAM_SEL_02](https://github.com/Autonomous-GIS/GIS-task-builder/tree/real-gis-datasets-v1/Benchmark/real_data_v1/experiments/revised_family10/runs/benchmark_150_consolidated/SAM_SEL_02), [SAM_SEL_05](https://github.com/Autonomous-GIS/GIS-task-builder/tree/real-gis-datasets-v1/Benchmark/real_data_v1/experiments/revised_family10/runs/benchmark_150_consolidated/SAM_SEL_05).

#### SAM_VAL — Validation & Verification

**Builder allocation:** Richer targeted knowledge. **Practical emphasis:** Focused spatial-inference validation and sensitivity knowledge.

**Reusable modules:** Spatial inference; Parameter sensitivity; GIS algorithm testing.

**Knowledge to build in:** Contiguity versus distance weights, permutation inference, small-denominator instability, multiple testing, representative-origin uncertainty, projection/distance robustness.

**Construction-time policy:** Give the agent concrete concepts for validating *geographic* inference: alternative spatial weights, plausible data exclusions, robust denominators and conservative interpretation.

**What the general agent can handle:** The general agent can compute standard summaries; specialist knowledge is most defensible where validation needs to challenge substantive spatial assumptions.

**Evidence and constraint:** C1 had stronger weight/topology breadth than C2 in SAM_VAL_05; alternative tests must fit the claim.
**Experimental signal:** C1 vs C0 4/9/2; C2 vs C0 10/4/1; C2 vs C1 7/6/2 (each out of 15 criterion judgments; values are Better/Unchanged/Worse). Direct C2–C1 **method selection**: 2/2/1 (out of five questions).

**Examples:** [SAM_VAL_03](https://github.com/Autonomous-GIS/GIS-task-builder/tree/real-gis-datasets-v1/Benchmark/real_data_v1/experiments/revised_family10/runs/benchmark_150_consolidated/SAM_VAL_03), [SAM_VAL_04](https://github.com/Autonomous-GIS/GIS-task-builder/tree/real-gis-datasets-v1/Benchmark/real_data_v1/experiments/revised_family10/runs/benchmark_150_consolidated/SAM_VAL_04), [SAM_VAL_05](https://github.com/Autonomous-GIS/GIS-task-builder/tree/real-gis-datasets-v1/Benchmark/real_data_v1/experiments/revised_family10/runs/benchmark_150_consolidated/SAM_VAL_05).

#### SAM_WRK — Multi-step Workflow Construction

**Builder allocation:** Richer targeted knowledge. **Practical emphasis:** Targeted, richer spatial-analysis knowledge plus checks.

**Reusable modules:** Spatial inference; Rasters & projections; Geographic boundaries & scale.

**Knowledge to build in:** Joining spatial/attribute supports, nonwater denominators, correct slope derivatives, cross-boundary influence, geometry/topology, screening sensitivity and reproducible inference.

**Construction-time policy:** Prepare the agent to carry a coherent geographic estimand through a multi-stage spatial analysis, including decisions that link measurement, spatial modeling and interpretation.

**What the general agent can handle:** An ordinary workflow engine can handle isolated steps. C2 demonstrated repeated improvements in how those steps were scientifically connected.

**Evidence and constraint:** Avoid treating richer knowledge as a universal winner: eligibility and support choices must remain tailored to the agent’s stated responsibilities.
**Experimental signal:** C1 vs C0 8/7/0; C2 vs C0 13/2/0; C2 vs C1 11/4/0 (each out of 15 criterion judgments; values are Better/Unchanged/Worse). Direct C2–C1 **method selection**: 3/2/0 (out of five questions).

**Examples:** [SAM_WRK_01](https://github.com/Autonomous-GIS/GIS-task-builder/tree/real-gis-datasets-v1/Benchmark/real_data_v1/experiments/revised_family10/runs/benchmark_150_consolidated/SAM_WRK_01), [SAM_WRK_02](https://github.com/Autonomous-GIS/GIS-task-builder/tree/real-gis-datasets-v1/Benchmark/real_data_v1/experiments/revised_family10/runs/benchmark_150_consolidated/SAM_WRK_02), [SAM_WRK_04](https://github.com/Autonomous-GIS/GIS-task-builder/tree/real-gis-datasets-v1/Benchmark/real_data_v1/experiments/revised_family10/runs/benchmark_150_consolidated/SAM_WRK_04).

### VAI — Validation & Interpretation

#### VAI_DIA — Diagnosis & Recovery

**Builder allocation:** Compact targeted knowledge. **Practical emphasis:** Focused scientific diagnosis and evidence-meaning knowledge.

**Reusable modules:** Geographic boundaries & scale; Temporal comparability; Scientific reporting.

**Knowledge to build in:** Incompatible observation streams, administrative/spatial footprint disagreement, actual versus labelled road coverage, source-geography vintage, limits of geographic comparison.

**Construction-time policy:** Teach how apparent inconsistencies can arise from different geographic supports, observation definitions or analytical populations; require diagnosis rather than forcing reconciliation.

**What the general agent can handle:** Basic diagnostic methods were often already appropriate. C2’s improvements were mainly in finding overlooked support differences and explaining consequences.

**Evidence and constraint:** C1’s matched monitoring-period analysis in VAI_DIA_02 offered a valid, complementary focus; richer duration auditing did not negate it.
**Experimental signal:** C1 vs C0 8/4/3; C2 vs C0 10/5/0; C2 vs C1 7/8/0 (each out of 15 criterion judgments; values are Better/Unchanged/Worse). Direct C2–C1 **method selection**: 1/4/0 (out of five questions).

**Examples:** [VAI_DIA_02](https://github.com/Autonomous-GIS/GIS-task-builder/tree/real-gis-datasets-v1/Benchmark/real_data_v1/experiments/revised_family10/runs/benchmark_150_consolidated/VAI_DIA_02), [VAI_DIA_03](https://github.com/Autonomous-GIS/GIS-task-builder/tree/real-gis-datasets-v1/Benchmark/real_data_v1/experiments/revised_family10/runs/benchmark_150_consolidated/VAI_DIA_03), [VAI_DIA_04](https://github.com/Autonomous-GIS/GIS-task-builder/tree/real-gis-datasets-v1/Benchmark/real_data_v1/experiments/revised_family10/runs/benchmark_150_consolidated/VAI_DIA_04).

#### VAI_PAR — Assumptions & Parameter Reasoning

**Builder allocation:** Compact targeted knowledge. **Practical emphasis:** Compact interpretation knowledge plus sensitivity design.

**Reusable modules:** Measurement & denominators; Parameter sensitivity; Service/feature eligibility.

**Knowledge to build in:** Eligible denominator, service/type scope, missing capacity, alternative buffer thresholds, water-versus-land shares, statistical support and sensitivity scenarios.

**Construction-time policy:** Give the agent knowledge to interpret what a parameter/denominator implies for the population or phenomenon being described; make alternative defensible scenarios legible.

**What the general agent can handle:** All five C2-versus-C1 **method choices were unchanged**. The richer skill mainly improved the breadth of checks and interpretation, not the base method.

**Evidence and constraint:** C1’s acute-only capacity sensitivity and C2’s missing-bed-imputation sensitivity answer different uncertainties (VAI_PAR_05).
**Experimental signal:** C1 vs C0 8/7/0; C2 vs C0 12/3/0; C2 vs C1 7/8/0 (each out of 15 criterion judgments; values are Better/Unchanged/Worse). Direct C2–C1 **method selection**: 0/5/0 (out of five questions).

**Examples:** [VAI_PAR_01](https://github.com/Autonomous-GIS/GIS-task-builder/tree/real-gis-datasets-v1/Benchmark/real_data_v1/experiments/revised_family10/runs/benchmark_150_consolidated/VAI_PAR_01), [VAI_PAR_02](https://github.com/Autonomous-GIS/GIS-task-builder/tree/real-gis-datasets-v1/Benchmark/real_data_v1/experiments/revised_family10/runs/benchmark_150_consolidated/VAI_PAR_02), [VAI_PAR_05](https://github.com/Autonomous-GIS/GIS-task-builder/tree/real-gis-datasets-v1/Benchmark/real_data_v1/experiments/revised_family10/runs/benchmark_150_consolidated/VAI_PAR_05).

#### VAI_SEL — Selection & Method Choice

**Builder allocation:** Richer targeted knowledge. **Practical emphasis:** Focused domain-eligibility and observation-support knowledge.

**Reusable modules:** Service/feature eligibility; Temporal comparability; Spatial inference.

**Knowledge to build in:** Which facilities serve which functions, comparable monitoring channels, geographic scope, representativeness of point proxies, spatial inference versus descriptive comparison.

**Construction-time policy:** Prepare the agent to select evidence appropriate to a scientific claim: a hospital inventory is not general acute-care access, and monitoring streams are not interchangeable observations.

**What the general agent can handle:** Ordinary selection algorithms are general; the scientifically defensible **eligible population of sites/measurements** often needs domain knowledge.

**Evidence and constraint:** C1 chose an overly broad hospital set in VAI_SEL_01; other runs mixed measurement durations despite added skills (VAI_SEL_04).
**Experimental signal:** C1 vs C0 7/5/3; C2 vs C0 11/3/1; C2 vs C1 7/8/0 (each out of 15 criterion judgments; values are Better/Unchanged/Worse). Direct C2–C1 **method selection**: 2/3/0 (out of five questions).

**Examples:** [VAI_SEL_01](https://github.com/Autonomous-GIS/GIS-task-builder/tree/real-gis-datasets-v1/Benchmark/real_data_v1/experiments/revised_family10/runs/benchmark_150_consolidated/VAI_SEL_01), [VAI_SEL_02](https://github.com/Autonomous-GIS/GIS-task-builder/tree/real-gis-datasets-v1/Benchmark/real_data_v1/experiments/revised_family10/runs/benchmark_150_consolidated/VAI_SEL_02), [VAI_SEL_04](https://github.com/Autonomous-GIS/GIS-task-builder/tree/real-gis-datasets-v1/Benchmark/real_data_v1/experiments/revised_family10/runs/benchmark_150_consolidated/VAI_SEL_04).

#### VAI_VAL — Validation & Verification

**Builder allocation:** Richer targeted knowledge. **Practical emphasis:** Focused scientific-validity and geographic-inference checks.

**Reusable modules:** Spatial inference; Scientific reporting; GIS algorithm testing.

**Knowledge to build in:** Spatial sample representativeness, observation eligibility/coverage, topology robustness, independent distance checks, physical exposure versus proximity bounds.

**Construction-time policy:** Provide knowledge about what constitutes scientifically valid spatial evidence, and pair it with checks capable of falsifying an overly broad conclusion.

**What the general agent can handle:** The general agent can produce the initial measure; the added capability is deciding whether that measure supports the claimed inference.

**Evidence and constraint:** Global statistical robustness does not imply stable local clusters, and monitor proximity does not measure personal exposure.
**Experimental signal:** C1 vs C0 8/6/1; C2 vs C0 12/3/0; C2 vs C1 7/8/0 (each out of 15 criterion judgments; values are Better/Unchanged/Worse). Direct C2–C1 **method selection**: 2/3/0 (out of five questions).

**Examples:** [VAI_VAL_01](https://github.com/Autonomous-GIS/GIS-task-builder/tree/real-gis-datasets-v1/Benchmark/real_data_v1/experiments/revised_family10/runs/benchmark_150_consolidated/VAI_VAL_01), [VAI_VAL_02](https://github.com/Autonomous-GIS/GIS-task-builder/tree/real-gis-datasets-v1/Benchmark/real_data_v1/experiments/revised_family10/runs/benchmark_150_consolidated/VAI_VAL_02), [VAI_VAL_04](https://github.com/Autonomous-GIS/GIS-task-builder/tree/real-gis-datasets-v1/Benchmark/real_data_v1/experiments/revised_family10/runs/benchmark_150_consolidated/VAI_VAL_04).

#### VAI_WRK — Multi-step Workflow Construction

**Builder allocation:** Richer targeted knowledge. **Practical emphasis:** Targeted, richer cross-scale interpretation knowledge.

**Reusable modules:** Geographic boundaries & scale; Workflow integrity; Measurement & denominators.

**Knowledge to build in:** Separating county and tract support, inventory versus access, nonwater raster support, geographic gap decomposition, reporting incompatible but valid regional metrics.

**Construction-time policy:** Equip the agent to integrate several geographic claims without assuming that different footprints or denominators must reconcile into one number.

**What the general agent can handle:** General GIS calculation is adequate for many component steps; richer geographic reasoning becomes valuable when interpreting their disagreements.

**Evidence and constraint:** C1 forced tract and county developed area into equality in VAI_WRK_04 despite genuine unmatched geographic footprints; C2 preserved the mismatch.
**Experimental signal:** C1 vs C0 7/5/3; C2 vs C0 13/2/0; C2 vs C1 8/7/0 (each out of 15 criterion judgments; values are Better/Unchanged/Worse). Direct C2–C1 **method selection**: 2/3/0 (out of five questions).

**Examples:** [VAI_WRK_01](https://github.com/Autonomous-GIS/GIS-task-builder/tree/real-gis-datasets-v1/Benchmark/real_data_v1/experiments/revised_family10/runs/benchmark_150_consolidated/VAI_WRK_01), [VAI_WRK_04](https://github.com/Autonomous-GIS/GIS-task-builder/tree/real-gis-datasets-v1/Benchmark/real_data_v1/experiments/revised_family10/runs/benchmark_150_consolidated/VAI_WRK_04), [VAI_WRK_05](https://github.com/Autonomous-GIS/GIS-task-builder/tree/real-gis-datasets-v1/Benchmark/real_data_v1/experiments/revised_family10/runs/benchmark_150_consolidated/VAI_WRK_05).

## 5. A reusable knowledge library, not 30 separate skill files

The builder can assemble **small reusable knowledge modules** from the categories above. The module catalog below is a proposed *organization* of the observed mechanisms, not an independently measured optimum. Modules are scientific concepts and method tradeoffs, not rigid sequences.

| Reusable module | What knowledge it contains | Most relevant responsibility categories |
|---|---|---|
| **Measurement & denominators** | Define the quantity being measured, geographic population, numerator, denominator, weighting and observation support. Contrast rates, totals, ratios of sums, averages of ratios and spurious shared-denominator associations. | CAR_SEL, FND_DIA, FND_SEL, SAM_SEL, VAI_PAR |
| **Geographic boundaries & scale** | Understand attribute versus geometric membership, clipped versus assigned features, boundary overlap/gaps, neighboring influence, MAUP and geographic scale. Distinguish reporting geography from search geography. | CAR_DIA, DPM_WRK, SAM_PAR, SAM_WRK, VAI_WRK |
| **Rasters & projections** | Know raster grid/cell area, continuous versus categorical resampling, center/all-touched/fractional support, metric CRS versus area preservation, distance versus slope gradients and unknown vertical units. | FND_DIA, FND_PAR, PRG_DIA, SAM_WRK |
| **Entities & observations** | Distinguish source rows, physical entities, sites, channels, site-days, geometric duplicates and administrative labels. Preserve row lineage and unresolved conflicts instead of inventing certainty. | DPM_DIA, DPM_SEL, DPM_WRK |
| **Service/feature eligibility** | Differentiate functional facility types, road classes, status, known versus missing capacities, source inventory versus service accessibility and eligible observation groups. | CAR_SEL, FND_SEL, SAM_PAR, VAI_SEL |
| **Temporal comparability** | Understand survey/support periods, site and stream identity, hourly versus daily measurements, sparse/matched panels, extreme-event effects and aggregation weighting. | CAR_PAR, DPM_PAR, VAI_DIA, VAI_SEL |
| **Map meaning & design** | Distinguish counts from rates, zero from unknown, sites from surfaces, class breaks and equal-interval/rank maps, map illumination and the limits of visual prominence. | CAR_DIA, CAR_PAR, CAR_SEL, CAR_WRK |
| **Parameter sensitivity** | Explain defensible distance thresholds, buffer versus external ring, representative points, adjacency matrices, shape metrics, classification changes and parameter-induced changes in construct. | FND_PAR, PRG_PAR, SAM_PAR, SAM_VAL, VAI_PAR |
| **Spatial inference** | Understand spatial dependence, global versus local clustering, permutation/null assumptions, multiple testing, rate instability, observational association versus causality and exposure versus proximity. | SAM_DIA, SAM_SEL, SAM_VAL, VAI_VAL |
| **GIS algorithm testing** | Use known-geometry fixtures, independent spatial references, boundary/cell edge checks, conservation, projection/distance tolerance, data mutation tests, resource profiling and reliable read-back. | DPM_VAL, FND_VAL, PRG_DIA, PRG_SEL, PRG_VAL, PRG_WRK |
| **Workflow integrity** | Keep each stage’s entity, geometry and measurement meaning intact; verify joins and buffers, retain alternative geographic support, record source provenance and reproduce tables/maps from saved workflows. | CAR_WRK, DPM_WRK, FND_WRK, SAM_WRK, VAI_WRK |
| **Scientific reporting** | Link every reported statistic to its population, spatial support, unit, eligible data and quality checks; distinguish observed versus inferred quantities and genuine uncertainty versus unverifiable metadata. | All task families and reasoning types (shared capability) |

**Assembly rule:** Identify the responsibilities implied by the requested agent → assign family and reasoning type for each → read those category policies → take the **nonredundant union** of knowledge modules → keep the final agent skill concise, emphasizing principles that change choices. Include a shared validation/reporting foundation in all agents; allocate deeper geographic concepts only where the responsibility matrix supports them. The same module may serve multiple responsibilities.

**What to do when only family and reasoning are known:** Apply the category’s *default* capability package. This is a readiness decision, not a prediction about the future data. If the builder knows more from the agent’s declared scope (for example, “hospital accessibility” or “raster processing”), it may choose the corresponding subset of a module. If it knows nothing more, preserve a short set of broadly applicable alternatives rather than pretending to know the future method.

## Agent Builder procedure

1. **Identify responsibilities.** From the request for an agent, describe the kinds of work the agent is expected to do—such as measure proximity, select a suitable spatial model, validate geographic joins, or explain a map. This is possible before a concrete dataset arrives.
2. **Map responsibilities to the 30 categories.** One agent may cover multiple families and reasoning types. Do not assign a category solely because a future task *might* have an error.
3. **Consult the corresponding policies.** Decide which geographic principles are needed, which parts of the job remain general-purpose, and which checks should be built into normal agent operations.
4. **Assemble a compact skill.** Merge shared knowledge without repetition; emphasize relevant theories, alternative methods, assumptions and error modes. Do not prescribe specific thresholds, data fields, file paths or a fixed workflow for unseen inputs.
5. **Equip verification separately.** Provide test and scientific-reporting capabilities where comparisons show those are the real gains; they need not be counted as additional domain-theory skills.
6. **Evaluate the built agent on unseen tasks.** Compare its geographic decisions with the general baseline and a simple-skill version; refine category defaults using results that did not generate the policies.

### Example: constructing an agent for spatial accessibility

Suppose the user asks for an agent capable of analyzing access to services. Before any specific inputs exist, the builder can identify likely responsibilities: define eligible services, select origins and distance/catchment measures, evaluate scale choices, and validate interpretation. It could therefore draw on **FND_SEL**, **SAM_PAR**, **SAM_VAL**, and **VAI_SEL**, with mapping or programming categories only if the agent is also expected to make maps or software tools. It would include knowledge about functional service eligibility, straight-line versus network travel, spatial support, boundary effects, distance thresholds, and uncertainty of area representatives. **It would not preselect** a 10-km threshold, assume incomplete hospitals, or declare that a future dataset has boundary problems. Those are later decisions for the specialized agent.

## 7. Transparent empirical evidence: all 30 categories

In each Better/Unchanged/Worse triple below, counts are **criterion judgments across five questions × three criteria = 15**. The last column narrows to **method-selection judgments only, five per category**, so strong process/reporting improvements do not masquerade as a method gain.

| Category | C1 vs C0 (B/U/W) | C2 vs C0 (B/U/W) | C2 vs C1 (B/U/W) | C2 vs C1 method only (B/U/W) |
|---|---:|---:|---:|---:|
| CAR_DIA | 6/4/5 | 12/2/1 | 7/6/2 | 2/1/2 |
| CAR_PAR | 7/7/1 | 11/4/0 | 9/6/0 | 1/4/0 |
| CAR_SEL | 5/7/3 | 11/4/0 | 8/6/1 | 2/3/0 |
| CAR_VAL | 8/7/0 | 7/6/2 | 6/4/5 | 1/3/1 |
| CAR_WRK | 5/7/3 | 12/2/1 | 10/4/1 | 1/3/1 |
| DPM_DIA | 7/7/1 | 8/6/1 | 4/8/3 | 0/4/1 |
| DPM_PAR | 3/10/2 | 8/6/1 | 7/7/1 | 1/4/0 |
| DPM_SEL | 5/10/0 | 11/2/2 | 10/3/2 | 3/2/0 |
| DPM_VAL | 4/11/0 | 6/8/1 | 2/12/1 | 0/5/0 |
| DPM_WRK | 6/8/1 | 10/3/2 | 5/8/2 | 0/4/1 |
| FND_DIA | 3/10/2 | 10/5/0 | 10/5/0 | 2/3/0 |
| FND_PAR | 10/4/1 | 12/3/0 | 6/9/0 | 0/5/0 |
| FND_SEL | 5/8/2 | 12/2/1 | 9/4/2 | 3/1/1 |
| FND_VAL | 8/7/0 | 11/4/0 | 5/10/0 | 0/5/0 |
| FND_WRK | 6/8/1 | 9/6/0 | 4/11/0 | 0/5/0 |
| PRG_DIA | 6/8/1 | 11/3/1 | 7/5/3 | 2/2/1 |
| PRG_PAR | 4/10/1 | 11/4/0 | 7/8/0 | 1/4/0 |
| PRG_SEL | 7/7/1 | 9/6/0 | 2/12/1 | 0/5/0 |
| PRG_VAL | 6/7/2 | 13/2/0 | 7/8/0 | 1/4/0 |
| PRG_WRK | 9/6/0 | 12/3/0 | 7/8/0 | 0/5/0 |
| SAM_DIA | 12/3/0 | 12/3/0 | 1/13/1 | 0/4/1 |
| SAM_PAR | 9/5/1 | 12/3/0 | 10/4/1 | 3/1/1 |
| SAM_SEL | 7/7/1 | 8/5/2 | 3/9/3 | 1/3/1 |
| SAM_VAL | 4/9/2 | 10/4/1 | 7/6/2 | 2/2/1 |
| SAM_WRK | 8/7/0 | 13/2/0 | 11/4/0 | 3/2/0 |
| VAI_DIA | 8/4/3 | 10/5/0 | 7/8/0 | 1/4/0 |
| VAI_PAR | 8/7/0 | 12/3/0 | 7/8/0 | 0/5/0 |
| VAI_SEL | 7/5/3 | 11/3/1 | 7/8/0 | 2/3/0 |
| VAI_VAL | 8/6/1 | 12/3/0 | 7/8/0 | 2/3/0 |
| VAI_WRK | 7/5/3 | 13/2/0 | 8/7/0 | 2/3/0 |

### Specific examples that prevent overgeneralizing

- **A concise skill can suffice:** [SAM_DIA_01](https://github.com/Autonomous-GIS/GIS-task-builder/tree/real-gis-datasets-v1/Benchmark/real_data_v1/experiments/revised_family10/runs/benchmark_150_consolidated/SAM_DIA_01)–[SAM_DIA_05](https://github.com/Autonomous-GIS/GIS-task-builder/tree/real-gis-datasets-v1/Benchmark/real_data_v1/experiments/revised_family10/runs/benchmark_150_consolidated/SAM_DIA_05): C1 improved against C0, but C2 was usually unchanged relative to C1.
- **Extra checks do not fix the wrong construct:** [SAM_SEL_02](https://github.com/Autonomous-GIS/GIS-task-builder/tree/real-gis-datasets-v1/Benchmark/real_data_v1/experiments/revised_family10/runs/benchmark_150_consolidated/SAM_SEL_02) and [FND_SEL_01](https://github.com/Autonomous-GIS/GIS-task-builder/tree/real-gis-datasets-v1/Benchmark/real_data_v1/experiments/revised_family10/runs/benchmark_150_consolidated/FND_SEL_01): a shared area denominator or inappropriate facility-type set can dominate apparently sophisticated analysis.
- **Richer methods can break valid spatial measurement:** [PRG_DIA_01](https://github.com/Autonomous-GIS/GIS-task-builder/tree/real-gis-datasets-v1/Benchmark/real_data_v1/experiments/revised_family10/runs/benchmark_150_consolidated/PRG_DIA_01): assigning whole features to anchor tiles is not equivalent to measuring clipped line length in those tiles.
- **Neither condition has all safeguards:** [DPM_WRK_02](https://github.com/Autonomous-GIS/GIS-task-builder/tree/real-gis-datasets-v1/Benchmark/real_data_v1/experiments/revised_family10/runs/benchmark_150_consolidated/DPM_WRK_02): one run handled shared-boundary duplication; another retained cross-border input features. A reusable policy should teach both semantics.
- **Do not fabricate geographic reconciliation:** [VAI_WRK_04](https://github.com/Autonomous-GIS/GIS-task-builder/tree/real-gis-datasets-v1/Benchmark/real_data_v1/experiments/revised_family10/runs/benchmark_150_consolidated/VAI_WRK_04): actual county/tract footprint differences must remain visible rather than be proportionally adjusted away.

## 8. How to test whether these policies work

These are **candidate empirical allocation policies**, not a trained classifier of future success. The source five questions per category were used to derive them, so applying the policies back to those same questions would not provide independent validation.

A scientifically defensible next experiment would:

- Hold the base agent, tools and new test tasks constant; contrast an unmodified general agent, a generic/compact-skill agent and an agent built using this responsibility matrix. Do not needlessly introduce different data or tools between conditions.
- Use *unseen* questions that test the same responsibilities but differ in location, data source, geography, measurement and possible ambiguities. The test must assess more than exact repetition of previous cases.
- Judge **problem understanding and method selection** as primary outcomes, then problem-solving checks and scientific reporting; record regressions and equally valid alternatives rather than forcing a universal winner.
- Check whether a compact package performs as well as a richer package where this matrix recommends restraint, and whether targeted richer knowledge actually improves scientific decisions in categories that recommend it.
- Treat the 30 categories as a starting taxonomy. If five questions do not establish a reliable allocation choice, keep it provisional and collect more evidence rather than inventing a precise probability.

**Bottom line:** The Builder should use task *responsibilities* to provision knowledge and verification capabilities. It should never require advance access to an unknown future question or dataset, and it should never equate more specialized text with better geographic reasoning


