from pathlib import Path
import os,json
W=Path(os.environ['AGENT_WORKSPACE'])
note='''# Decision note: Pima County tract counts below poverty

**Measure and purpose.** The map displays the supplied `below_poverty_est` count estimate by census tract (people estimated below poverty), to show absolute volume—not poverty rates, risk, or the share of residents in poverty. The joined file also retains total-population and poverty-universe estimates for context; neither is used as a denominator in the map.

**Geography and join.** Pima County tracts were selected by tract GEOID prefix `04019` from the supplied Arizona estimates (`acs_az.csv`) and tract GeoPackage (`tracts_az.gpkg`). The one-to-one GEOID join matched all 270 tract polygons with all 270 estimate records. Counts are nonnegative integers, with no missing values; the supplied estimates sum to 147,853 across tracts (a sum of tract estimates, not a separately sourced county total). Boundaries are valid, in EPSG:4326, and were reprojected to EPSG:26912 for display.

**Display and classes.** A sequential choropleth is used because the requested quantity is absolute tract volume. Zero is a separate class; positive counts use 1–150, 151–300, 301–520, 521–875, and 876+. These cut points approximate observed quintiles (quantile cut points: 152.4, 300, 521.6, 879.2); class frequencies are 6, 48, 55, 53, 54, and 54 tracts respectively. The positive classes give the same assignment as five empirical quantile bins; separating zero makes “no estimated residents” visible. Classes are descriptive, not policy thresholds.

**Limits.** Large tract totals may reflect larger populations. Tract polygons vary greatly in area, so the choropleth's large rural tracts can draw visual attention; shading does not mean residents are evenly distributed inside a tract. This is descriptive, not evidence of causal effects or statistically significant clustering. The supplied inputs do not specify the ACS estimate period/vintage, boundary vintage, or margins of error, so time comparability and estimate uncertainty cannot be assessed. No rate was calculated.
'''
(W/'decision_note.md').write_text(note)
words=len(note.split()); print('note words',words)
state={
  'objective':'Create a public Pima County, Arizona census-tract map of estimated residents below poverty as absolute counts, with map, joined CSV, decision note, and reproducible Python.',
  'definitions':{'mapped_measure':'supplied below_poverty_est (estimated people below poverty), an extensive count; not a rate','geography':'tracts selected with full GEOID prefix 04019 (Arizona 04, Pima 019)','time_support':'Not supplied in local source metadata; ACS estimate period/vintage unresolved'},
  'selected_method':{'representation':'sequential choropleth of raw tract counts, with statewide Arizona county context inset','classification':'separate zero, then positive intervals 1-150, 151-300, 301-520, 521-875, 876+; approximate quintiles, rounded; class count 6','projection':'EPSG:26912, reprojected from EPSG:4326 for Pima County display'},
  'inputs':[{'path':'input/acs_az.csv','role':'tract-level estimate table','fields':['GEOID','below_poverty_est','poverty_universe_est','total_population_est'],'provenance':'supplied locally; period/vintage not stated'}, {'path':'input/tracts_az.gpkg','role':'Arizona tract polygons','crs':'EPSG:4326','provenance':'supplied locally; boundary vintage not stated'}],
  'verified_evidence':{'tracts':270,'estimate_records':270,'matched_one_to_one':270,'unmatched':0,'missing_counts':0,'count_domain':'nonnegative integer estimates','sum_below_poverty_est':147853,'minimum':0,'maximum':3344,'class_counts':{'0':6,'1-150':48,'151-300':55,'301-520':53,'521-875':54,'876+':54},'alternative_classification':'Five empirical quantile bins for positive counts; same assignment as positive display classes when zero is joined to first bin.'},
  'completed_operations':['Inspected input schemas, tract IDs, CRS, geometries, count missingness/range.','Filtered by GEOID prefix and validated exact one-to-one merge and coverage.','Exported one row per tract with supplied count and contextual estimates plus class label.','Rendered and visually inspected final map; title, legend, source caveat, zero class, county locator, scale, and explanatory caveat checked.','Reran analysis.py successfully.'],
  'artifacts':['map.png','map_data.csv','decision_note.md','analysis.py'],
  'unresolved_assumptions':['Estimate vintage and boundary vintage are absent from supplied inputs.','Margins of error/estimate uncertainty not supplied; no uncertainty modeling.','Areal shading summarizes each tract and does not locate individual residents.'],
  'validation_gates':{'join':'pass','count_checks':'pass','crs_and_geometry':'pass','class_coverage':'pass','visual_render_inspection':'pass','measure_and_title_alignment':'pass','vintage_and_uncertainty':'unavailable; disclosed as limitation'},
  'next_action':'Deliver requested artifacts; external metadata verification unavailable in offline task.'
}
(W/'skill_task_state.json').write_text(json.dumps(state,indent=2)+'\n')
print('saved',[(p.name,p.stat().st_size) for p in [W/'map.png',W/'map_data.csv',W/'decision_note.md',W/'analysis.py',W/'skill_task_state.json']])