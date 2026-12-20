Created the runnable app at `Workspace/brooklyn-webgis/` and packaged it as `Workspace/brooklyn-webgis.zip`. The folder includes a README and validation report.

**Start locally:** run `python3 serve.py` from the app folder, then open `http://127.0.0.1:8000/`. The map is vector-only, with pan, zoom, layer toggles, search, feature details, and an accessible feature directory. School records at the same coordinate are grouped visually, while popups retain each record.

The read-only GeoJSON service provides `/api/collections`, `/api/collections/neighborhoods/items`, and `/api/collections/schools/items`. It supports a `bbox` filter; write methods are rejected.

Coverage is **69 supplied Brooklyn neighborhood polygons and 600 school point records**. Every point is covered by exactly one supplied polygon; the records occupy **420 distinct coordinate pairs**. These checks describe the supplied files, not independently verified completeness or currency. Data and API checks passed, including reconciliation of published geometries and original attributes with the inputs. Full browser visual and assistive-technology testing remains outstanding.
