Created the three requested files in `AGENT_WORKSPACE`:

- [king_elevation.py](king_elevation.py) — reproducible elevation summary and geographic checks.
- [king_elevation_summary.json](king_elevation_summary.json) — machine-readable results.
- [elevation_audit.md](elevation_audit.md) — method, results, and validity assessment.

The raster-derived, cosine-latitude-weighted mean is **553.4 raster units**—about **1,816 ft if the values are metres**. All seven geographic sanity checks passed, including county identity, location, polygon validity, and raster coverage.

**Important limitation:** the raster does not declare vertical units or datum, so the metre interpretation is unverified. The supplied inputs also contain no second boundary source; the audit assesses geographic plausibility and coverage, but does not certify the legal county boundary.