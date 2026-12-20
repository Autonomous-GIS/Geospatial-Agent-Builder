# Map decision note

- **Purpose and extent:** Reference map for Centre County, Pennsylvania (county GEOID/FIPS 42027), with adjacent county outlines as quiet context. Only Centre County roads and qualifying hospitals are mapped.
- **Selection:** Hospitals are filtered to county FIPS 42027 and recorded status `OPEN` (case-insensitive); records without usable coordinates are excluded. Road categories use MTFCC: **major** = S1100 primary + S1200 secondary; **local** = S1400. Other road classes are omitted. Major count is 336 (29 primary; 307 secondary), local count is 6,709, and mapped OPEN hospital count is 3.
- **Count meaning:** Counts represent selected source feature records plotted, not unique route names, road length, capacity, or independently verified active facilities. Hospital status reflects the provided CSV only.
- **Design/CRS:** EPSG:32618 (UTM zone 18N) is suitable for this local map and metric scale bar. Local roads are subdued, major roads emphasized, and hospitals are labeled by type; the source name values are generic state-level text rather than facility names. Adjacent county polygons provide context only.
- **Inputs/provenance:** `roads_pa.gpkg`, `hospitals.csv`, and `counties.geojson` from supplied local inputs. No external basemap or unprovided data-date/accuracy claim is used. See `analysis.py` for reproducible filters and rendering.
