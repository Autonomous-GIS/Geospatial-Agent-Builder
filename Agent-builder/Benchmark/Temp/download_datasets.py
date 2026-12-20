#!/usr/bin/env python3
"""Download *candidate source data* for the 10 x 5 GIS agent benchmark.

This script intentionally does not create evaluation answers, synthetic defects,
validated benchmark inputs, or GIS agents. It records exact provenance and reports
which data still need manual acquisition and scientific preparation.

Python 3.11+, standard library only.
"""
from __future__ import annotations

import argparse
import csv
from datetime import datetime, timezone
import hashlib
import io
import json
import os
from pathlib import Path
import sys
import tempfile
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode, urlsplit
from urllib.request import Request, urlopen
import zipfile

ROOT = Path(__file__).resolve().parent
DEFAULT_OUTPUT = ROOT / "data"
MAX_PAGES = 200
PAGE_SIZE = 5000
PACKS = {
    "CART": "N01 N02 F01 F02", "DPM": "N04 N05 N06 N01",
    "SPA": "N01 N02 N03 F01 F02", "MOD": "M01 H01 E02 F01",
    "WEB": "N01 N02 N03", "URB": "N05 N06 N01 N04 F02",
    "HYD": "H01 H02 H03 H04", "ENV": "E01 E02 H01",
    "PHL": "P01 P02 F01 F02", "DIS": "D01 D02 F03 F01 L01",
}
PACKS = {k: v.split() for k, v in PACKS.items()}

