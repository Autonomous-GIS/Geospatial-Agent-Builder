import os,json
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE'])
note='''# Decision note — Washington county road-length map

**Decision.** Total mapped road-feature length is a valid inventory total, but it is not a fair stand-alone comparison of road provision or need. Large/populous counties tend to have more total kilometers; the original map puts King first (24,388 km) and makes small-population counties look deficient without accounting for residents or land extent. It cannot establish access, capacity, condition, public availability, or service quality.

**Improved view.** `revised_map.png` pairs the raw-total ranking with exact-geometry-deduplicated road km per 1,000 residents (2024 population). Both use the same five within-state rank classes (1 = lowest), so colors compare rank—not amounts. The normalization reframes relative stock per resident, not equitable access. `map_data.csv` retains raw and deduplicated totals, rates, land-area density, and ranks for audit.

**Meaningful change.** King moves from highest raw total (rank 39/39) to lowest per-capita stock (10.31 km/1,000; rank 1); Clark is rank 20 to 2, Pierce 36 to 3, Snohomish 33 to 4, and Spokane 35 to 7. These urban counties are the strongest *relative per-resident screening flags*, not proven underserved places. Conversely, Garfield moves from total rank 3 to per-capita rank 38 (689.47 km/1,000), and Columbia from 5 to 36 (430.20): low totals alone overstate scarcity where populations are small. A land-area lens differs again: Jefferson has the lowest road km per 100 land km² (77), so sparse spatial coverage remains a separate concern.

**Data caveats.** Lines were measured after projection to EPSG:5070 and joined by county GEOID; all 39 county joins and 2024 population values were present. Exact duplicate geometries within each county account for 12,231.9 km (4.42%) of the feature sum, including 22.7% in Island County. They were removed only for the revised centerline sensitivity; overlapping named roads may be legitimate, so source lineage is needed to settle this. County boundary-line features may still be represented in each county. Road vintage/completeness is unspecified. Treat both rates as screening indicators, not a verdict on service equity.
'''
(w/'decision_note.md').write_text(note)
print('words',len(note.split()))
# update inspectable state record
st_path=w/'skill_task_state.json'; st=json.loads(st_path.read_text())
st['operations_completed']=['Filtered 39 WA county polygons; matched all 39 to road feature county GEOIDs and 2024 population.','Projected line geometries to EPSG:5070 and summed feature lengths; created within-county exact-geometry-deduplicated sensitivity.','Calculated per-capita and land-area rates and within-state ranks; compared original versus normalized rankings.','Exported original map, paired revised rank maps, comparison CSV, decision note and reproducible Python script; inspected both map images and corrected southern label overlap.']
st['verified_evidence'].update({'road feature count':374761,'raw feature length total km':276675.3823,'within-county exact-geometry unique total km':264443.5138,'exact duplicate excess km':12231.8685,'exact duplicate excess percent':4.421,'county joins missing':0,'population joins missing':0,'revised map visual inspection':'39 counties shown; shared ordinal legend; Columbia/Garfield labels corrected'})
st['artifacts']=['original_map.png','revised_map.png','map_data.csv','decision_note.md','analysis.py','skill_task_state.json']
st['unresolved_assumptions']=['Deduplication of exact coincident geometries is a sensitivity for unique centerline extent; overlapping named features could represent legitimate separate inventory.','Road inventory vintage/completeness/access status are not supplied; centerline length cannot imply service or accessibility.','Per-capita denominator is 2024 population; land-area measure is a different diagnostic and neither accounts for travel demand, urban form or road function.']
st['validation_gates']=['39 WA county GEOIDs represented; every population and road total joined','Lengths measured after EPSG:5070 reprojection','Original raw measure and revised normalized sensitivity both retained in CSV and maps','Rank change claims checked against source-value table','Legend and missing category checked; zero/missing county category absent','Visual inspection: county names and map elements legible; Columbia/Garfield overlap corrected','Decision note no more than 400 words']
st['next_action']='Completed; deliver requested artifacts.'
st_path.write_text(json.dumps(st,indent=2))
