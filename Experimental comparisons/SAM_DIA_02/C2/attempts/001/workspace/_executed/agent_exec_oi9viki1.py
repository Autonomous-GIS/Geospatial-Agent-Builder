import os, pathlib, json
w=pathlib.Path(os.environ['AGENT_WORKSPACE']); w.mkdir(parents=True,exist_ok=True)
state={
 'objective':'Identify Pennsylvania PM2.5 monitoring sites suitable for descriptive comparison of recorded concentrations in 2023 vs 2024; produce pa_monitor_comparison.csv, site_coverage.csv, audit.md.',
 'definitions':{'site':'state_fips + county_fips + site_num','monitor':'site + POC','comparison':'within-site/POC annual descriptive comparison, only matching sample_duration and unit strata; records are dated local-day observations, not necessarily matched intervals'},
 'selected_method':'Inspect schema/metadata and coverage; retain same site/POC/duration/unit strata in both years; quantify annual coverage, coordinate stability and daily means. Do not infer regulatory completeness or exposure.',
 'inputs':[{'path':str(pathlib.Path(os.environ['AGENT_DATA_DIR'])/'pm25_daily.csv'),'size_bytes':pathlib.Path(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv').stat().st_size,'fields':'to inventory','provenance':'provided local input; source/version not stated'}, {'path':str(pathlib.Path(os.environ['AGENT_DATA_DIR'])/'counties.geojson'),'size_bytes':pathlib.Path(os.environ['AGENT_DATA_DIR'],'counties.geojson').stat().st_size,'provenance':'provided local input; context only'}],
 'verified_evidence':[], 'completed_operations':[], 'unresolved_assumptions':['Source provider/parameter code/method/QA qualifiers/time basis not supplied.','Meaningful coverage threshold must be explicitly identified as a descriptive screen, not official completeness.'],
 'validation_gates':['Confirm PA state selection and site keys','Inventory units/durations/POCs by site and year','Check duplicate site-monitor-date keys and missing values','Check coverage and coordinate consistency','Reconcile output counts and summaries'],
 'next_action':'Build comparability inventory and determine screening threshold transparently.'}
(w/'skill_task_state.json').write_text(json.dumps(state,indent=2))
