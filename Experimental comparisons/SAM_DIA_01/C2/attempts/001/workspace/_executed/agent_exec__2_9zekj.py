import pathlib,os,json
w=pathlib.Path(os.environ['AGENT_WORKSPACE']); p=w/'skill_task_state.json'; s=json.loads(p.read_text())
s['verified_evidence']['aggregate_results_km']={'unique_clipped_in_tracts':6580.565999,'midpoint_full_feature':6580.565999,'largest_overlap_full_feature':6580.565999,'full_length_to_each_intersecting_tract':10970.529209,'raw_intersections_before_shared_boundary_dedup':6770.584673,'tract_only_without_county_crop':6717.965694}
s['verified_evidence']['assignment_impact']={'multi_tract_features':526,'positive_road_tract_pairs':8628,'full_copy_overcount_percent':66.711,'midpoint_median_absolute_tract_difference_km':9.62,'largest_overlap_median_absolute_tract_difference_km':5.37}
s['verified_evidence']['output_validation']={'csv_rows':41,'unique_tract_geoids':41,'missing_values':0,'lengths_reconciled':True,'reported_csv_precision_km':6}
s['verified_evidence']['boundary_support_details']={'shared_boundary_duplicate_km':190.018675,'tracts_with_boundary_duplicate':28,'county_clip_reduction_vs_tract_only_km':137.399696,'county_support_reduction_pct':2.0453}
p.write_text(json.dumps(s,indent=2),encoding='utf-8'); print('updated state',p.stat().st_size)
