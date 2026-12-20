# Decision note

## Comparable profile and interpretation

The indicators diverge in ways that matter for local context. Maricopa has the largest absolute stocks (69 location-assigned OPEN hospital records, 9,705 reported beds, and 51,707 km of clipped mapped roads) and the highest road density (216.6 km/100 km²). Yet Pima’s per-capita hospital indicators are higher: 1.85 OPEN records and 2.79 reported beds per 1,000 residents, versus Maricopa’s 1.48 and 2.08. Thus Maricopa’s larger totals do not imply higher recorded provision per resident.

Pinal has the highest mapped road length per resident (37.1 km/1,000 people), but the lowest hospital-record rate (1.36/100,000) and reported-bed rate (0.76/1,000). Its road density is 137.2 km/100 km², between Maricopa and Pima. Pima has the lowest road density (105.6) despite a higher hospital-record and reported-bed rate than Maricopa. These are different measures of infrastructure stock and recorded facilities, not measures of travel-time access or whether roads connect residents to care.

## Basis and qualifications

Road lengths are line geometries clipped to county boundaries and measured in EPSG:26912; repeat rows sharing a LINEARID (identical geometries) were counted once. No MTFCC class filter was applied, so the total reflects all mapped line classes in the roads layer, not strictly drivable roadways. County areas use those same projected polygons. OPEN hospitals were assigned by point location. One OPEN record labeled Pima lies in Pinal by its coordinates, so location-based counts are Pinal 7 vs. source-label 6, and Pima 20 vs. source-label 21. Bed totals include only records with a reported bed count: 14 Maricopa, 3 Pinal, and 5 Pima OPEN records have missing beds; missing values were not treated as zero. Facilities include multiple hospital types. Population is the supplied 2024 estimate; road and hospital input dates are unspecified. Consequently, these data support comparative stock/rate descriptions only—not currentness, adequacy, quality, service mix, or effective access.
