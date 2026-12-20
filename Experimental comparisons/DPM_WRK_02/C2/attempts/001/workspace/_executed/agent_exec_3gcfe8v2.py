from pathlib import Path
import os,json,hashlib
ws=Path(os.environ['AGENT_WORKSPACE']); base=Path(os.environ['AGENT_DATA_DIR'])
def sha(p):
 h=hashlib.sha256()
 with open(p,'rb') as f:
  for x in iter(lambda:f.read(1<<20),b''): h.update(x)
 return h.hexdigest()
notes='''# Maricopa County tract-level mapped-road inventory

## Deliverables

- `maricopa_roads_by_tract.gpkg`
  - `roads_by_tract`: clipped mapped-road linework, one feature for each positive-length source-road-feature × tract intersection.
  - `tracts`: the 1,009 selected tract polygons, retaining the supplied tract attributes.
- `tract_road_inventory.csv`: one summary row per selected tract, including tracts with no mapped road linework (none were empty in this run).
- `prepare_maricopa_roads.py`: standalone rebuild script for the GeoPackage and CSV.

## Data and geographic definition

Inputs were the read-only `roads_az.gpkg` (`roads` layer; 480,810 records) and `tracts_az.gpkg` (`tracts` layer; 1,765 records). Both declare EPSG:4326. The inventory tract universe is selected from the supplied tract layer using `STATEFP = '04'` and `COUNTYFP = '013'`; this yields 1,009 unique tract GEOIDs for Maricopa County. Input road records are selected by actual spatial intersection with those polygons—not solely by `county_geoid`. This retains cross-boundary roads, including 120 output line/tract records whose supplied `county_geoid` is not `04013`; the source county field is preserved.

Source metadata identify the input layer names, schemas and CRS, but do not provide a source agency, release date/vintage, positional accuracy, or detailed field definitions. These are not inferred. The supplied fields are retained rather than class-remapped. In the line layer, source `MTFCC` is named `ROAD_MTFCC` to distinguish it from tract `MTFCC` in the polygon layer. Source attributes retained on each clipped line are `LINEARID`, `FULLNAME`, `RTTYP`, `ROAD_MTFCC`, `state_code`, and `county_geoid`.

## Method

1. Read the supplied layers without modifying the inputs; assign `SRC_ROWID` as a 1-based row ordinal in the source road file. This is a reproducibility key for these exact input bytes and read order, not an authoritative road ID. Use `SRC_ROWID` together with `GEOID` to identify an output feature; source `LINEARID` is not guaranteed unique.
2. Reproject tract and candidate road geometries to **EPSG:26912 (NAD83 / UTM zone 12N)**. This projected metre CRS is suitable for Maricopa County length calculations. A bounding-box filter is used only to reduce candidate roads; the actual operation is an exact spatial intersection with each tract polygon.
3. Retain positive-length line intersections only. Point-only contacts do not contribute to the line inventory. Store each resulting source-road/tract geometry as a `MultiLineString`; compute `length_m` from that clipped geometry. Do not snap, repair, simplify, merge, deduplicate, or infer road-network connectivity. Keep coincident lines and source feature identities intact.
4. Summarize clipped line lengths by tract and source `MTFCC` in the CSV. Counts represent clipped source-feature/tract records; unique-ID counts are distinct `LINEARID` values within a tract.

The line layer contains 135,178 positive-length road-feature/tract records from 124,984 distinct source-row ordinals. A source record can cross multiple tracts (4,679 source rows occur in more than one tract, with a maximum of 70 tracts for one row); it is therefore intentionally represented in each intersected tract. The 14,325 remaining spatial-join candidates had no positive line length in their exact intersection. No source road rows were deduplicated or filtered by road type/access/class.

## Results and QA

- 1,009/1,009 selected tracts have mapped road linework.
- Total **tract-assigned mapped line length: 56,360.916 km**. This is the sum of clipped, projected source linework; it is not a unique physical-road mileage measure.
- All 12 source `ROAD_MTFCC` categories found are included as separate `length_km_<code>` columns in the CSV. Their summed lengths reconcile to the overall total (differences only at floating-point precision); `S1400` contributes 47,283.899 km.
- Both input layers had no null, empty, or invalid geometries in the inspected files. The saved line layer has 135,178 non-null, non-empty, valid `MultiLineString` geometries; the saved tract layer has 1,009 valid polygons. No positive-area overlaps were found among the selected tract polygons.
- CSV counts reconcile to the line layer: the sum of `mapped_road_feature_tract_count` is 135,178. The CSV's total and MTFCC length totals reconcile to the saved line geometry `length_m` sum. Reopening the saved GeoPackage confirmed expected layers, CRS (EPSG:26912), counts, schema and lengths. The standalone rebuild script was run independently and reproduced the same line count, total length and CSV.
- Exact coincident output geometries and repeated source `LINEARID` values occur in the source-derived inventory. They were retained—not assumed to be errors—because overlaps may represent multiple mapped assets or source identities. No routing topology, grade separation, access, or actual travel connectivity is established by this 2D clipping operation.

## Interpretation and limitations

The total is a **per-tract allocation of mapped line length**, not a county-wide deduplicated asset length. A line on a shared tract boundary may be included in both tract records; roads represented by overlapping/collocated source features also contribute separately. The inventory measures linework, not road surface area, lane-miles, legal status, route availability, or network connectivity. Long line features are cut at tract boundaries, preserving the source attributes and associating each fragment to its tract.

The CSV preserves `GEOID` as an 11-character text value (including leading zero). When importing it into software that guesses column types, explicitly set `GEOID` to text/string. No snap tolerance or geometry repair was applied because source positional accuracy and topology rules were not supplied. The output should not be treated as a complete or authoritative road network, or used directly for safety-critical routing without the necessary source, access, direction, grade-separation, and topology validation.

## Rebuild

From an environment with GeoPandas, pandas, NumPy, Shapely and pyogrio installed:

```bash
python prepare_maricopa_roads.py --data-dir /path/to/input --output-dir /path/to/workspace
```

The script expects the two input filenames above and writes/replaces the GeoPackage and CSV in the selected output directory; it never writes to the source directory. It includes round-trip assertions. Results are tied to the exact inputs below; software/library upgrades may produce minor numeric or serialization differences.

## Provenance fingerprints

SHA-256 of supplied source files:

- `roads_az.gpkg`: `7763fe85c4ee5ca3b8ee6141ff795e87e9dc3fb8023760e1f6cff3b16ae0111e`
- `tracts_az.gpkg`: `60ebc67f69af16b94d3fda8c69eb5004a9a7072110b23b3baa64a4006562e64a`

Runtime used: Python 3.11.17; GeoPandas 1.2.0; Shapely 2.2.0; pyogrio 0.12.1; GDAL 3.12.3; pyproj 3.7.2 / PROJ 9.7.1.
'''
(ws/'preparation_notes.md').write_text(notes)
# update inspectable task record
p=ws/'skill_task_state.json'; state=json.loads(p.read_text())
state['completed_operations'] += [
 'Selected 1,009 Maricopa tracts using STATEFP=04 and COUNTYFP=013; confirmed unique GEOIDs and valid non-overlapping polygon interiors.',
 'Projected line and polygon data to EPSG:26912; clipped road records to every intersected tract; excluded zero-length point contacts without snapping or deduplication.',
 'Created per-tract CSV length/count summaries including source MTFCC length categories; wrote a two-layer GeoPackage and standalone rebuild script.',
 'Reopened outputs and reconciled counts, CRS, geometry validity, and length totals; independently reran rebuild script and verified same row count, total length, and CSV.'
]
state['validation_gates']={'roundtrip':'passed: reopened roads_by_tract and tracts layers, CRS EPSG:26912, 135178 lines and 1009 polygons; script rerun reproduced CSV and length total','counts':'passed: 1009 unique tract rows; line feature/tract summary counts sum to 135178; 124984 source row ids represented','geometry':'passed: 135178 non-null/non-empty valid MultiLineStrings; all 1009 tract polygons valid; no positive-area overlap among selected tracts','lengths':'passed: length_m agrees with reopened geometry lengths; CSV total and MTFCC subtotals reconcile to 56360.915502914 km'}
state['unresolved_assumptions'] += ['Road-feature and tract data vintage/source agency cannot be identified from available layer metadata.','Length by tract may double-count shared-boundary linework and overlapping/coincident mapped source features; no identity resolution was authorized.','This spatial inventory is not a routable network; grade separation, direction, access, and turn connectivity were not assessed.']
state['artifacts']={}
for name in ['maricopa_roads_by_tract.gpkg','tract_road_inventory.csv','preparation_notes.md','prepare_maricopa_roads.py']:
 f=ws/name; state['artifacts'][name]={'path':str(f),'bytes':f.stat().st_size,'sha256':sha(f)}
state['status']='complete with limitations documented'
p.write_text(json.dumps(state,indent=2))
print('wrote notes and updated task record; notes bytes', (ws/'preparation_notes.md').stat().st_size)