# Only official/public metadata or directly documented download links appear here.
# 'manual' means no verified, bounded, reproducible direct acquisition yet.
SOURCES = {
    "N01": dict(title="NYC 2020 NTAs", kind="direct", publisher="NYC DCP", vintage="2020 geography; changing release",
        files=[("nyc_nta_2020.geojson", "https://data.cityofnewyork.us/api/v3/views/9nt8-h7nd/query.geojson?accessType=DOWNLOAD")],
        landing="https://data.cityofnewyork.us/d/9nt8-h7nd", note="NTAs are not interchangeable with 2024 ACS tract estimates."),
    "N02": dict(title="NYC Parks properties", kind="direct", publisher="NYC Parks", vintage="current changing release",
        files=[("nyc_parks_properties.geojson", "https://data.cityofnewyork.us/api/v3/views/enfh-gkve/query.geojson?accessType=DOWNLOAD")],
        landing="https://data.cityofnewyork.us/d/enfh-gkve", note="Each record is an acquisition, not necessarily usable public park area."),
    "N03": dict(title="NYC DOE schools", kind="arcgis_item", publisher="NYC DOE", vintage="changing hosted layer",
        item="6efdafa586d6436fa4d01f69d353e521", landing="https://www.arcgis.com/home/item.html?id=6efdafa586d6436fa4d01f69d353e521&sublayer=0",
        note="Check actual school year and duplicate school campuses."),
    "N04": dict(title="NYC City Planning Facilities (FacDB)", kind="direct", publisher="NYC DCP", vintage="changing release (26v1 observed November 2026)",
        files=[("nyc_facdb.csv", "https://data.cityofnewyork.us/api/v3/views/ji82-xba5/export.csv?accessType=DOWNLOAD")],
        landing="https://data.cityofnewyork.us/d/ji82-xba5", note="Records represent programs/facilities; several may occupy one site."),
    "N05": dict(title="NYC PLUTO attributes, Brooklyn and Bronx", kind="socrata", publisher="NYC DCP", vintage="changing PLUTO release",
        host="data.cityofnewyork.us", dataset="64uk-42ks", extension="csv", large=True,
        subsets=[("bronx", "borough = 'BX'"), ("brooklyn", "borough = 'BK'")],
        landing="https://data.cityofnewyork.us/d/64uk-42ks", note="PLUTO lot identifiers do not always match DOF base-lot geometry; validate joins."),
    "N06": dict(title="NYC Digital Tax Map polygons, Brooklyn and Bronx", kind="socrata", publisher="NYC DOF", vintage="monthly-changing tax map",
        host="data.cityofnewyork.us", dataset="i38t-6if2", extension="geojson", large=True,
        subsets=[("bronx", "boro = '2'"), ("brooklyn", "boro = '3'")],
        landing="https://data.cityofnewyork.us/d/i38t-6if2", note="Large polygons. Version may not match PLUTO; reject mismatched joins."),
    "F01": dict(title="2024 Census TIGER tracts", kind="direct", publisher="US Census Bureau", vintage="TIGER 2024",
        files=[(f"tl_2024_{state}_tract.zip", f"https://www2.census.gov/geo/tiger/TIGER2024/TRACT/tl_2024_{state}_tract.zip") for state in ("36", "42", "34")],
        landing="https://www.census.gov/geographies/mapping-files/time-series/geo/tiger-line-file.2024.html", note="Use GEOID and correct 2020/2024 tract vintage; roads not included."),
    "F02": dict(title="ACS 2020–2024 5-year tract population", kind="census", publisher="US Census Bureau", vintage="ACS 2024 5-year",
        census="acs", landing="https://www.census.gov/data/developers/data-sets/acs-5year/2024.html",
        note="ACS estimates and MOEs; tract-to-NTA aggregation needs a 2020 geography crosswalk."),
    "F03": dict(title="2020 Decennial Census Lancaster population", kind="census", publisher="US Census Bureau", vintage="2020 Decennial P.L. 94-171",
        census="dec", landing="https://api.census.gov/data/2020/dec/pl.html",
        note="2020 counts serve as an event-era proxy, not observed persons present during 2021 flooding."),
    "O01": dict(title="Pennsylvania OSM road network", kind="manual", publisher="OpenStreetMap/Geofabrik", vintage="changing",
        landing="https://download.geofabrik.de/north-america/us/pennsylvania.html", note="Full state is very large; crop a licensed local extract, document ODbL attribution."),
    "M01": dict(title="EPA 2024 annual monitor concentrations", kind="direct", publisher="US EPA", vintage="2024 annual AQS (revised periodically)",
        files=[("annual_conc_by_monitor_2024.zip", "https://aqs.epa.gov/aqsweb/airdata/annual_conc_by_monitor_2024.zip")],
        landing="https://aqs.epa.gov/aqsweb/airdata/download_files.html", note="Filter parameter 88101 PM2.5 with geographic coverage and monitor validity checks."),
    "H01": dict(title="USGS 3DEP 1/3 arc-second Lancaster DEM", kind="tnm_discovery", publisher="USGS 3DEP", vintage="changing DEM tiles", large=True,
        landing="https://apps.nationalmap.gov/downloader/", note="Indexes tiles for a small Lancaster bbox; select exact 1/3 arc-second products and clip only after review."),
    "H02": dict(title="USGS WBD and hydrography", kind="manual", publisher="USGS", vintage="changing WBD/3DHP",
        landing="https://www.usgs.gov/national-hydrography/access-national-hydrography-products", note="Download matching HUC/geography and record product version; retired NHD is not current 3DHP."),
    "H03": dict(title="USGS Conestoga River gauge history", kind="direct", publisher="USGS", vintage="historical Aug–Nov 2021",
        files=[("usgs_01576500_daily_2021.rdb", "https://waterservices.usgs.gov/nwis/dv/?format=rdb&sites=01576500&startDT=2021-08-01&endDT=2021-11-30&parameterCd=00060&siteStatus=all")],
        landing="https://waterdata.usgs.gov/monitoring-location/USGS-01576500", note="NWIS legacy historical endpoint; if retired, use the modern USGS daily-values API. Units are cfs."),
    "H04": dict(title="NRCS SSURGO soils", kind="manual", publisher="USDA NRCS", vintage="survey-version specific",
        landing="https://www.nrcs.usda.gov/resources/data-and-reports/soil-survey-geographic-database-ssurgo", note="Requires selected survey area plus hydrologic-group table joins and land-cover assumptions."),
    "E01": dict(title="Landsat Collection 2 Level-2 surface reflectance", kind="stac_discovery", publisher="USGS Landsat", vintage="scene-specific 2020/2024", large=True,
        landing="https://landsatlook.usgs.gov/stac-browser/", note="Discovery only: select compatible dates, download reflectance and QA bands using approved scene asset links."),
    "E02": dict(title="Annual NLCD 2020/2024 land cover", kind="manual", publisher="USGS/MRLC", vintage="Annual NLCD product/version specific", large=True,
        landing="https://www.mrlc.gov/viewer/", note="Viewer creates region/time-clipped files for delivery; do not download entire CONUS by default."),
    "P01": dict(title="CDC PLACES 2024 census-tract modeled indicators, NY", kind="socrata", publisher="CDC", vintage="2024 PLACES release (modelled)",
        host="data.cdc.gov", dataset="k9zj-b28y", extension="csv", subsets=[("new_york", "stateabbr = 'NY'")],
        landing="https://data.cdc.gov/d/k9zj-b28y", note="Modeled prevalence is not observed cases. Do not confuse geography vintages."),
    "P02": dict(title="CDC/ATSDR SVI 2022 tract data", kind="manual", publisher="CDC/ATSDR", vintage="2022 SVI",
        landing="https://atsdr.cdc.gov/place-health/php/svi/svi-data-documentation-download.html", note="Select 2022 + tracts + national or NY-ranking universe; import CSV and preserve source metadata."),
    "L01": dict(title="NCES 2020–21 public school locations", kind="direct", publisher="NCES", vintage="2020–21 CCD school year",
        files=[("EDGE_GEOCODE_PUBLICSCH_2021.zip", "https://nces.ed.gov/programs/edge/data/EDGE_GEOCODE_PUBLICSCH_2021.zip")],
        landing="https://catalog.data.gov/dataset/public-school-locations-2020-21", note="Subset Lancaster PA by county FIPS 42071; not current NYC schools."),
    "D01": dict(title="USGS Ida 2021 Lancaster flood extent", kind="sciencebase_discovery", publisher="USGS", vintage="2021 event, 2026 publication", large=True,
        landing="https://doi.org/10.5066/P14NXKVR", item="691dc783d4be02142cbce1cc",
        note="Discovery only. Select Lancaster/Conestoga extent, depths, and high-water marks; don't substitute other events."),
    "D02": dict(title="FEMA National Flood Hazard Layer", kind="manual", publisher="FEMA", vintage="effective-date dependent", large=True,
        landing="https://msc.fema.gov/nfhl", note="Regulatory hazard zone is not the observed 2021 Ida flood footprint."),
}


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def atomic_json(path: Path, value: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, suffix=".tmp", delete=False) as f:
        tmp = Path(f.name)
        json.dump(value, f, indent=2, ensure_ascii=False)
        f.write("\n")
    tmp.replace(path)


def valid_https(url: str) -> str:
    p = urlsplit(url)
    if p.scheme != "https" or not p.hostname or p.username or p.password:
        raise ValueError("Only public HTTPS sources are supported")
    return url


