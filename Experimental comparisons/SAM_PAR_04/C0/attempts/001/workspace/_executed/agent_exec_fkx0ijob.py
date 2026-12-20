import os
W=os.environ['AGENT_WORKSPACE']
note='''# Decision note: Centre County hospital road context

## Result
The three recorded OPEN hospitals have different leaders by scale. At 500 m, hospital **19316823** (REHABILITATION, 73 beds) ranks first: **5.893 km** of mapped roads and **7.505 km/km²**. Hospital **20116828** (PSYCHIATRIC, 105 beds) is second (3.419 km; 4.353 km/km²), and **22916803** (GENERAL ACUTE CARE, 260 beds) is third (3.266 km; 4.159 km/km²). At 1,000 m the order reverses at the top: **22916803** ranks first (20.699 km; 6.589 km/km²), followed by **19316823** (15.073 km; 4.798 km/km²) and **20116828** (10.507 km; 3.345 km/km²). Thus the acute-care hospital improves two rank places; the rehabilitation and psychiatric records each fall one. Length and concentration rankings match at each radius because all buffers at a given radius have equal area.

Expanding from 500 m to 1,000 m adds mapped road length for every site (+9.179, +7.088, and +17.433 km respectively, in the order above). Concentration decreases for the rehabilitation and psychiatric hospitals but rises for the acute-care hospital, indicating its larger buffer contains proportionally more road length than its 500 m buffer.

## Method and interpretation
`analysis.py` selects PA hospital records with Centre County FIPS 42027 and status OPEN, projects points and roads to NAD83 / UTM zone 18N (EPSG:26918), clips county-attributed road centerlines to Centre County, and sums line length intersecting each 500 m and 1,000 m circular buffer. Concentration is mapped road kilometres divided by buffer square kilometres. All buffers are inside the county. All mapped road classes are included. Buffers are evaluated independently, so overlapping road segments count for each hospital they intersect; these are local context measures, not unique countywide road totals, traffic, access time, or road quality.

The input `name` field reads “Pennsylvania” for all three records, so identifiers and recorded facility types are used to distinguish sites. Rankings are descending (1 = highest); rank change is 1,000 m rank minus 500 m rank (positive means a fall).
'''
open(W+'/decision_note.md','w').write(note)
print('words',len(note.split()))