from pathlib import Path
import os
W=Path(os.environ['AGENT_WORKSPACE'])
note='''# Arizona county profile: recorded hospitals and mapped roads

## Result
The indicators describe different local contexts. **Pinal** has the greatest clipped road length per resident (37.28 km per 1,000 people), but the lowest recorded OPEN-hospital count rate (1.17 per 100,000) and lowest known recorded beds per resident (0.485 per 1,000). Its road length per land area is also the lowest of the three (1.38 km/km²). This is a contrast between mapped linear infrastructure and recorded hospital provision—not proof that roads provide effective access or that hospital supply is inadequate.

**Pima** has the highest recorded OPEN-hospital rate (1.94 per 100,000) and known recorded beds per resident (2.923), while having the lowest road density by land area (1.05 km/km²). **Maricopa** has the most OPEN records (69) and greatest road density (2.17 km/km²), but its hospital rate (1.48 per 100,000) is between Pima and Pinal. Thus absolute counts/lengths and population- or area-normalized indicators do not tell the same story.

## Method and limits
OPEN status and county assignment use the supplied hospital CSV's status and county FIPS. Road lines were intersected with each county polygon and measured in EPSG:5070; road km are territorial clipped lengths, not full lengths of any feature crossing a boundary. Density uses supplied Census land area converted from square miles. Population denominators are the supplied 2024 estimates. Results remain separate indicators; no composite score is constructed.

Bed totals are **known recorded beds only**: beds are missing for 14/69 Maricopa, 3/6 Pinal, and 5/21 Pima OPEN records. They are not complete capacity estimates. One OPEN hospital record assigned to Pima by FIPS has coordinates within Pinal; the reported counts retain its supplied assignment (coordinate-based reassignment would shift one count). Inputs do not establish source vintage/completeness for roads or hospital records. Road length does not measure traffic capacity, condition, travel time, reliability, or access; OPEN records and reported beds do not establish actual service hours, staffed beds, care quality, or need. These descriptive inventories cannot establish adequacy or causality.

See `results.csv` for county values and `analysis.py` for the reproducible workflow. Inputs used: `hospitals.csv`, `roads_az.gpkg`, `counties.geojson`, and `county_population.csv`.
'''
(W/'decision_note.md').write_text(note)
print('word count',len(note.split()))
