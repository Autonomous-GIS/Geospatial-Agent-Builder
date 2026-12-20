# Centre County road-length diagnosis

The disagreement is principally a **geographic inclusion-rule difference**, not a projection error. Filtering the road layer to `county_geoid=42027` selects **8,123 complete line records**, totaling **6,719.928 km (4,175.6 mi)** in EPSG:32618. Clipping those same records to the supplied Centre County polygon yields **6,582.460 km (4,090.2 mi)**. The full-record estimate is **137.468 km (85.4 mi), or 2.05% higher**.

This gap occurs because county-code selection counts complete features associated with Centre—even portions outside the polygon—whereas clipping counts only geometry inside this specific boundary. Of selected records, 192 do not intersect the polygon at all; 305 have more than 1 m outside. The dataset/boundary mismatch may reflect attribution, boundary representation, or source vintage; the inputs alone do not establish which. Do not silently treat these totals as interchangeable.

For method control, WGS84 geodesic length of the same full features is **6,717.969 km**, only 1.959 km (0.029%) from projected length. Thus CRS choice cannot explain the roughly 2.05% primary gap. Raw `.length` in EPSG:4326 is 71.380 **degrees**, not km or miles.

**Recommendation:** use the clipped estimate for road length physically inside the provided county boundary. Use the full-record estimate only when the intended statistic is full lengths of records assigned to Centre by `county_geoid`; label it accordingly. Neither estimate is a deduplicated unique-road network: all classes are included, and geometric overlaps/divided carriageways were not resolved. `analysis.py` documents and reproduces these rules; the CSV contains estimates and diagnostics.
