# GIS benchmark — task input staging

Candidate input presence only. **No question or package is scientifically approved.**

Tasks: 50; candidate inputs complete: 10; blocked: 40.

| Task | Domain | Input status | Missing requirements |
|---|---|---|---|
| CART_SEL_01 | CART | blocked | NTA-level older-adult counts or question geography revision |
| CART_PAR_01 | CART | blocked | Audited publicly accessible park inventory; Neighborhood-level park/population aggregates |
| CART_WRK_01 | CART | blocked | NTA-level older-adult quantities; Eligible public-park subset |
| CART_DIA_01 | CART | blocked | NTA older-adult table; Two independently prepared conflicting map products |
| CART_VAL_01 | CART | blocked | Audited neighborhood park-space measures; Draft map for inspection |
| DPM_SEL_01 | DPM | candidate_inputs_complete | None known; scientific and reference checks still required |
| DPM_PAR_01 | DPM | blocked | Second genuine, frozen FacDB release with schema history |
| DPM_WRK_01 | DPM | candidate_inputs_complete | None known; scientific and reference checks still required |
| DPM_DIA_01 | DPM | blocked | Reproducible discrepant draft facilities inventory |
| DPM_VAL_01 | DPM | candidate_inputs_complete | None known; scientific and reference checks still required |
| SPA_SEL_01 | SPA | blocked | Audited publicly accessible parks; Neighborhood population support |
| SPA_PAR_01 | SPA | blocked | Audited publicly accessible parks; Neighborhood population support |
| SPA_WRK_01 | SPA | blocked | Population harmonized to neighborhood units, or revised tract-level wording |
| SPA_DIA_01 | SPA | blocked | Two independently constructed conflicting school summaries |
| SPA_VAL_01 | SPA | blocked | Older-adult shares at a consistent neighborhood support or revised tract-level wording |
| MOD_SEL_01 | MOD | blocked | Explicit unsampled prediction locations; Eligible site-year records and study-area predictors |
| MOD_PAR_01 | MOD | candidate_inputs_complete | None known; scientific and reference checks still required |
| MOD_WRK_01 | MOD | candidate_inputs_complete | None known; scientific and reference checks still required |
| MOD_DIA_01 | MOD | blocked | Two documented disagreeing prediction products and coverage |
| MOD_VAL_01 | MOD | blocked | Proposed model and test predictions/reference observations |
| WEB_SEL_01 | WEB | candidate_inputs_complete | None known; scientific and reference checks still required |
| WEB_PAR_01 | WEB | candidate_inputs_complete | None known; scientific and reference checks still required |
| WEB_WRK_01 | WEB | candidate_inputs_complete | None known; scientific and reference checks still required |
| WEB_DIA_01 | WEB | blocked | Local feature-service/map mismatch fixture |
| WEB_VAL_01 | WEB | candidate_inputs_complete | None known; scientific and reference checks still required |
| URB_SEL_01 | URB | blocked | Matched Bronx parcel geometry and PLUTO attributes; Planning scenario |
| URB_PAR_01 | URB | blocked | Matched Bronx parcel inventory; Alternative development scenario assumptions |
| URB_WRK_01 | URB | blocked | Matched Bronx parcel inventory; Two housing growth scenarios |
| URB_DIA_01 | URB | blocked | Parcel and neighborhood draft housing totals with documented discrepancy |
| URB_VAL_01 | URB | blocked | Matched Bronx parcel inventory; Housing scenario; Audited park accessibility |
| HYD_SEL_01 | HYD | blocked | 3DEP DEM for study catchment; Fixed outlet point and matched hydrography |
| HYD_PAR_01 | HYD | blocked | Catchment boundary; Soil and land cover information; Storm rainfall scenario |
| HYD_WRK_01 | HYD | blocked | 3DEP DEM; Hydrography and outlet reference |
| HYD_DIA_01 | HYD | blocked | Two divergent watershed-boundary map products; DEM and outlet source |
| HYD_VAL_01 | HYD | blocked | Simulated hydrograph at matching daily time resolution |
| ENV_SEL_01 | ENV | blocked | 2020 and 2024 cloud/QA-checked surface reflectance scenes |
| ENV_PAR_01 | ENV | blocked | Two comparable alternative image pairs |
| ENV_WRK_01 | ENV | blocked | Scene reflectance and QA assets; Supporting environmental layers |
| ENV_DIA_01 | ENV | blocked | Two disagreeing vegetation-change products; Underlying scene assets |
| ENV_VAL_01 | ENV | blocked | Land-cover classification map; Independent reference labels |
| PHL_SEL_01 | PHL | candidate_inputs_complete | None known; scientific and reference checks still required |
| PHL_PAR_01 | PHL | blocked | Two specified public-health priority indicators and their ranking support |
| PHL_WRK_01 | PHL | blocked | Matched and verified SVI 2022 tract data |
| PHL_DIA_01 | PHL | blocked | Two conflicting tract-level asthma summary products |
| PHL_VAL_01 | PHL | blocked | Matched and verified SVI 2022 tract data |
| DIS_SEL_01 | DIS | blocked | 2021 Ida event-specific Lancaster flood footprint |
| DIS_PAR_01 | DIS | blocked | Two alternative verified flood-boundary reconstructions |
| DIS_WRK_01 | DIS | blocked | 2021 Ida flood footprint, timing and contextual evidence |
| DIS_DIA_01 | DIS | blocked | Event-specific flood footprint; Documented inflated draft exposure |
| DIS_VAL_01 | DIS | blocked | Date-specific FEMA effective hazard map and/or historical property footprint data |

## Before agent evaluation
1. Complete missing data/fixture prerequisites for blocked questions.
2. Blind-review each question and prepare independent hidden reference answers.
3. Scientifically review candidate packages and freeze inputs and agent configurations.
4. Keep the 50 private question texts and any reference solutions away from the Agent Builder during agent construction.
