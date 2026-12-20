import os,json
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE'])
p=ws/'boundary_outlet_assessment.md';s=p.read_text()
s=s.replace('Dissolved geometry is 1,229.76 km² in A and 1,225.50 km² in B. This is a defensible **unit-network aggregate** for the HUC12 outlet, but it retains the whole target unit; the unknown part downstream of the station is not clipped.', 'Dissolved geometry is 1,229.76 km² in A and 1,225.50 km² in B (the two dissolved footprints have 18.81 km² symmetric difference and 0.985 IoU). This is a defensible **unit-network aggregate** for the HUC12 outlet, but it retains the whole target unit; the unknown part downstream of the station is not clipped.')
s=s.replace('The nearest high-|accumulation| cell is about 129 m away; snapping there yields 604.02 km², but that candidate basin reaches the DEM\'s north and east edges and is not independently validated.', 'A nearby high-|accumulation| cell selected for a diagnostic snap is about 129 m away; snapping there yields 604.02 km², but that candidate basin reaches the DEM\'s north and east edges and is not independently validated. The large difference between the exact-point result and this alternative is outlet-placement sensitivity, not a validated drainage-area estimate.')
p.write_text(s)
statep=ws/'skill_task_state.json';state=json.loads(statep.read_text())
state['verified_evidence'].append('Recursive 13-unit HUC12 aggregate A/B footprints have 18.81 km2 symmetric difference and IoU 0.985; aggregate keeps whole containing HUC12.')
state['completed_operations'].append('Compared dissolved 13-unit upstream HUC12 network geometries between products and recorded membership CSV.')
state['validation_gates']['sensitivity']='Quantified: A/B feature and aggregate geometry differences; direct outlet basin is only 162 cells, alternative cell snap 129m away yields 604.02 km2 and edge-truncated basin.'
state['unresolved_assumptions']=[x.replace('Outlet exact point routes to only 162 cells; snapped alternative is 129m away and reaches raster edges.', 'Outlet exact point routes to only 162 cells; a diagnostic high-|accumulation| snap 129m away reaches raster edges and is not independently confirmed as the station channel.') for x in state['unresolved_assumptions']]
statep.write_text(json.dumps(state,indent=2))
print('updated')