def request(url: str, *, timeout: int = 50):
    valid_https(url)
    req = Request(url, headers={"User-Agent": "GIS-Agent-Builder-Benchmark-Data/1.0", "Accept": "*/*"})
    last = None
    for attempt in range(4):
        try:
            response = urlopen(req, timeout=timeout)
            if urlsplit(response.url).scheme != "https":
                response.close()
                raise ValueError("Unsafe HTTP redirect")
            return response
        except HTTPError as exc:
            last = exc
            if exc.code not in (429, 500, 502, 503, 504) or attempt == 3:
                raise
            time.sleep(min(12, 2 ** attempt + 1))
        except (URLError, TimeoutError) as exc:
            last = exc
            if attempt == 3:
                raise
            time.sleep(min(12, 2 ** attempt + 1))
    raise RuntimeError(f"Request failed: {last}")


def read_bytes(url: str, *, limit_mb: int = 20) -> bytes:
    with request(url) as resp:
        result = resp.read(limit_mb * 1024 * 1024 + 1)
    if len(result) > limit_mb * 1024 * 1024:
        raise ValueError(f"Response exceeds metadata limit {limit_mb} MB")
    if not result or result.lstrip()[:30].lower().startswith(b"<!doctype html"):
        raise ValueError("Received empty/HTML page instead of data")
    return result


def read_json(url: str) -> dict:
    obj = json.loads(read_bytes(url))
    if not isinstance(obj, dict) or "error" in obj or "errorCode" in obj:
        raise ValueError(f"Unexpected API response from {url[:140]}")
    return obj


def verify_file(path: Path) -> dict:
    """Cheap structural validation; *not* scientific/geographic verification."""
    n = path.stat().st_size
    if n < 8:
        raise ValueError(f"File appears truncated ({n} bytes): {path}")
    ext = path.suffix.lower()
    if ext == ".zip":
        with zipfile.ZipFile(path) as z:
            if not z.namelist() or z.testzip() is not None:
                raise ValueError("Invalid ZIP or failed CRC check")
            count = len(z.namelist())
        return {"format": "zip", "members": count}
    if ext in (".json", ".geojson"):
        with path.open(encoding="utf-8") as f:
            data = json.load(f)
        if not isinstance(data, dict):
            raise ValueError("Expected a JSON object")
        if ext == ".geojson" and (data.get("type") != "FeatureCollection" or not data.get("features")):
            raise ValueError("GeoJSON has no features")
        return {"format": ext[1:], "features": len(data.get("features", [])) if ext == ".geojson" else None}
    if ext == ".csv":
        with path.open(encoding="utf-8-sig", newline="") as f:
            reader = csv.reader(f)
            h, first = next(reader, []), next(reader, [])
        if len(h) < 2 or len(first) != len(h):
            raise ValueError("CSV has no valid header/data row")
        return {"format": "csv", "columns": len(h)}
    if ext == ".rdb":
        with path.open(encoding="utf-8", errors="replace") as f:
            t = f.read(150000)
        if "agency_cd" not in t or "USGS" not in t:
            raise ValueError("No USGS gauge rows in RDB response")
        return {"format": "rdb"}
    if ext in (".tif", ".tiff"):
        with path.open("rb") as f:
            sig = f.read(4)
        if sig not in (b"II*\x00", b"MM\x00*"):
            raise ValueError("Invalid TIFF magic bytes")
        return {"format": "tiff"}
    return {"format": "binary"}


