import os, pathlib, json
ws=pathlib.Path(os.environ['AGENT_WORKSPACE'])
note='''# King County tract poverty rates — decision note

**Recommendation: use map A (five quantiles) as the primary planning-screening map; retain map B as a companion for locating the most extreme concentrations.** Both map the unrounded point estimate `100 × below_poverty_est / poverty_universe_est` for King County tracts, with identical colors, darker = higher, and five classes. They differ only in classification: A assigns approximately equal tract counts (quantile); B uses Fisher–Jenks natural breaks to minimize within-class variation. Legend bounds are rounded for display only.

The choice materially changes the apparent priority set. Of 494 available tract rates, map A places 99 tracts in its highest class (12.9–60.7%); map B places only 9 there (39.9–60.7%). All 9 natural-break top-class tracts are among A's top quintile, while the other 90 tracts in A's top class fall below B's top class. Thus B sharply highlights a small extreme group, while A provides a broader relative-priority screen. For planning triage, A is less likely to visually suppress moderately but comparatively high-rate areas; it is not a fixed poverty threshold and should not determine eligibility. Use the rates and underlying context for follow-up.

One unavailable estimate remains visible as a gray hatched tract (Census Tract 9901; GEOID 53033990100): the supplied poverty universe and below-poverty estimates are both zero, so a rate is undefined—not zero. The maps include all 495 tracts.

**Limitations:** the supplied ACS table lacks vintage and margins of error. These are point-estimate patterns, not evidence of statistically meaningful differences; rates within a class are not identical. The rate denominator is the poverty universe, not total population. Source inputs: supplied `acs_wa.csv` and `tracts_wa.gpkg`. `map_data.csv` retains estimates, computed rate, status and both class assignments; `analysis.py` reproduces the maps and comparison.
'''
(ws/'decision_note.md').write_text(note)
state=json.loads((ws/'skill_task_state.json').read_text())
state['verified_evidence'].update({
 'joined_tracts':495,'valid_rates':494,'unavailable_rate':{'GEOID':'53033990100','tract':'Census Tract 9901','poverty_universe_est':0,'below_poverty_est':0},
 'quantile_bins_pct':[3.496597,5.556140,8.680783,12.892243,60.690316],
 'fisher_jenks_bins_pct':[6.626506,12.611329,20.630137,33.722586,60.690316],
 'quantile_class_counts':[99,99,98,99,99], 'natural_breaks_class_counts':[243,150,72,20,9],
 'highest_class_comparison':{'quantile_tracts':99,'natural_breaks_tracts':9,'overlap':9,'quantile_only':90,'natural_only':0,'quantile_rate_range_pct':[12.933526,60.690316],'natural_breaks_rate_range_pct':[39.876193,60.690316]}
})
state['artifacts']=['map_a.png','map_b.png','map_data.csv','decision_note.md','analysis.py']
state['completed_operations'] += ['Computed poverty-universe rates without rounding before classification; classified with five-bin quantiles and Fisher–Jenks; generated and inspected both maps, data CSV and decision note.','Validated all 495 one-to-one tract joins, 494 available rates, one zero-denominator missing rate, class counts, bin bounds and highest-class transition.']
state['next_action']='Deliver artifacts; treat results as point-estimate screening due to missing ACS vintage/MOEs.'
(ws/'skill_task_state.json').write_text(json.dumps(state,indent=2))
# word count
print('note words',len(note.split()))
print('files',[(n,(ws/n).exists(),(ws/n).stat().st_size if (ws/n).exists() else None) for n in ['map_a.png','map_b.png','map_data.csv','decision_note.md','analysis.py']])