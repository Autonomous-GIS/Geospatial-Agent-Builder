import os
w=os.environ['AGENT_WORKSPACE']
note='''# Decision note: Arizona mapped road provision

## Measure and map design
The choropleth compares **mapped miles of primary, secondary and local roads (Census MTFCC S1100, S1200 and S1400) per 1,000 county residents**, using the supplied 2024 population estimates. This population-normalized rate avoids treating a larger road total in a populous county as automatically better provision. Five quantile classes help distinguish counties across the highly skewed range; the adjacent ranked panel gives each exact rate. `map_data.csv` also reports the road-mile numerator and population denominator.

## What it reveals
Values span **6.38 to 337.87 mapped miles per 1,000 residents**. Apache, La Paz and Coconino are highest; Maricopa, Pima and Pinal are lowest. This is a useful first-pass comparison of mapped network extent relative to resident population. The high rates in sparsely populated counties are consistent with extensive rural networks serving few residents; they are not, by themselves, evidence of better access or service. Lower metro-county rates likewise do not establish a road shortage.

## What it cannot establish
This is a county-level ratio, not a measure of road condition, capacity, safety, travel time, connectivity, accessibility, congestion, maintenance need, or equitable service. It does not account for land area, where people live, visitors/through-traffic, employment or trip demand. County averages conceal local disparities. The numerator is mapped line length for the three stated road classes only; excluded trails, ramps and other road-like features, data coverage, classification, boundary assignment and measurement error may affect comparisons. The supplied inputs do not establish completeness or a consistent observation date for the road network. Use this as a screening comparison, then assess network condition and demand at finer spatial scales before prioritizing investment.
'''
open(w+'/decision_note.md','w').write(note)
print('words',len(note.split()))
