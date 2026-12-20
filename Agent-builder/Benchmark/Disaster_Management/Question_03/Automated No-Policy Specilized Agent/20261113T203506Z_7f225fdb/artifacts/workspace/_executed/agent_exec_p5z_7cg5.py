import os,json
W=os.environ['AGENT_WORKSPACE']
report='''# Hurricane Ida flooding — Lancaster study area
## Retrospective internal situation report

**Product type:** retrospective GIS screening, based only on the four supplied project datasets. **Not** an official incident situation report, validated flood boundary, damage assessment, or operational product. The supplied footprint’s mapping method, acquisition time, completeness, and positional accuracy were not documented in the available files.

### Situation summary
The supplied 2021 Ida footprint layer contains 29 polygons with a combined mapped area of **about 0.798 km²** (calculated after projection to EPSG:26918). It intersects **five 2020 Census tracts** in the Lancaster study area. This is a spatial screening of the provided footprint, not evidence that every intersected location was inundated or that people/assets there were damaged.

The supplied Conestoga gauge daily-discharge series shows a sharp rise during the event period: **3,170 cfs on 1 September**, a series maximum of **13,800 cfs on 2 September**, then **1,850 cfs on 3 September**. For comparison, the 25–31 August daily values had a median of **402 cfs** (maximum 973 cfs). The 2 September value is about 34 times that pre-event median. These are daily values from the supplied file, not an instantaneous crest, stage, flood depth, or a local measurement at every part of the footprint. No recurrence interval or flood threshold was inferred.

The supplied 2020–21 school point layer has **zero school points intersecting** the footprint. That geometric result does not establish that schools had no access issues, closures, damage, or service disruption.

### Spatial findings
- Footprint: 29 polygon features; total union area approximately **797,942 m² (0.798 km²)**, calculated in **EPSG:26918 / metres**.
- Census context: 5 tracts intersect. Their full tract populations total **22,680** (2020 field `P1_001N`), but that is the population of whole tracts, not the population within the mapped footprint.
- A simple tract-area-weighted allocation gives an illustrative total of approximately **864 people**. This is **not a defensible exposed-person estimate**: it assumes uniform population over each tract, ignores where people live and the character of the mapped footprint, and inherits all footprint uncertainty. It is therefore excluded from the map as an impact count and should not be used for response, recovery eligibility, or resource allocation.
- No supplied building, address, road closure, damage, rescue, shelter, rainfall, or service-disruption layer was available for this analysis. Hazard footprint, exposure, vulnerability, and observed consequences remain distinct and are not collapsed into a risk score.

| Intersected 2020 tract | Full-tract population | Footprint overlap (km²) | Share of tract area |
|---|---:|---:|---:|
| 118.02 | 6,132 | 0.025 | 0.59% |
| 134 | 3,016 | 0.385 | 18.53% |
| 132.02 | 6,042 | 0.152 | 2.22% |
| 133.01 | 4,471 | 0.228 | 2.56% |
| 2 | 3,019 | 0.008 | 0.69% |

*Overlap values rounded; area-weighted population proxy is approximately 864 only under the uniform-within-tract assumption.*

### Internal planning implications
1. Treat the footprint as a **candidate screening extent**, not a verified waterline or damage boundary. Before using it to target recovery or make claims about affected neighborhoods, obtain its source documentation and compare it with authoritative event imagery, flood observations, and local/official incident records.
2. If estimating people or assets potentially exposed, intersect a validated footprint with appropriately current building/address or fine-resolution population data; inspect residential versus non-residential areas, account for positional uncertainty, and validate with local records. Do not allocate population uniformly across these tracts.
3. A zero school-point intersection is not a clearance finding. Confirm impacts and access/service status from school districts and emergency-management records.
4. The gauge series indicates a large short-lived increase at the monitored gauge. For detailed timing, stage, flood extent, or neighborhood conditions, obtain the gauge’s authoritative metadata and higher-frequency stage/discharge data, and pair those with local observations. Gauge discharge alone does not specify local inundation.
5. For a consequential internal or public product, document footprint provenance, date/time/time zone, coordinate reference system, mapping scale, uncertainty, validation, and update/supersession status. This current map should not be used as a live operational layer.

### Inputs and method
- `ida_2021_lancaster_footprint.gpkg`: 29 polygons, EPSG:4326; layer attributes contain `gridcode=1`. The file provides no method/accuracy metadata.
- `lancaster_2020_population_tracts.gpkg`: 116 tract polygons, EPSG:4269; population field `P1_001N`.
- `schools_lancaster_2021.gpkg`: 114 school points, EPSG:4269; school year 2020–2021.
- `conestoga_gauge_daily_2021.csv`: 2021 daily discharge values in cfs; file labels agency `USGS`, site number `1576500`, qualifier `A`. Site metadata and the measurement statistic were not independently checked.

Inputs were projected to EPSG:26918 for area and spatial intersection operations. Tract overlap is polygon intersection; school result is point-in-footprint intersection. Gauge summary uses the supplied daily values. No independent footprint validation, damage validation, or authoritative event-record reconciliation was possible from the supplied files.

### Map
![Retrospective internal screening map](ida_2021_lancaster_incident_map.png)

**Handling:** internal planning reference only. Do not present the footprint as confirmed observed extent or the results as official impacts.
'''
p=os.path.join(W,'ida_2021_lancaster_situation_report.md');open(p,'w').write(report)
# compact machine-readable summary
stats={'footprint_area_km2':0.7979416827324842,'footprint_features':29,'tract_intersections':5,'full_population_in_intersected_tracts':22680,'area_weighted_population_proxy':864.2670026191712,'schools_point_intersections':0,'gauge_daily_discharge_cfs':{'2021-08-25_to_31_median':402,'2021-08-25_to_31_max':973,'2021-09-01':3170,'2021-09-02_series_max':13800,'2021-09-03':1850}}
open(os.path.join(W,'ida_2021_lancaster_summary.json'),'w').write(json.dumps(stats,indent=2))
# Update task record
s=json.load(open(os.path.join(W,'skill_task_state.json')));s['verified_evidence']=['Inspected all supplied data schemas/records; footprint 29 polygons, tract layer 116 features, school layer 114 points, gauge daily CSV.','Projected layers to EPSG:26918; union footprint area 0.7979417 km2; five tract intersections; zero school point intersections.','Gauge values: pre-period Aug25-31 median 402 cfs; Sep1 3170; Sep2 maximum 13800; Sep3 1850.','Map visually inspected; first draft layout corrected and revised map visually checked.'];s['artifacts']=['ida_2021_lancaster_incident_map.png','ida_2021_lancaster_situation_report.md','ida_2021_lancaster_summary.json','skill_task_state.json'];s['completed_operations'] += ['Created map with footprint, tract context, schools, hydrograph and limitations.','Created retrospective internal Markdown situation report and machine-readable summary.','Visually inspected final map for layout and caveat legibility.'];s['next_action']='Deliver artifacts with clear screening-only interpretation.';open(os.path.join(W,'skill_task_state.json'),'w').write(json.dumps(s,indent=2))
print('report bytes',len(report),'files',os.path.getsize(os.path.join(W,'ida_2021_lancaster_incident_map.png')),os.path.getsize(p))