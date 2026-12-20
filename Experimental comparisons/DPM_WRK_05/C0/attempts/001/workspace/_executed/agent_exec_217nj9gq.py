import os
W=os.environ['AGENT_WORKSPACE']
note='''# Decision note: Washington county roads and population (2024)

## Inventory and method

This inventory joins the supplied 2024 county population table to the 39 Washington county polygons and the Washington road-line layer. The mapped-road scope includes Census MTFCC S1100, S1200, S1400, S1500, S1630, S1640, S1730, and S1740: primary/secondary/local roads, vehicular trails, ramps, service drives, alleys, and private service roads. Walkways, stairs, bike paths, parking-lot roads, and internal-use features are excluded. Length is summed in miles after clipping lines to counties and projecting the clipped geometry to EPSG:5070 (metres). Each piece is assigned by spatial intersection—not the source `county_geoid`—so ordinary cross-county features contribute only their within-county length. A line coincident with a shared boundary is counted once, assigned to the lexically lowest GEOID. Per-capita length is road miles per 1,000 residents.

The CSV has 39 county rows; the GeoPackage has `county_roads` summary polygons and `road_segments` clipped line pieces. The included build script regenerates both from the three input files using `AGENT_DATA_DIR` and `AGENT_WORKSPACE`. Output totals are 170,153.239 mapped miles across 369,998 clipped pieces. County geometries and road pieces are stored in EPSG:4326; measured lengths use EPSG:5070.

## Limitations

These are mapped centerline lengths, not audited road mileage, unique routes, lane-miles, ownership, access, condition, or travel distance. Results depend on the supplied road coverage, line segmentation, classifications, topology, and chosen MTFCC scope; omitted classes and unmapped roads are not represented. The inputs provide no independent metadata or completeness assessment, and the supplied 2024 population values were not independently verified. County boundaries and road geometries may have positional or topology errors. Boundary-coincident geometry has inherently ambiguous county attribution; the deterministic rule prevents double counting but does not establish jurisdiction. County totals and per-capita ratios conceal within-county variation, and per-capita road length is not a measure of service adequacy. No land-only area adjustment is made.
'''
open(W+'/decision_note.md','w').write(note)
print('words',len(note.split()))