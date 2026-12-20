import os
ws=os.environ['AGENT_WORKSPACE']
note='''# Decision note: Pinal County tract screening

**Recommendation:** Yes—advance these two connected groups to local field review as a screening priority, not as a finding that residents lack hospital access. The strongest repeatable signal is the eastern group; the larger central/western group is real under the selected screen but more sensitive to the distance cutoff.

**Method.** Joined the tract and ACS files by 11-digit GEOID for 95 Pinal County tracts. “Relatively high poverty” means a tract poverty rate at or above the county 75th percentile (15.0%; below-poverty estimate / poverty universe). “Limited proximity” means a tract centroid at least 20 km straight-line from a recorded OPEN Arizona hospital (135 points). Candidates were grouped only if polygons share more than 1 m of boundary; corner-only contact was excluded. The mapped distance is not road travel time.

**Groups (ACS estimated population).** Cluster 1 has 5 tracts and 20,233 residents; pooled estimated poverty is 21.4% (4,307 below poverty). It spans central/western Pinal over a broad area (group centroid about 32.817°N, 111.968°W; envelope 32.507–33.310°N, 112.204–111.498°W). Tract-centroid hospital distances average 27.1 km (20.2–37.0). Cluster 2 has 3 tracts and 9,694 residents; pooled poverty is 20.1% (1,941). It lies in eastern Pinal (centroid about 32.842°N, 110.710°W; envelope 32.514–33.198°N, 111.185–110.448°W); distances average 36.2 km (25.2–48.7). Together: 29,927 estimated residents, 6,248 estimated below poverty.

**Robustness and limits.** At a 15 km cutoff, both groups are unchanged. At 25 km, the eastern three-tract group remains intact, while the western/central group contracts to two tracts. Relaxing the poverty threshold to the county 60th percentile preserves the five-tract group and expands the eastern group by one tract. This supports a useful, but not invariant, geographic signal—especially in the east. Check hospital locations/status and service type, road-network travel times, capacity, local barriers and current ACS uncertainty before resource decisions. One qualifying tract not connected to another is omitted from the cluster deliverable by design.
'''
open(ws+'/decision_note.md','w').write(note)
print('words',len(note.split()))