class Fetcher:
    def __init__(self, output: Path, *, max_mb: int, allow_large: bool):
        self.out = output.resolve()
        self.out.mkdir(parents=True, exist_ok=True)
        self.max_mb = max_mb
        self.allow_large = allow_large
        self.manifest_path = self.out / "manifest.json"
        self.manifest = json.loads(self.manifest_path.read_text()) if self.manifest_path.is_file() else {"schema_version": 1, "sources": {}}
        self.manifest.setdefault("sources", {})

    def store(self, sid: str, name: str, url: str, *, data: bytes | None = None, local_file: Path | None = None) -> dict:
        valid_https(url)
        if Path(name).name != name or name.startswith("."):
            raise ValueError("Unsafe output name")
        folder = self.out / "raw" / sid
        folder.mkdir(parents=True, exist_ok=True)
        target = folder / name
        old = self.manifest["sources"].get(sid, {})
        if target.exists() and any(d.get("name") == name for d in old.get("files", [])):
            record = next(d for d in old["files"] if d["name"] == name)
            if sha256(target) == record.get("sha256"):
                print(f"  reuse {target.relative_to(self.out)}")
                return record
            raise ValueError(f"Existing file changed: {target}; do not overwrite a benchmark snapshot")
        if target.exists():
            raise ValueError(f"File exists without matching manifest: {target}")
        # Keep the actual extension on the temporary filename for format checks.
        tmp = folder / (".download_" + name)
        if tmp.exists():
            tmp.unlink()  # Remove an incomplete prior attempt, never a committed source.
        size = 0
        try:
            if data is not None and local_file is not None:
                raise ValueError("Provide data bytes OR a local file")
            if data is not None:
                if len(data) > self.max_mb * 1024 * 1024:
                    raise ValueError("Data exceeds --max-mb")
                tmp.write_bytes(data)
            elif local_file is not None:
                if local_file.stat().st_size > self.max_mb * 1024 * 1024:
                    raise ValueError("File exceeds --max-mb")
                local_file.replace(tmp)  # Same output filesystem; no huge memory copy.
            else:
                with request(url) as r, tmp.open("wb") as f:
                    clen = r.headers.get("Content-Length", "")
                    if clen.isdigit() and int(clen) > self.max_mb * 1024 * 1024:
                        raise ValueError("Server reports a file larger than --max-mb")
                    for block in iter(lambda: r.read(1024 * 256), b""):
                        size += len(block)
                        if size > self.max_mb * 1024 * 1024:
                            raise ValueError("File exceeds --max-mb")
                        f.write(block)
            checked = verify_file(tmp)
            tmp.replace(target)
        except Exception:
            tmp.unlink(missing_ok=True)
            raise
        record = {"name": name, "relative_path": str(target.relative_to(self.out)), "source_url": url,
                  "downloaded_utc": now(), "sha256": sha256(target), "bytes": target.stat().st_size,
                  "structural_check": checked}
        entry = self.manifest["sources"].setdefault(sid, {"files": []})
        # Existing skipped_large/manual/discovered records may lack this key.
        # Preserve the status history while allowing first successful import.
        entry.setdefault("files", [])
        entry["files"].append(record)
        entry["status"] = "downloaded_unreviewed"
        entry["publisher"] = SOURCES[sid]["publisher"]
        entry["vintage_claim"] = SOURCES[sid]["vintage"]
        entry["landing"] = SOURCES[sid]["landing"]
        entry["note"] = SOURCES[sid]["note"]
        atomic_json(self.manifest_path, self.manifest)
        print(f"  saved {record['relative_path']} ({record['bytes']:,} bytes)")
        return record

    def direct(self, sid: str, source: dict):
        for name, url in source["files"]:
            self.store(sid, name, url)

    def census(self, sid: str, source: dict):
        if not os.environ.get("CENSUS_API_KEY", "").strip():
            raise ValueError("CENSUS_API_KEY is required by the Census Data API. Set it in Codespaces before fetching F02/F03.")
        if source["census"] == "acs":
            # Male 65+: 020-025; female 65+: 044-049. Keep estimates and MOEs,
            # not only a precomputed older-adult percentage.
            vars_ = ["NAME", "B01001_001E", "B01001_001M"] + [f"B01001_{n:03d}{s}" for n in list(range(20, 26)) + list(range(44, 50)) for s in ("E", "M")]
            endpoint = "https://api.census.gov/data/2024/acs/acs5"
            counties = [("36", c) for c in ("005", "047", "061", "081", "085")] + [("42", "043"), ("42", "071")]
        else:
            vars_ = ["NAME", "P1_001N"]
            endpoint = "https://api.census.gov/data/2020/dec/pl"
            counties = [("42", "071")]
        for state, county in counties:
            # Census requires repeated `in` parameters for state and county.
            q = [("get", ",".join(vars_)), ("for", "tract:*"),
                 ("in", f"state:{state}"), ("in", f"county:{county}")]
            key = os.environ.get("CENSUS_API_KEY", "").strip()
            if key:
                q.append(("key", key))
            url = endpoint + "?" + urlencode(q)
            data = read_bytes(url)
            table = json.loads(data)
            if not isinstance(table, list) or len(table) < 2 or not all(len(row) == len(table[0]) for row in table):
                raise ValueError("Census API returned no consistent tract records")
            header, rows = table[0], table[1:]
            if "tract" not in header or "state" not in header or "county" not in header:
                raise ValueError("Census geographic identifiers missing")
            f = io.StringIO()
            writer = csv.writer(f)
            writer.writerows(table)
            name = f"{source['census']}_{state}{county}.csv"
            # Avoid recording the caller's private Census API key in provenance.
            safe_url = endpoint + "?" + urlencode([(k,v) for k,v in q if k!="key"])
            self.store(sid, name, safe_url, data=f.getvalue().encode("utf-8"))

    def socrata(self, sid: str, source: dict):
        host, ds, extension = source["host"], source["dataset"], source["extension"]
        for area, clause in source["subsets"]:
            name = f"{ds}_{area}.{extension}"
            folder = self.out / "raw" / sid
            folder.mkdir(parents=True, exist_ok=True)
            if (folder / name).exists():
                old = next((x for x in self.manifest["sources"].get(sid,{}).get("files",[]) if x["name"] == name),None)
                if old and sha256(folder / name) == old["sha256"]:
                    print(f"  reuse {sid}/{name}")
                    continue
                raise ValueError("Existing source file lacks a valid matching checksum")
            url = f"https://{host}/resource/{ds}.{extension}"
            tmp = folder / (".partial_" + name)
            total = 0
            first = True
            try:
                with tmp.open("w", encoding="utf-8", newline="") as f:
                    header = None
                    for index in range(MAX_PAGES):
                        params = {"$where": clause, "$order": ":id", "$limit": PAGE_SIZE, "$offset": index * PAGE_SIZE}
                        page_url = url + "?" + urlencode(params)
                        raw = read_bytes(page_url, limit_mb=min(100, self.max_mb))
                        if extension == "csv":
                            rows = list(csv.reader(io.StringIO(raw.decode("utf-8-sig"))))
                            if not rows:
                                raise ValueError("Empty Socrata CSV page")
                            if header is None:
                                header = rows[0]
                                csv.writer(f).writerow(header)
                            if rows[0] != header:
                                raise ValueError("Socrata changed column layout between pages")
                            batch = rows[1:]
                            csv.writer(f).writerows(batch)
                        else:
                            p = json.loads(raw)
                            if p.get("type") != "FeatureCollection" or not isinstance(p.get("features"), list):
                                raise ValueError("Socrata did not return GeoJSON features")
                            batch = p["features"]
                            if first:
                                f.write('{"type":"FeatureCollection","features":[')
                            for item in batch:
                                if not first:
                                    f.write(",")
                                json.dump(item, f, separators=(",", ":"), ensure_ascii=False)
                                first = False
                        total += len(batch)
                        if f.tell() > self.max_mb * 1024 * 1024:
                            raise ValueError("This subset exceeds --max-mb; choose a smaller geographic subset")
                        if len(batch) < PAGE_SIZE:
                            break
                    else:
                        raise ValueError("Too many pages; no silently truncated output")
                    if extension == "geojson":
                        f.write("]}")
                if total == 0:
                    raise ValueError("No matching records; check source field names and filters")
                # Compare against Socrata count to prevent accidental truncated paging.
                count_base = url if extension == "csv" else f"https://{host}/resource/{ds}.json"
                count_url = count_base + "?" + urlencode({"$where": clause, "$select": "count(*) as total"})
                count_data = read_bytes(count_url)
                if extension == "csv":
                    count_rows = list(csv.DictReader(io.StringIO(count_data.decode("utf-8-sig"))))
                    expected = int(count_rows[0]["total"])
                else:
                    count_obj = json.loads(count_data)
                    if not isinstance(count_obj, list) or not count_obj:
                        raise ValueError("Socrata total count unavailable")
                    expected = int(count_obj[0]["total"])
                if total != expected:
                    raise ValueError(f"Dataset changed during paging or incomplete download: {total} of {expected}")
                self.store(sid, name, url + "?" + urlencode({"$where": clause}), local_file=tmp)
                print(f"  {area}: {total:,} source rows")
            finally:
                tmp.unlink(missing_ok=True)

    def arcgis_item(self, sid: str, source: dict):
        item = read_json(f"https://www.arcgis.com/sharing/rest/content/items/{source['item']}?f=json")
        service = item.get("url")
        if not isinstance(service, str) or not (urlsplit(service).hostname or "").endswith(".arcgis.com") or urlsplit(service).scheme != "https":
            raise ValueError("ArcGIS item did not resolve to a verified ArcGIS feature service")
        service = service.rstrip("/")
        if not service.rsplit("/", 1)[-1].isdigit():
            service += "/0"
        info = read_json(service + "?f=json")
        if info.get("geometryType") != "esriGeometryPoint":
            raise ValueError("School service is not a point layer")
        page_size = min(1000, int(info.get("maxRecordCount", 1000)))
        items = []
        for index in range(MAX_PAGES):
            q = urlencode({"f":"geojson", "where":"1=1", "outFields":"*", "outSR":"4326",
                           "resultRecordCount":page_size, "resultOffset":index * page_size})
            data = json.loads(read_bytes(f"{service}/query?{q}"))
            batch = data.get("features")
            if data.get("type") != "FeatureCollection" or not isinstance(batch, list):
                raise ValueError("ArcGIS export did not return features")
            items.extend(batch)
            if len(batch) < page_size:
                break
        else:
            raise ValueError("ArcGIS pagination did not terminate")
        if not items:
            raise ValueError("School point layer returned no features")
        geo = json.dumps({"type":"FeatureCollection","features":items}, separators=(",", ":")).encode()
        self.store(sid, "nyc_doe_school_points.geojson", service + "/query?f=geojson", data=geo)

    def discover(self, sid: str, source: dict):
        if source["kind"] == "tnm_discovery":
            q = urlencode({"bbox":"-76.53,39.88,-76.08,40.22", "datasets":"National Elevation Dataset (NED) 1/3 arc-second", "max":"30"})
            url = "https://tnmaccess.nationalmap.gov/api/v1/products?" + q
            metadata = read_json(url)
            items = metadata.get("items", [])
            if not isinstance(items, list) or not items:
                raise ValueError("No 1/3 arc-second DEM candidates: review TNM dataset identifier")
            candidates = [{"title":x.get("title"),"url":x.get("downloadURL"),"size_bytes":x.get("sizeInBytes"),"format":x.get("format")} for x in items]
        elif source["kind"] == "stac_discovery":
            # Discover two comparable seasonal acquisitions; do not choose
            # cloud/QA conditions or download scene bands without reviewing them.
            candidates = []
            urls = []
            for year in (2020, 2024):
                # USGS documents collection-specific GET /items searches. Use
                # full UTC timestamps so interval validation is unambiguous.
                url = ("https://landsatlook.usgs.gov/stac-server/collections/"
                       "landsat-c2l2-sr/items?") + urlencode({
                    "bbox": "-76.96,39.75,-76.30,40.55",
                    "datetime": f"{year}-06-01T00:00:00Z/{year}-08-31T23:59:59Z",
                    "limit": 15})
                try:
                    metadata = read_json(url)
                except HTTPError as exc:
                    # Report the actual STAC diagnostic instead of only '400'.
                    body = exc.read(1000).decode("utf-8", "replace").strip()
                    raise ValueError(
                        f"Landsat STAC HTTP {exc.code}: {body[:400] or exc.reason}"
                    ) from exc
                features = metadata.get("features")
                if metadata.get("type") != "FeatureCollection" or not isinstance(features, list):
                    raise ValueError("Landsat STAC returned no valid FeatureCollection")
                urls.append(url)
                candidates.extend({"year":year,"id":x.get("id"),
                                   "datetime":(x.get("properties") or {}).get("datetime"),
                                   "cloud_cover":(x.get("properties") or {}).get("eo:cloud_cover"),
                                   "assets":list((x.get("assets") or {}).keys())}
                                  for x in features if isinstance(x, dict) and x.get("type") == "Feature")
            if not {x["year"] for x in candidates} == {2020, 2024}:
                raise ValueError("Insufficient Landsat candidates in both years; refine scene search")
            url = urls[0]
        else:
            url = f"https://www.sciencebase.gov/catalog/item/{source['item']}?format=json"
            metadata = read_json(url)
            candidates = [{"name":x.get("name"),"url":x.get("downloadUri"),"size":x.get("size")} for x in metadata.get("files", [])]
            if not candidates:
                raise ValueError("ScienceBase has no exposed attachment URLs; use DOI landing page")
        output = {"discovery_only":True,"source_id":sid,"fetched_utc":now(),"api_url":url,"candidates":candidates,
                  "action":"Human selection and download required; no benchmark input downloaded."}
        dest = self.out / "discovery" / f"{sid}.json"
        atomic_json(dest, output)
        self.manifest["sources"][sid] = {"status":"discovered_not_downloaded", "discovery_path":str(dest.relative_to(self.out)),"publisher":source["publisher"],"landing":source["landing"]}
        atomic_json(self.manifest_path,self.manifest)
        print(f"  candidate index: {dest.relative_to(self.out)} ({len(candidates)} records). No raster or flood data downloaded.")

    def fetch(self, sid: str):
        source = SOURCES[sid]
        print(f"[{sid}] {source['title']}")
        if source["kind"] == "manual":
            if not self.manifest["sources"].get(sid, {}).get("files"):
                self.manifest["sources"][sid] = {"status": "manual_required", "landing": source["landing"]}
                atomic_json(self.manifest_path, self.manifest)
            print(f"  MANUAL: {source['landing']}\n  {source['note']}")
            return "manual_required"
        if source.get("large") and source["kind"] not in {"tnm_discovery", "stac_discovery", "sciencebase_discovery"} and not self.allow_large:
            if not self.manifest["sources"].get(sid, {}).get("files"):
                self.manifest["sources"][sid] = {"status": "skipped_large", "landing": source["landing"]}
                atomic_json(self.manifest_path, self.manifest)
            print("  SKIP: large dataset. Rerun with --allow-large after checking space/limits")
            return "skipped_large"
        try:
            getattr(self, {"tnm_discovery":"discover", "stac_discovery":"discover", "sciencebase_discovery":"discover"}.get(source["kind"], source["kind"]))(sid,source)
        except Exception as e:
            message = str(e)
            key = os.environ.get("CENSUS_API_KEY", "").strip()
            if key:
                message = message.replace(key, "[REDACTED]")
            print(f"  FAILED: {type(e).__name__}: {message}",file=sys.stderr)
            entry = self.manifest["sources"].setdefault(sid, {})
            entry["last_error"] = f"{type(e).__name__}: {message[:500]}"
            if not entry.get("files"):
                entry.update(status="failed", publisher=source["publisher"], landing=source["landing"])
            atomic_json(self.manifest_path, self.manifest)
            return "failed"
        return "discovered_not_downloaded" if source["kind"].endswith("_discovery") else "downloaded_unreviewed"

    def verify(self) -> bool:
        good = True
        count = 0
        for sid, entry in sorted(self.manifest["sources"].items()):
            for file in entry.get("files", []):
                count += 1
                path = (self.out / file["relative_path"]).resolve()
                if not path.is_relative_to(self.out) or not path.is_file():
                    print(f"FAIL {sid} {file['name']}: missing or out-of-bounds")
                    good = False
                    continue
                try:
                    if sha256(path) != file["sha256"]:
                        raise ValueError("SHA256 changed")
                    verify_file(path)
                except Exception as exc:
                    print(f"FAIL {sid} {file['name']}: {exc}")
                    good = False
                else:
                    print(f"OK   {sid} {file['name']}")
        print(f"Checked {count} files. Structural checks and checksums do NOT establish benchmark readiness.")
        return good and count > 0

    def import_file(self, sid: str, src: Path, version: str):
        if sid not in SOURCES:
            raise ValueError(f"Unknown source {sid}")
        src = src.resolve()
        if not src.is_file() or not version.strip():
            raise ValueError("Existing input file and explicit version note are required")
        if src.stat().st_size > self.max_mb * 1024 * 1024:
            raise ValueError("Imported file exceeds --max-mb")
        target = self.out / "raw" / sid / src.name
        if src == target.resolve():
            raise ValueError("Already in destination; use verify instead")
        data = src.read_bytes()
        r = self.store(sid, src.name, SOURCES[sid]["landing"], data=data)
        r["manual_acquisition"] = True
        r["version_note"] = version.strip()
        self.manifest["sources"][sid]["status"] = "imported_unreviewed"
        atomic_json(self.manifest_path, self.manifest)
        print("  Imported with checksum. Scientific/geographic fitness still requires review.")


