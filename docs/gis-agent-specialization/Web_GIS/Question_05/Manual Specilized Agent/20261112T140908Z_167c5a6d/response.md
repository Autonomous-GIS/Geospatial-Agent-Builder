## Explorer built

**Brooklyn Park Property & Public School Explorer** is a local, read-only map using the supplied park-property, Brooklyn school, and Brooklyn neighborhood layers. Brooklyn neighborhood polygons provide context; the park layer covers **all NYC**, not only Brooklyn. No basemap was added.

**Project:**  
`/bigdata/s0/abk6234/Agent-Maker/Agent-builder/Benchmark/Web_GIS/Question_05/Manual Specilized Agent/20261112T140908Z_167c5a6d/artifacts/webgis_abb9dc5afdb4/webmap_74fcae13ce`

To serve it, use the generated command:

```bash
python web_gis_agent.py --serve --project-dir '/bigdata/s0/abk6234/Agent-Maker/Agent-builder/Benchmark/Web_GIS/Question_05/Manual Specilized Agent/20261112T140908Z_167c5a6d/artifacts/webgis_abb9dc5afdb4/webmap_74fcae13ce'
```

Use the local address reported by the server; the project is supported on `127.0.0.1`, not for remote exposure. The browser uses Leaflet from a CDN.

## Evaluation evidence

- The source layers contain **2,061** park polygons, **600** school points, and **69** neighborhood polygons. All use **EPSG:4326**. Geodata validation passed for all three, with no blocking findings.
- The service contracts retain only selected fields: parks (`name311`, `borough`, `class`, `acres`), schools (`Name`), and neighborhoods (`nta2020`, `ntaname`). The server enforces these field allowlists; each page is capped at 250 features.
- **API contract tests passed**, including read/field-redaction, limit enforcement, invalid-bbox handling, field-query allowlists, and no-store checks.
- Five in-process ASGI samples measured: parks **37.01 ms p50 / 101.92 ms max**, schools **17.87 / 18.14 ms**, and neighborhoods **160.59 / 198.27 ms**. These are local service measurements, not browser or network performance; the park and school measurements are paged responses, not full-layer transfers.

## Limitations

There are **180 duplicate school geometries**, so coincident school records may overlap visually even though the supplied records remain in the service. No browser/device usability test was run, and the checks do not establish that every record was visually inspected. Supplied metadata was empty; license, currency, and field values have not been independently verified. The local API is read-only and unauthenticated, and is not a certified OGC API implementation.
