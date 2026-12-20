from pathlib import Path
import os,json,pandas as pd
w=Path(os.environ['AGENT_WORKSPACE'])
note='''# Decision note

## Comparable profile and interpretation

The indicators diverge in ways that matter for local context. Maricopa has the largest absolute stocks (69 location-assigned OPEN hospital records, 9,705 reported beds, and 51,707 km of clipped mapped roads) and the highest road density (216.6 km/100 km²). Yet Pima’s per-capita hospital indicators are higher: 1.85 OPEN records and 2.79 reported beds per 1,000 residents, versus Maricopa’s 1.48 and 2.08. Thus Maricopa’s larger totals do not imply higher recorded provision per resident.

Pinal has the highest mapped road length per resident (37.1 km/1,000 people), but the lowest hospital-record rate (1.36/100,000) and reported-bed rate (0.76/1,000). Its road density is 137.2 km/100 km², between Maricopa and Pima. Pima has the lowest road density (105.6) despite a higher hospital-record and reported-bed rate than Maricopa. These are different measures of infrastructure stock and recorded facilities, not measures of travel-time access or whether roads connect residents to care.

## Basis and qualifications

Road lengths are line geometries clipped to county boundaries and measured in EPSG:26912; repeat rows sharing a LINEARID (identical geometries) were counted once. County areas use those same projected polygons. OPEN hospitals were assigned by point location. One OPEN record labeled Pima lies in Pinal by its coordinates, so location-based counts are Pinal 7 vs. source-label 6, and Pima 20 vs. source-label 21. Bed totals include only records with a reported bed count: 14 Maricopa, 3 Pinal, and 5 Pima OPEN records have missing beds; missing values were not treated as zero. Facilities include multiple hospital types. Population is the supplied 2024 estimate; road and hospital input dates are unspecified. Consequently, these data support comparative stock/rate descriptions only—not currentness, adequacy, quality, service mix, or effective access.
'''
(w/'decision_note.md').write_text(note)
# validation
r=pd.read_csv(w/'results.csv')
assert r.county.tolist()==['Maricopa','Pinal','Pima']
assert ((r.open_hospitals_location_assigned/r.population_2024_persons*100000-r.open_hospitals_per_100k_population).abs()<1e-5).all()
assert ((r.reported_open_beds_total/r.population_2024_persons*1000-r.reported_open_beds_per_1000_population).abs()<1e-5).all()
assert ((r.mapped_roads_km_clipped/r.county_area_km2*100-r.mapped_road_km_per_100_km2).abs()<1e-5).all()
assert ((r.mapped_roads_km_clipped/r.population_2024_persons*1000-r.mapped_road_km_per_1000_population).abs()<1e-5).all()
print('note words',len(note.split()),'csv rows',len(r),'file sizes',[(p.name,p.stat().st_size) for p in [w/'results.csv',w/'decision_note.md',w/'analysis.py']])
print(r[['county','open_hospitals_location_assigned','open_hospitals_source_county_label','reported_open_beds_total','open_hospitals_beds_missing','mapped_roads_km_clipped','mapped_road_km_per_100_km2','mapped_road_km_per_1000_population']].to_string(index=False))