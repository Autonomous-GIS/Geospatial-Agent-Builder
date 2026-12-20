import pathlib,os
ws=pathlib.Path(os.environ['AGENT_WORKSPACE'])
note='''# Pinal County tract screen: field-review decision

**Decision: yes—advance the two multi-tract cores to local field review, but treat their edges and the two isolated tracts as provisional.** This is a screening result, not evidence of individual access or a definitive service-gap finding.

Among 95 Pinal tracts, 8 met both county-relative criteria: estimated poverty rate at or above the 75th percentile (14.98%) and straight-line distance at or above the 75th percentile (21.20 km) to the nearest recorded Arizona OPEN hospital. Rook contiguity (shared boundary >1 m) produced four components. Two are multi-tract groups: **C01**, eastern Pinal (tracts 04021000700, 04021002200, 04021002400), 9,694 estimated residents and 1,941 estimated below poverty; **C02**, western Pinal (04021002106, 04021941401, 04021941402), 10,445 residents and 1,811 below poverty. Their median nearest-hospital distances are 34.1 km and 27.9 km. Two singleton candidates are tract 04021000400 (2,535 residents) and 04021002004 (4,354 residents). All selected tracts together represent 27,028 residents and 5,497 estimated below poverty; these are tract-estimate sums, not unique catchment counts.

**Robustness:** Both multi-tract cores remain connected at the 80th-percentile screen; C01 contracts to two tracts, while C02 retains all three. At the looser 70th-percentile screen, C01 remains the same three tracts and C02 expands/joins adjacent tracts into a five-tract component. Queen adjacency gives the same four components as rook at the main threshold. Thus the two broad priority areas merit field verification, but membership is threshold-sensitive; the isolated candidates do not persist at the stricter threshold.

Method uses ACS tract estimates joined 1:1, 135 supplied Arizona OPEN point records (including neighboring counties), and distances from tract interior representative points in EPSG:26912. The supplied files do not establish ACS vintage or hospital-record currentness/capability. Straight-line distance is not road travel time; representative points are not population-weighted locations, and tract estimates have sampling uncertainty. Confirm facility status, service capability, routes and resident locations locally before decisions.
'''
(ws/'decision_note.md').write_text(note)
print('words',len(note.split()))