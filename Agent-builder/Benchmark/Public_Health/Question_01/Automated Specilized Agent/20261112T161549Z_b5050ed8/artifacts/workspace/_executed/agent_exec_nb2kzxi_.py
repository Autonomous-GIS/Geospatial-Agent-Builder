from pathlib import Path
import os, json
p=Path(os.environ['AGENT_WORKSPACE'])/'skill_task_state.json'
state={
 'objective':'Identify NYC census tracts with the highest modeled current-asthma prevalence and summarize where they are geographically.',
 'definitions':{'outcome':'casthma_crudeprev, area-level crude modeled current-asthma prevalence, interpreted as percent of adults aged 18+','geography':'NYC tracts grouped by county/bourough; five county names correspond to NYC boroughs','ranking':'descending tract estimate; top 20 used to describe highest tail, top 10 listed in headline results','population':'NYC census tracts represented in supplied file; records are tracts, not people'},
 'selected_method':'Rank tract-level modeled crude prevalence estimates; describe top-tail geography by borough and tract centroid locations. Do not treat rankings as statistically distinct when uncertainty intervals overlap. No denominator-based new rate calculation.',
 'inputs':[{'path':'../data/places_nyc_tracts.csv','date_or_vintage':'Not stated in file; verify source release if metadata available','units':'prevalence percent; adult population counts','provenance':'provided project input','required_fields':['tractfips','countyname','totalpop18plus','casthma_crudeprev','casthma_crude95ci','geolocation']},{'path':'../data/places_tracts_brooklyn.gpkg','date_or_vintage':'geometry vintage/source not confirmed; Brooklyn only','units':'tract polygons, EPSG:4269','provenance':'provided project input'}],
 'verified_evidence':[], 'completed_operations':[],
 'unresolved_assumptions':['CSV does not state PLACES release/model year or tract boundary vintage; no source metadata present in the data directory.','Geolocation appears as point coordinates, probably tract reference points; not used to infer intra-tract exposure.'],
 'validation_gates':['Reconcile number and uniqueness of NYC tracts and missing outcome values.','Check rankings and confidence intervals from saved raw values.','Ensure geography claims based on borough assignment, not neighborhood guesswork.'],
 'next_action':'Compute validated ranks, uncertainty ranges and top-tail borough distribution; save reproducible outputs.'
}
p.write_text(json.dumps(state,indent=2))
print(p)
