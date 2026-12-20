# Manual GIS agents — 50 question data readiness

Benchmark version: manual50_fasttrack_2026_11_12_v2_acs_nta
Urban Planning and Environmental Science questions are revised; use the matching private question JSON.

These are **input candidates**, not scientific acceptance or successful agent runs.

No Agent Builder was invoked; original specialized agents remain unchanged.

| Task | Package status | Missing inputs | Scientific/wording issues |
|---|---|---|---|
| CART_SEL_01 | inputs_present_unreviewed | — | — |
| CART_PAR_01 | inputs_present_with_semantic_gaps | — | park_access_not_certified |
| CART_WRK_01 | inputs_present_with_semantic_gaps | — | park_access_not_certified |
| CART_DIA_01 | inputs_present_unreviewed | — | — |
| CART_VAL_01 | inputs_present_with_semantic_gaps | — | park_access_not_certified |
| DPM_SEL_01 | inputs_present_unreviewed | — | — |
| DPM_PAR_01 | inputs_present_with_semantic_gaps | — | synthetic_not_official_release |
| DPM_WRK_01 | inputs_present_unreviewed | — | — |
| DPM_DIA_01 | inputs_present_unreviewed | — | — |
| DPM_VAL_01 | inputs_present_unreviewed | — | — |
| SPA_SEL_01 | inputs_present_with_semantic_gaps | — | park_access_not_certified |
| SPA_PAR_01 | inputs_present_with_semantic_gaps | — | park_access_not_certified |
| SPA_WRK_01 | inputs_present_unreviewed | — | — |
| SPA_DIA_01 | inputs_present_unreviewed | — | — |
| SPA_VAL_01 | inputs_present_unreviewed | — | — |
| MOD_SEL_01 | inputs_present_with_semantic_gaps | — | no_predictors_for_regression |
| MOD_PAR_01 | inputs_present_with_semantic_gaps | — | no_predictors_for_regression |
| MOD_WRK_01 | inputs_present_with_semantic_gaps | — | no_predictors_for_regression |
| MOD_DIA_01 | inputs_present_with_semantic_gaps | — | no_predictors_for_regression |
| MOD_VAL_01 | inputs_present_with_semantic_gaps | — | no_predictors_for_regression |
| WEB_SEL_01 | inputs_present_unreviewed | — | — |
| WEB_PAR_01 | inputs_present_unreviewed | — | — |
| WEB_WRK_01 | inputs_present_unreviewed | — | — |
| WEB_DIA_01 | inputs_present_with_semantic_gaps | — | static_snapshots_not_live_service |
| WEB_VAL_01 | inputs_present_unreviewed | — | — |
| URB_SEL_01 | inputs_present_with_semantic_gaps | — | urban_housing_allocation_is_hypothetical |
| URB_PAR_01 | inputs_present_with_semantic_gaps | — | urban_housing_allocation_is_hypothetical |
| URB_WRK_01 | inputs_present_with_semantic_gaps | — | urban_housing_allocation_is_hypothetical |
| URB_DIA_01 | inputs_present_with_semantic_gaps | — | urban_housing_allocation_is_hypothetical |
| URB_VAL_01 | inputs_present_with_semantic_gaps | — | park_access_not_certified, urban_housing_allocation_is_hypothetical |
| HYD_SEL_01 | inputs_present_unreviewed | — | — |
| HYD_PAR_01 | inputs_present_unreviewed | — | — |
| HYD_WRK_01 | inputs_present_unreviewed | — | — |
| HYD_DIA_01 | inputs_present_with_semantic_gaps | — | wbd_units_not_independent_point_watersheds |
| HYD_VAL_01 | inputs_present_with_semantic_gaps | — | surrogate_not_physical_simulation |
| ENV_SEL_01 | inputs_present_with_semantic_gaps | — | environmental_pm_surface_is_modeled |
| ENV_PAR_01 | inputs_present_with_semantic_gaps | — | environmental_pm_surface_is_modeled |
| ENV_WRK_01 | inputs_present_with_semantic_gaps | — | environmental_pm_surface_is_modeled |
| ENV_DIA_01 | inputs_present_with_semantic_gaps | — | environmental_pm_surface_is_modeled |
| ENV_VAL_01 | inputs_present_with_semantic_gaps | — | environmental_pm_surface_is_modeled, site_holdout_not_spatial_block_cv |
| PHL_SEL_01 | inputs_present_unreviewed | — | — |
| PHL_PAR_01 | inputs_present_unreviewed | — | — |
| PHL_WRK_01 | inputs_present_unreviewed | — | — |
| PHL_DIA_01 | inputs_present_unreviewed | — | — |
| PHL_VAL_01 | inputs_present_unreviewed | — | — |
| DIS_SEL_01 | inputs_present_with_semantic_gaps | — | ida_polygon_repair_requires_audit |
| DIS_PAR_01 | inputs_present_with_semantic_gaps | — | flood_buffer_is_sensitivity_only, ida_polygon_repair_requires_audit |
| DIS_WRK_01 | inputs_present_with_semantic_gaps | — | ida_polygon_repair_requires_audit |
| DIS_DIA_01 | inputs_present_with_semantic_gaps | — | ida_polygon_repair_requires_audit |
| DIS_VAL_01 | inputs_present_with_semantic_gaps | — | historical_fema_effective_date_unverified |

## Data preparation problems

None reported by the fixture preparation steps.

## Scientific gates still outstanding

- Verify external source and temporal applicability, park eligibility, and geographic support.
- Review that each diagnostic actually contains a documented, scientifically meaningful disagreement.
- Supply independent reference labels/answers; input presence is not model correctness.
- Run the original manual agents self-tests and pilot all five task types per specialty.
- Resolve question wording where scenarios are controlled rather than actual publisher releases.
- Keep hidden private/ files out of agent inputs and Git.