def selected_ids(packs: list[str], ids: list[str], all_sources: bool) -> list[str]:
    selected = set(SOURCES) if all_sources else set(ids)
    for p in packs:
        if p not in PACKS:
            raise ValueError(f"Unknown pack: {p}")
        selected.update(PACKS[p])
    bad = selected - SOURCES.keys()
    if bad:
        raise ValueError("Unknown source ID(s): " + ",".join(sorted(bad)))
    if not selected:
        raise ValueError("Choose --all, --pack, or --source")
    return sorted(selected)


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("command",choices=["list","fetch","status","verify","import","self-test"])
    p.add_argument("--pack",action="append",default=[],help="CART, DPM, SPA, MOD, WEB, URB, HYD, ENV, PHL, DIS (repeatable)")
    p.add_argument("--source",action="append",default=[],help="Source ID N01…D02 (repeatable)")
    p.add_argument("--all",action="store_true",help="Attempt all sources; manual sources remain pending")
    p.add_argument("--allow-large",action="store_true",help="Allow large downloads (catalog discovery always runs)")
    p.add_argument("--max-mb",type=int,default=200,help="Maximum single file size in MB (default: 200)")
    p.add_argument("--output",type=Path,default=DEFAULT_OUTPUT,help="Output data directory, gitignored by default")
    p.add_argument("--file",type=Path,help="Existing local file to import for a manually acquired source")
    p.add_argument("--version",default="",help="Version and URL/provenance note for manually acquired file")
    a = p.parse_args(argv)
    if a.max_mb < 1 or a.max_mb > 5000:
        p.error("--max-mb must be between 1 and 5000")
    if a.command == "list":
        for sid, s in SOURCES.items():
            packs = ",".join(k for k,v in PACKS.items() if sid in v)
            print(f"{sid:<3} {s['kind']:<20} {s['title']:<52} {packs}")
        return 0
    if a.command == "self-test":
        import unittest
        class Checks(unittest.TestCase):
            def test_catalog(self):
                self.assertEqual(len(SOURCES),22)
                self.assertEqual(len(PACKS),10)
                for members in PACKS.values():
                    self.assertTrue(set(members)<=set(SOURCES))
            def test_selection(self):
                self.assertEqual(selected_ids(["PHL"],[],False),["F01","F02","P01","P02"])
            def test_reject_http(self):
                with self.assertRaises(ValueError):
                    valid_https("http://example.com/test")
            def test_structural_checks(self):
                with tempfile.TemporaryDirectory() as d:
                    f=Path(d)/"x.csv";f.write_text("a,b\n1,2\n",encoding="utf-8")
                    self.assertEqual(verify_file(f)["columns"],2)
                    f.write_text("<html>error</html>")
                    with self.assertRaises(ValueError):verify_file(f)
            def test_import_and_tamper(self):
                with tempfile.TemporaryDirectory() as d:
                    root=Path(d);source=root/"source.csv";source.write_text("id,value\n1,ok\n")
                    f=Fetcher(root/"data",max_mb=5,allow_large=False)
                    f.import_file("P02",source,"CDC 2022 manual example")
                    self.assertTrue(f.verify())
                    path=f.out/"raw/P02/source.csv";path.write_text("id,value\n1,no\n")
                    self.assertFalse(f.verify())
            def test_no_false_ready(self):
                with tempfile.TemporaryDirectory() as d:
                    f=Fetcher(Path(d)/"data",max_mb=1,allow_large=False)
                    self.assertFalse(f.verify())
                    self.assertEqual(f.fetch("P02"),"manual_required")
                    self.assertEqual(f.fetch("N05"),"skipped_large")
            def test_socrata_paged_and_counted(self):
                from unittest.mock import patch
                from urllib.parse import parse_qs
                def fake_bytes(url, **kwargs):
                    q=parse_qs(urlsplit(url).query)
                    if "$select" in q:
                        return b"total\n2\n"
                    return b"id,value\n1,alpha\n2,beta\n"
                with tempfile.TemporaryDirectory() as d, patch.object(sys.modules[__name__],"read_bytes",fake_bytes):
                    f=Fetcher(Path(d)/"data",max_mb=1,allow_large=False)
                    source=dict(SOURCES["P01"],subsets=[("fixture","stateabbr='NY'")])
                    f.socrata("P01",source)
                    self.assertTrue(f.verify())
                    self.assertIn("downloaded_unreviewed",f.manifest["sources"]["P01"]["status"])
                    self.assertEqual(len(list(csv.DictReader((f.out/"raw/P01/k9zj-b28y_fixture.csv").open()))),2)
            def test_socrata_rejects_mismatched_count(self):
                from unittest.mock import patch
                from urllib.parse import parse_qs
                def fake_bytes(url, **kwargs):
                    return b"total\n3\n" if "$select" in parse_qs(urlsplit(url).query) else b"id,value\n1,a\n2,b\n"
                with tempfile.TemporaryDirectory() as d, patch.object(sys.modules[__name__],"read_bytes",fake_bytes):
                    f=Fetcher(Path(d)/"data",max_mb=1,allow_large=False)
                    with self.assertRaisesRegex(ValueError,"incomplete"):
                        f.socrata("P01",dict(SOURCES["P01"],subsets=[("test","stateabbr='NY'")]))
                    self.assertFalse((f.out/"raw/P01/k9zj-b28y_test.csv").exists())
            def test_discovery_not_falsely_downloaded(self):
                from unittest.mock import patch
                with tempfile.TemporaryDirectory() as d, patch.object(sys.modules[__name__],"read_json",return_value={"items":[{"title":"USGS 1/3 arc-second tile","downloadURL":"https://example.gov/a.tif","sizeInBytes":10000,"format":"GeoTIFF"}]}):
                    f=Fetcher(Path(d)/"data",max_mb=1,allow_large=False)
                    self.assertEqual(f.fetch("H01"),"discovered_not_downloaded")
                    self.assertFalse((f.out/"raw/H01").exists())
                    self.assertEqual(f.manifest["sources"]["H01"]["status"],"discovered_not_downloaded")
            def test_landsat_collection_query_and_discovery(self):
                from unittest.mock import patch
                from urllib.parse import parse_qs
                observed = []
                def fake_json(url):
                    observed.append(url)
                    query = parse_qs(urlsplit(url).query)
                    self.assertEqual(urlsplit(url).path,
                        "/stac-server/collections/landsat-c2l2-sr/items")
                    self.assertEqual(query["bbox"], ["-76.96,39.75,-76.30,40.55"])
                    self.assertRegex(query["datetime"][0],
                        r"^20(20|24)-06-01T00:00:00Z/20(20|24)-08-31T23:59:59Z$")
                    return {"type":"FeatureCollection", "features":[{
                        "type":"Feature", "id":"scene-"+query["datetime"][0][:4],
                        "properties":{"datetime":query["datetime"][0][:4]+"-07-01T00:00:00Z"},
                        "assets":{"SR_B4":{}, "QA_PIXEL":{}}}]}
                with tempfile.TemporaryDirectory() as d, patch.object(sys.modules[__name__],
                        "read_json", fake_json):
                    f = Fetcher(Path(d)/"data", max_mb=1, allow_large=False)
                    self.assertEqual(f.fetch("E01"), "discovered_not_downloaded")
                    self.assertEqual(len(observed), 2)
                    self.assertEqual(f.manifest["sources"]["E01"]["status"],
                        "discovered_not_downloaded")
                    record = json.loads((f.out/"discovery/E01.json").read_text())
                    self.assertEqual({x["year"] for x in record["candidates"]},
                        {2020, 2024})
                    self.assertFalse((f.out/"raw/E01").exists())

            def test_landsat_error_is_recorded(self):
                from unittest.mock import patch
                from contextlib import redirect_stderr
                def fake_json(url):
                    raise HTTPError(url, 400, "Bad Request", {},
                                    io.BytesIO(b'{"message":"Invalid datetime interval"}'))
                with tempfile.TemporaryDirectory() as d, patch.object(sys.modules[__name__],
                        "read_json", fake_json):
                    f = Fetcher(Path(d)/"data", max_mb=1, allow_large=False)
                    with redirect_stderr(io.StringIO()):
                        self.assertEqual(f.fetch("E01"), "failed")
                    self.assertEqual(f.manifest["sources"]["E01"]["status"], "failed")
                    self.assertIn("Invalid datetime interval",
                        f.manifest["sources"]["E01"]["last_error"])
                    self.assertFalse((f.out/"raw/E01").exists())

            def test_bad_geojson_and_zip_blocked(self):
                with tempfile.TemporaryDirectory() as d:
                    f=Fetcher(Path(d)/"data",max_mb=1,allow_large=False)
                    with self.assertRaises(ValueError):
                        f.store("N01","bad.geojson","https://data.cityofnewyork.us",data=b'{"type":"FeatureCollection","features":[]}')
                    self.assertFalse((f.out/"raw/N01/bad.geojson").exists())
                    with self.assertRaises(zipfile.BadZipFile):
                        f.store("M01","bad.zip","https://aqs.epa.gov",data=b"this is not a valid zip archive")
            def test_census_geo_query_and_key_not_logged(self):
                from unittest.mock import patch
                observations=[]
                def fake_bytes(url, **kwargs):
                    observations.append(url)
                    from urllib.parse import parse_qs
                    q=parse_qs(urlsplit(url).query)
                    self.assertEqual(len(q["in"]),2)
                    fields=q["get"][0].split(",")+["state","county","tract"]
                    return json.dumps([fields,["A"]+["1"]*(len(fields)-4)+["42","071","010100"]]).encode()
                with tempfile.TemporaryDirectory() as d, patch.object(sys.modules[__name__],"read_bytes",fake_bytes), patch.dict(os.environ,{"CENSUS_API_KEY":"secret-API-key"}):
                    f=Fetcher(Path(d)/"data",max_mb=1,allow_large=False)
                    f.census("F03",SOURCES["F03"])
                    self.assertTrue(f.verify())
                    self.assertTrue(all("key=secret-API-key" in url for url in observations))
                    self.assertNotIn("secret-API-key",f.manifest_path.read_text())
        suite=unittest.defaultTestLoader.loadTestsFromTestCase(Checks)
        return 0 if unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful() else 1
    f=Fetcher(a.output,max_mb=a.max_mb,allow_large=a.allow_large)
    if a.command=="status":
        print("Source status: downloaded != benchmark-ready")
        for sid, source in SOURCES.items():
            e=f.manifest["sources"].get(sid,{})
            print(f"{sid}: {e.get('status','not_started'):<26} {len(e.get('files',[]))} files  {source['title']}")
        return 0
    if a.command=="verify":
        return 0 if f.verify() else 1
    if a.command=="import":
        if len(a.source)!=1 or not a.file or not a.version:
            p.error("import requires exactly one --source ID, --file PATH, and --version NOTE")
        try:f.import_file(a.source[0],a.file,a.version)
        except Exception as exc:
            print(f"Import failed: {exc}",file=sys.stderr);return 1
        return 0
    try:ids=selected_ids(a.pack,a.source,a.all)
    except ValueError as e:p.error(str(e))
    tally={}
    for sid in ids:
        state=f.fetch(sid);tally[state]=tally.get(state,0)+1
    print("\nRESULT:", ", ".join(f"{k}: {v}" for k,v in tally.items()))
    print(f"Manifest: {f.manifest_path}\nRun 'verify' for byte/format checks; GIS acceptance is a separate step.")
    return 1 if tally.get("failed") else 0


if __name__ == "__main__":
    raise SystemExit(main())
