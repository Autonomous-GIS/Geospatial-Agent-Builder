import os,json,pandas as pd
W=os.environ['AGENT_WORKSPACE'];p=os.path.join(W,'skill_task_state.json')
s=json.load(open(p))
s['completed_operations'] += [
 'Completed area-weighted population estimate: 864.267 across 5 intersecting tracts (report rounds to ~864); wrote tract_exposure_screening.csv.',
 'Identified 0 of 114 school point locations intersecting; nearest listed point Burrowes Sch at 497.8 m straight-line.',
 'Gauge file covers 1 Aug–30 Nov 2021 with 122 consecutive daily records; series maximum 13,800 cfs on 2 Sep; plotted 28 Aug–5 Sep.',
 'Created standalone incident map PNG/PDF, two-page situation report PDF, Markdown report, gauge chart PNG; visually checked map and both rendered report pages and corrected footer/chart label overlap.'
]
s['verified_evidence'].extend([
 {'item':'Footprint union area 0.79794 km²; covered by tract geometry (0 uncovered); five positive-area tract intersections; no positive-area tract overlaps.','method':'EPSG:26918 intersection/union calculations.'},
 {'item':'Area-weighted estimated population by tract: 558.9, 134.3, 114.4, 35.9, 20.9; sum 864.267.','artifact':os.path.join(W,'tract_exposure_screening.csv')},
 {'item':'No school points intersect; nearest point is Burrowes Sch, 497.8 m Euclidean distance to footprint.','method':'Point-to-unioned-footprint distance in EPSG:26918; no network inference.'},
 {'item':'Provided gauge daily peak 13,800 cfs on 2021-09-02; 122 records with no date gaps.','source':os.path.join(os.environ['AGENT_DATA_DIR'],'conestoga_gauge_daily_2021.csv')},
 {'item':'Generated map and report artifacts exist; report has two PDF pages and rendered previews were inspected.','artifacts':[os.path.join(W,x) for x in ['ida_2021_lancaster_incident_map.png','ida_2021_lancaster_incident_map.pdf','ida_2021_lancaster_situation_report.pdf','ida_2021_lancaster_situation_report.md','tract_exposure_screening.csv','ida_2021_lancaster_gauge_window.png']]}
])
s['validation_gates']=[
 {'gate':'CRS and geometry validity','status':'passed','evidence':'Source geometries valid; transformations to EPSG:26918 produced metric extents; footprint entirely covered by tract union.'},
 {'gate':'Overlay/count reconciliation','status':'passed for stated screening method','evidence':'5 tract intersections; tract polygon positive-area overlaps = 0; area estimate computed using unioned footprint and tract-area fractions; total 864.267.'},
 {'gate':'Population/impact interpretation','status':'passed with caveat','evidence':'All products label 864 as a uniform-within-tract screening estimate, not observed exposed/harmed people.'},
 {'gate':'School proximity interpretation','status':'passed','evidence':'Point intersection and Euclidean nearest distance stated as inventory screening only; no access or operating inference.'},
 {'gate':'Temporal and gauge limits','status':'passed with caveat','evidence':'Daily values, date span, maximum, unknown station metadata/stage/threshold explicitly disclosed.'},
 {'gate':'Visual/output QA','status':'passed','evidence':'Map footer overlap corrected; report graph date labels/peak annotation corrected; checked rendered map and both PDF pages.'},
 {'gate':'Independent source/provenance verification and actual impacts','status':'unresolved/unavailable','evidence':'Input package provides no footprint lineage, event timestamp, observed/modelled status or impact records; results remain retrospective screening only.'}
]
s['next_action']='Complete. If a verified impact assessment is required, obtain footprint provenance/event timestamp and depth or observed inundation data plus validated event-time population, damage, and operational-status records.'
s['verified_evidence'].append({'item':'The map file visual legend and report state footprint provenance and timing are undocumented; no authoritative external verification was incorporated.'})
with open(p,'w') as f:json.dump(s,f,indent=2)
print('state updated',p,'outputs:')
for x in ['ida_2021_lancaster_incident_map.png','ida_2021_lancaster_incident_map.pdf','ida_2021_lancaster_situation_report.pdf','ida_2021_lancaster_situation_report.md','tract_exposure_screening.csv','ida_2021_lancaster_gauge_window.png']:
 print(x,os.path.getsize(os.path.join(W,x)))