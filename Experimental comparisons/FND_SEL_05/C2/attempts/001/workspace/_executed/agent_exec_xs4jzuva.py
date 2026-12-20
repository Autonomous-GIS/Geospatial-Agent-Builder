import os,json
ws=os.environ['AGENT_WORKSPACE']
note='''# King County hospital proximity and recorded-bed screen

## Recommendation
Use **known recorded beds within 10 km of the tract’s interior representative point per 1,000 tract residents** as a comparative screening indicator, alongside (never instead of) nearest OPEN-hospital distance and the reported-bed coverage fields. Sort `known_beds_per_1000_pop_10km_pctile_king` ascending to find low relative values. The ratio is a sum of bed values reported for nearby OPEN sites divided by tract population; it is not a capacity-weighted accessibility model. A nearby site can be small: tract **53033032604** has an OPEN site about **1.05 km** away, one OPEN site within 10 km and 25 recorded beds (about **4.4 per 1,000**). The site is typed CRITICAL ACCESS.

## Comparisons and evidence
The outputs provide nearest straight-line distance; counts of OPEN sites within 5/10/15 km; known-bed sums, known-bed facilities and unknown-bed counts; known beds per 1,000; and a general-acute-care subset, for 495 King County tracts. The supplied tract population estimates total 2,287,171. At 10 km, 473 tracts have at least one OPEN site and 22 have none; the count ranges from 0 to 16. The 10-km ratio is calculable in 448 tracts; among those its median is 213.6 beds per 1,000, and 287 tracts have at least one nearby facility with beds unreported. At 5 km 143 tracts have no OPEN site; at 15 km, 8 do, showing radius sensitivity. Ten of 124 supplied Washington OPEN records have missing beds. Missing is retained as unknown, not zero; no OPEN/CLOSED sites are merged. Sites beyond King County are included.

## Interpretation limits
These are geometric screens, **not hospital service areas or travel times**. A fixed radius ignores roads, barriers, travel mode, facility catchments and cross-tract competition; interior points and tract-wide population averages can misrepresent dispersed or unevenly settled tracts. Recorded beds are stock, not staffed/open beds, occupancy, specialty suitability or emergency capability. Facility types differ, and unknown beds make ratios partial (the percentile ranks only computable tracts). The supplied data disclose no vintage; validate current status, bed definitions and population vintage, then use a validated network and credible capacity/demand inputs before operational allocation decisions.
'''
open(ws+'/decision_note.md','w').write(note)
print('words',len(note.split()))
state={
 'objective':'Screen King County census tracts for cases where proximity to recorded OPEN hospitals may overstate available service capacity.',
 'definitions':{'population':'tract total_population_est from acs_wa.csv; vintage not specified','facility':'hospital.csv record status OPEN; all recorded types retained','geography':'King County WA tracts, STATEFP=53 COUNTYFP=033; EPSG:32610 interior representative point','indicators':'nearest straight-line distance; unique OPEN facility counts at 5/10/15 km; known reported beds and unknown counts; known beds per 1,000 tract residents; general acute care sensitivity'},
 'selected_method':'Distance matrix from tract representative points to recorded OPEN hospital points, projected EPSG:32610; fixed radius screens; includes all supplied OPEN facilities, including beyond county boundary. No network or service-area inference.',
 'inputs':[{'path':'tracts_wa.gpkg','provenance':'user-supplied local input','units':'tract polygons / EPSG:4326','records':1784},{'path':'acs_wa.csv','provenance':'user-supplied local input','units':'total_population_est, date/vintage unavailable','records':1784},{'path':'hospitals.csv','provenance':'user-supplied local input','units':'point coordinates degrees; beds recorded numeric count, null retained','records':1703}],
 'verified_evidence':['495 King County tracts with unique GEOID and population matches','2,287,171 summed tract population estimate','124 Washington OPEN hospital records; 10 with null beds; zero duplicate WA OPEN coordinates','29 OPEN and 3 CLOSED records located in King County; closed excluded','10-km: 473/495 tracts with >=1 OPEN site, 22 with none; 448 valid known-bed/population ratios; 287 tracts include >=1 nearby unknown-bed facility','5-km no-site count 143; 15-km no-site count 8'],
 'artifacts':['analysis.py','results.csv','decision_note.md'],
 'completed_operations':['audited schemas, GEOID coverage, status, beds and WA coordinate duplicates','computed straight-line distances in EPSG:32610 and metrics at 5, 10 and 15 km','validated one result per King tract and populated metrics'],
 'unresolved_assumptions':['10-km primary radius is a screening choice, not empirically validated','tract interior representative points are unweighted origin proxies','population vintage and hospital source date/bed definitions are not specified','recorded bed count is not staffed/open capacity or service suitability'],
 'validation_gates':{'tract_rows':495,'unique_tract_geoid':True,'all_population_matched':True,'facility_identity_unique':True,'missing_bed_values_preserved':True,'sensitivity_radii_reported':True,'network_service_claims_made':False,'decision_note_word_limit':400},
 'next_action':'Use the CSV to prioritize validation of low relative known-bed ratios and high unknown-bed counts; do not interpret as allocation or realized access without current facility validation and network/capacity data.'
}
open(ws+'/skill_task_state.json','w').write(json.dumps(state,indent=2))
