## Delivered: Parks & Schools Explorer

**Project:**  
`/bigdata/s0/abk6234/Agent-Maker/Agent-builder/Benchmark/Web_GIS/Question_02/Manual Specilized Agent/20261112T140908Z_167c5a6d/artifacts/webgis_b58666648793/webmap_f859bf438a`

The app includes NYC park footprints, Brooklyn school locations, and Brooklyn neighborhood boundaries. The data supports a **citywide overview and Brooklyn neighborhood views**—but school coverage is Brooklyn only, not citywide. That geographic coverage is the key assumption/limitation; the available data does not support a complete NYC-wide school view.

### Checks and limitations
- All three source datasets passed geospatial validation. The school points include **180 duplicate geometries**; those may represent colocated records and should not be interpreted as 600 distinct locations.
- API contract tests passed, including field redaction, page limits, and read-only behavior.
- Five-iteration local ASGI probe: parks p50 **35.92 ms** / 142,384 bytes; schools **12.93 ms** / 16,242 bytes; neighborhoods **152.79 ms** / 1,110,613 bytes. These are local measurements—not browser, network, or production performance results.
- Service contracts expose only selected fields. Field values have not had manual content review; licenses are unverified. Keep this local until those reviews are completed.
- The service is loopback-only, unauthenticated, and not approved for external publication. The OGC API subset is not certified.
- No basemap is configured. Leaflet is loaded from a CDN, so the browser needs access to that CDN; OSM tiles were not enabled.

### Run locally
Use the generated project with the provided local server command:

```bash
python web_gis_agent.py --serve --project-dir '/bigdata/s0/abk6234/Agent-Maker/Agent-builder/Benchmark/Web_GIS/Question_02/Manual Specilized Agent/20261112T140908Z_167c5a6d/artifacts/webgis_b58666648793/webmap_f859bf438a'
```

Do not open `index.html` using `file://`. Browser/mobile usability has not been tested.
