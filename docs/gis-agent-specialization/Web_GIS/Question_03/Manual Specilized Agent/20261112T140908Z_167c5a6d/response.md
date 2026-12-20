Created the local interactive map and read-only geographic data service.

- **Map/project:**  
  `/bigdata/s0/abk6234/Agent-Maker/Agent-builder/Benchmark/Web_GIS/Question_03/Manual Specilized Agent/20261112T140908Z_167c5a6d/artifacts/webgis_2900e3aea650/webmap_6c15ae4096/`
- **Coverage:** 69 Brooklyn neighborhood polygons and 600 school point records, both in EPSG:4326. The map includes neighborhood and school layers with selected feature attributes. The source extents are approximately `[-74.042, 40.570, -73.834, 40.739]` for neighborhoods and `[-74.038, 40.574, -73.863, 40.727]` for schools.
- **Service fields:** School `Name`, `ATS`, `Geographic`; neighborhood `nta2020`, `ntaname`, `ntaabbrev`, `ntatype`, `boroname`. These are enforced as backend field allowlists; the service is read-only and loopback-only.
- **Evidence:** Geodata validation passed for both sources. All local API contract tests passed, including field redaction and page-limit checks. Five-iteration local ASGI profiling measured p50 response times of 16.56 ms for schools and 200.79 ms for neighborhoods; these are local measurements, not public-network or production performance.
- **Limitations:** The school data had 180 duplicate geometries. Source metadata and license were not supplied, and field-value review for sharing remains outstanding. The local OGC API implementation is partial and not certified. No basemap is included; the browser uses a Leaflet CDN.

To serve the project, run the generated command:

```bash
python web_gis_agent.py --serve --project-dir '/bigdata/s0/abk6234/Agent-Maker/Agent-builder/Benchmark/Web_GIS/Question_03/Manual Specilized Agent/20261112T140908Z_167c5a6d/artifacts/webgis_2900e3aea650/webmap_6c15ae4096'
```

Open it through that local server—not as a `file://` page. The service is not configured for external access or sharing.
