import os
w=os.environ['AGENT_WORKSPACE']
p=os.path.join(w,'analysis.py'); s=open(p).read()
s=s.replace('# TIGER-style MTFCC road classes retained as motor-vehicle road/access linework.\n# Walkways, bike paths, and special-use lines are not treated as road supply.', '# Operational MTFCC filter: retain the listed road-associated codes and exclude\n# S1710/S1720/S1820 as likely path/bikeway/special-use linework. Supplied labels\n# can be mixed, so this remains a mapped-road proxy rather than a ground-truth inventory.')
s=s.replace('Road mileage includes selected motor-vehicle MTFCC classes; see decision note.', 'Road mileage uses selected road-associated MTFCC codes; see decision note.')
open(p,'w').write(s)
n='''# Decision note: mapped road provision in Arizona counties

**Representation.** The map uses a sequential choropleth of geodesic mapped-road miles per 100 square miles of county land area. This intensive measure compares physical road-line coverage without rewarding a county merely for being larger. It is not a measure of connectivity. Five equal-count quantile classes (three counties each) support comparison without implying false precision; exact indicators are shown in the map table and `map_data.csv`. Rank numbers on the map correspond to descending area-normalized density.

**What it reveals.** Maricopa is highest by area density (349.03 mi/100 sq mi), while Greenlee is lowest (77.10). The population-normalized comparison changes the picture substantially: Maricopa is last at 6.87 mapped mi/1,000 residents, whereas Apache is first at 377.30 (and third by area density). This demonstrates why a planning comparison depends on the denominator; sparse-population counties can have very high road mileage per resident.

**Measure and limits.** Road mileage is geodesic length of supplied linework, summed by the supplied county assignment. Included MTFCC codes: S1100, S1200, S1400, S1500, S1630, S1640, S1730, S1740, S1750, S1780. Codes S1710, S1720, S1820 are excluded as a conservative path/bikeway/special-use filter (211.63 mi in the source). Feature names/types can be mixed, so this is an operational mapped-road proxy, not a verified inventory of motor-vehicle-accessible roads. County land area is supplied `CENSUSAREA` (sq mi); population is supplied 2024 county population. County-boundary lines are not reallocated.

These are mapped mileage ratios—not road condition, capacity, access, travel time, service quality, or equity measures. County averages conceal within-county gaps and road location relative to settlements; the population denominator also does not distinguish residents’ needs or roadway function. Inventory date/completeness and positional accuracy are not documented in the inputs. Treat results as a county-scale screening comparison, not a finding that any county is underserved.
'''
open(os.path.join(w,'decision_note.md'),'w').write(n)
print('words',len(n.split()))