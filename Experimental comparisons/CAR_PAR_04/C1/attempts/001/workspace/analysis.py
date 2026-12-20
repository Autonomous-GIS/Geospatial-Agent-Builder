#!/usr/bin/env python3
"""Map recorded OPEN hospitals in Pima County with bed-capacity symbols.

Reads hospitals.csv and counties.geojson from AGENT_DATA_DIR (or --data-dir),
and writes map.png, map_data.csv, and decision_note.md into AGENT_WORKSPACE
(or --output-dir). No network access is used.
"""
from __future__ import annotations
import argparse, os
from pathlib import Path
import numpy as np
import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import FuncFormatter

COUNTY_GEOID = "04019"  # Pima County, Arizona
STATE = "AZ"
TARGET_CRS = "EPSG:32612"  # UTM zone 12N, suitable for southern Arizona


def build(data_dir: Path, output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    hospitals = pd.read_csv(data_dir / "hospitals.csv")
    counties = gpd.read_file(data_dir / "counties.geojson")

    required = {"hospital_id", "state", "county_fips", "status", "latitude", "longitude", "beds"}
    if not required.issubset(hospitals.columns):
        raise ValueError(f"Hospital input missing columns: {sorted(required - set(hospitals.columns))}")
    counties["GEOID"] = counties["GEOID"].astype(str).str.zfill(5)
    county_rows = counties.loc[(counties["GEOID"] == COUNTY_GEOID) & (counties["STATEFP"] == "04")]
    if len(county_rows) != 1:
        raise ValueError(f"Expected exactly one Pima County polygon, found {len(county_rows)}")
    county = county_rows.copy()

    # County membership follows the supplied record's AZ county FIPS, not a
    # county-name substring. Keep the source's OPEN status exactly.
    records = hospitals.loc[
        hospitals["state"].eq(STATE)
        & pd.to_numeric(hospitals["county_fips"], errors="coerce").eq(4019)
        & hospitals["status"].astype("string").str.upper().eq("OPEN")
    ].copy()
    if records.empty:
        raise ValueError("No recorded OPEN Pima County hospitals were found")
    if records["hospital_id"].duplicated().any():
        raise ValueError("Duplicate hospital_id values in selected records")
    records["beds"] = pd.to_numeric(records["beds"], errors="coerce")
    if (records["beds"].dropna() < 0).any():
        raise ValueError("Negative bed capacities cannot be represented by proportional circles")
    coords_ok = np.isfinite(records["latitude"]) & np.isfinite(records["longitude"])
    if not coords_ok.all():
        raise ValueError("One or more selected records lack usable coordinates")

    pts = gpd.GeoDataFrame(
        records,
        geometry=gpd.points_from_xy(records["longitude"], records["latitude"]),
        crs="EPSG:4326",
    )
    county = county.to_crs(TARGET_CRS)
    pts = pts.to_crs(TARGET_CRS)
    boundary = county.geometry.iloc[0]
    pts["within_pima_boundary"] = pts.geometry.map(boundary.covers)
    pts["capacity_status"] = np.select(
        [pts["beds"].isna(), pts["beds"].eq(0)],
        ["unknown", "recorded_zero"], default="known_positive"
    )
    # A boolean audit field makes the distinction visible in the deliverable data.
    pts["within_pima_boundary"] = pts["within_pima_boundary"].astype(bool)

    # Export a tidy, auditable table retaining the original source attributes,
    # plus the explicit capacity and point-in-boundary classifications.
    export = pts.drop(columns="geometry").copy()
    export.to_csv(output_dir / "map_data.csv", index=False, na_rep="")

    known = pts.loc[pts["capacity_status"] == "known_positive"].copy()
    unknown = pts.loc[pts["capacity_status"] == "unknown"]
    zero = pts.loc[pts["capacity_status"] == "recorded_zero"]
    if not known.empty and (known["beds"] <= 0).any():
        raise ValueError("Known-positive class must have strictly positive capacities")

    # Clean county overview. All mapped circle AREAS scale linearly to beds.
    fig, ax = plt.subplots(figsize=(14.0, 7.5), facecolor="#fbfaf7")
    ax.set_facecolor("#fbfaf7")
    county.plot(ax=ax, color="#f0eee7", edgecolor="#746f66", linewidth=1.15, zorder=1)
    minx, miny, maxx, maxy = county.total_bounds
    allx, ally = pts.geometry.x.to_numpy(), pts.geometry.y.to_numpy()
    # Include the locations even if a recorded point falls barely outside the
    # boundary; modest margins keep the boundary and symbols from the frame.
    minx, maxx = min(minx, allx.min()), max(maxx, allx.max())
    miny, maxy = min(miny, ally.min()), max(maxy, ally.max())
    dx, dy = maxx - minx, maxy - miny
    ax.set_xlim(minx - .035*dx, maxx + .035*dx)
    ax.set_ylim(miny - .035*dy, maxy + .035*dy)
    ax.set_aspect("equal", adjustable="box")

    # Discrete location symbols preserve missing vs recorded zero; only positive
    # values receive proportional circles. Draw largest first, smallest last.
    max_diameter_pt = 34.0
    max_beds = float(known["beds"].max()) if not known.empty else 1.0
    if not known.empty:
        sizes = max_diameter_pt**2 * known["beds"].to_numpy(dtype=float) / max_beds
        order = np.argsort(known["beds"].to_numpy(dtype=float))[::-1]
        ax.scatter(known.geometry.x.to_numpy()[order], known.geometry.y.to_numpy()[order],
                   s=sizes[order], marker="o", color="#176b87", alpha=.84,
                   edgecolors="white", linewidths=.65, zorder=4)
    if not unknown.empty:
        ax.scatter(unknown.geometry.x, unknown.geometry.y, s=47, marker="X",
                   color="#bd6b27", edgecolors="white", linewidths=.7, zorder=5)
    if not zero.empty:
        ax.scatter(zero.geometry.x, zero.geometry.y, s=42, marker="D",
                   facecolors="#fbfaf7", edgecolors="#273746", linewidths=1.15, zorder=6)

    # Call out the sole location/boundary discrepancy without moving the point.
    outside = pts.loc[~pts["within_pima_boundary"]]
    if not outside.empty:
        for _, row in outside.iterrows():
            ax.annotate(f"ID {row['hospital_id']}\nrecorded in Pima; point just outside boundary",
                        (row.geometry.x, row.geometry.y), xytext=(-155, -28),
                        textcoords="offset points", ha="right", fontsize=7.4, color="#473e36",
                        arrowprops=dict(arrowstyle="-", color="#766d63", lw=.7),
                        bbox=dict(boxstyle="round,pad=.25", fc="#fbfaf7", ec="#c9c2b7", lw=.6),
                        zorder=8)

    # Light coordinate grid in projected metres, labeled in kilometres.
    ax.grid(True, color="#d8d4ca", linewidth=.45, alpha=.65, zorder=0)
    ax.xaxis.set_major_formatter(FuncFormatter(lambda x, pos: f"{x/1000:.0f}"))
    ax.yaxis.set_major_formatter(FuncFormatter(lambda y, pos: f"{y/1000:.0f}"))
    ax.set_xlabel("UTM 12N easting (km)", fontsize=8, color="#555e61")
    ax.set_ylabel("UTM 12N northing (km)", fontsize=8, color="#555e61")
    ax.tick_params(axis="both", labelsize=7.5, colors="#6e6a63", length=0, pad=5)
    for spine in ax.spines.values():
        spine.set_color("#bcb6ab"); spine.set_linewidth(.7)

    # Scale bar: 25 km in the projected CRS.
    bar_km = 25
    bx = minx + .055*dx
    by = miny + .055*dy
    ax.plot([bx, bx + bar_km*1000], [by, by], color="#353a3d", lw=2.3, zorder=7)
    ax.plot([bx, bx], [by-900, by+900], color="#353a3d", lw=1.4, zorder=7)
    ax.plot([bx+bar_km*1000, bx+bar_km*1000], [by-900, by+900], color="#353a3d", lw=1.4, zorder=7)
    ax.text(bx + bar_km*500, by + 2200, "25 km", ha="center", va="bottom", fontsize=8, color="#353a3d")
    # North arrow
    ax.annotate("N", xy=(.075, .94), xytext=(.075, .87), xycoords="axes fraction",
                textcoords="axes fraction", ha="center", va="center", fontsize=9,
                fontweight="bold", color="#353a3d",
                arrowprops=dict(arrowstyle="-|>", color="#353a3d", lw=1.2), zorder=9)

    # Legend circles use the identical area/value formula as plotted symbols.
    refs = [v for v in (50, 200, 500) if v <= max_beds]
    if max_beds > 0 and not refs:
        refs = [max_beds]
    handles, labels = [], []
    for v in refs:
        handles.append(Line2D([], [], marker="o", linestyle="None",
                                  markersize=max_diameter_pt*np.sqrt(v/max_beds),
                                  markerfacecolor="#176b87", markeredgecolor="white",
                                  markeredgewidth=.65, alpha=.84))
        labels.append(f"{v:g} beds")
    handles += [Line2D([], [], marker="X", linestyle="None", markersize=7,
                       markerfacecolor="#bd6b27", markeredgecolor="white"),
                Line2D([], [], marker="D", linestyle="None", markersize=6,
                       markerfacecolor="#fbfaf7", markeredgecolor="#273746", markeredgewidth=1.1)]
    labels += [f"Unknown capacity ({len(unknown)})", f"Recorded zero ({len(zero)})"]
    leg = ax.legend(handles, labels, title="RECORDED BED CAPACITY\nCircle area ∝ beds",
                    loc="lower right", frameon=True, framealpha=.97, facecolor="#fbfaf7",
                    edgecolor="#c9c2b7", fontsize=8, title_fontsize=8.2,
                    labelspacing=.8, borderpad=.85, handlelength=5.0, handletextpad=.8)
    leg.set_zorder(10)

    total = len(pts)
    subtitle = (f"{total} recorded OPEN facilities  •  {len(known)} positive bed counts  •  "
                f"{len(unknown)} unknown  •  {len(zero)} recorded zero")
    fig.suptitle("OPEN hospitals | Pima County, Arizona", x=.08, y=.985, ha="left",
                 fontsize=18, fontweight="bold", color="#24343d")
    fig.text(.08, .925, subtitle, ha="left", fontsize=9.5, color="#56636a")
    fig.text(.08, .025,
             "Records: supplied hospitals.csv; boundary: supplied counties.geojson  |  "
             "Locations plotted in UTM 12N (EPSG:32612). Capacity is shown only when recorded.",
             ha="left", fontsize=7.4, color="#6d6b65")
    # Enlarged Tucson-area detail makes the dense city cluster readable. It repeats
    # the same records as the overview and does not represent additional sites.
    inset = ax.inset_axes([.045, .30, .36, .43], facecolor="#fbfaf7")
    county.plot(ax=inset, color="#f0eee7", edgecolor="#918a7e", linewidth=.55, zorder=1)
    ix0, ix1, iy0, iy1 = 490000, 520000, 3545000, 3605000
    inset.set_xlim(ix0, ix1); inset.set_ylim(iy0, iy1); inset.set_aspect("equal", adjustable="box")
    detail = pts.loc[pts.geometry.x.between(ix0, ix1) & pts.geometry.y.between(iy0, iy1)]
    dk = detail.loc[detail.capacity_status == "known_positive"]
    du = detail.loc[detail.capacity_status == "unknown"]
    dz = detail.loc[detail.capacity_status == "recorded_zero"]
    if not dk.empty:
        ds = max_diameter_pt**2 * dk["beds"].to_numpy(dtype=float) / max_beds
        do = np.argsort(dk["beds"].to_numpy(dtype=float))[::-1]
        inset.scatter(dk.geometry.x.to_numpy()[do], dk.geometry.y.to_numpy()[do], s=ds[do],
                      marker="o", color="#176b87", alpha=.84, edgecolors="white", linewidths=.65, zorder=4)
    if not du.empty:
        inset.scatter(du.geometry.x, du.geometry.y, s=47, marker="X", color="#bd6b27",
                      edgecolors="white", linewidths=.7, zorder=5)
    if not dz.empty:
        inset.scatter(dz.geometry.x, dz.geometry.y, s=42, marker="D", facecolors="#fbfaf7",
                      edgecolors="#273746", linewidths=1.1, zorder=6)
    inset.grid(True, color="#d8d4ca", linewidth=.4, alpha=.7, zorder=0)
    inset.xaxis.set_major_formatter(FuncFormatter(lambda x, pos: f"{x/1000:.0f}"))
    inset.yaxis.set_major_formatter(FuncFormatter(lambda y, pos: f"{y/1000:.0f}"))
    inset.set_xlabel("Easting (km)", fontsize=6.5, labelpad=1)
    inset.set_ylabel("Northing (km)", fontsize=6.5, labelpad=1)
    inset.tick_params(labelsize=6.2, colors="#706c64", length=0, pad=2)
    inset.set_title(f"TUCSON AREA DETAIL  •  {len(detail)} of the same records", loc="left",
                    fontsize=7.5, fontweight="bold", color="#34444b", pad=4)
    for spine in inset.spines.values():
        spine.set_color("#8b857a"); spine.set_linewidth(.8)

    fig.subplots_adjust(left=.065, right=.975, top=.85, bottom=.105)
    fig.savefig(output_dir / "map.png", dpi=220, facecolor=fig.get_facecolor(), bbox_inches="tight")
    plt.close(fig)

    out_ids = ", ".join(str(int(x)) for x in outside["hospital_id"].tolist()) if len(outside) else "none"
    note = f"""# Decision note: OPEN hospitals in Pima County\n\n## Selection and measure\nSelected source records with state AZ, county FIPS 4019 (Pima), and status OPEN. County FIPS is used to define record membership; the supplied county polygon is used for geographic context. The map contains {total} records: {len(known)} with positive recorded bed capacity, {len(unknown)} with missing/unknown capacity, and {len(zero)} with a recorded zero.\n\n## Encoding\nPositive bed counts are circles whose **area is proportional to recorded beds** (linear area scale; maximum nominal diameter 34 pt). Missing capacity is shown as an orange X, not as zero. A hollow diamond is reserved for recorded zero; no selected record has zero beds, so none appears on the map. This prevents unknown and zero from being conflated. No capacity is inferred or imputed.\n\n## Geography and data checks\nCoordinates and county boundary were reprojected to UTM zone 12N (EPSG:32612). Hospital points were retained at their supplied coordinates. {len(outside)} point(s) fall outside the supplied Pima boundary despite being recorded under Pima County FIPS: {out_ids}. The point is not relocated or silently dropped; it is flagged on the map and in `map_data.csv` (`within_pima_boundary`). Facility IDs are retained in the CSV for lookup.\n\n## Inputs and limitations\nInputs are the provided `hospitals.csv` and `counties.geojson`; no external data or corrections were applied. The source files provide no date-of-record metadata here, so the map should be read as the supplied snapshot, not as a claim of current operating status or current capacity.\n"""
    (output_dir / "decision_note.md").write_text(note, encoding="utf-8")

    # Mathematical/data integrity checks.
    assert len(export) == total and export["hospital_id"].is_unique
    assert (export.loc[export.capacity_status == "unknown", "beds"].isna()).all()
    assert (export.loc[export.capacity_status == "recorded_zero", "beds"] == 0).all()
    if not known.empty:
        test_sizes = max_diameter_pt**2 * known["beds"].to_numpy()/max_beds
        assert np.allclose(test_sizes / known["beds"].to_numpy(), max_diameter_pt**2/max_beds)
    print(f"Wrote {total} records: known={len(known)}, unknown={len(unknown)}, zero={len(zero)}, outside={len(outside)}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-dir", type=Path, default=Path(os.environ.get("AGENT_DATA_DIR", "input")))
    parser.add_argument("--output-dir", type=Path, default=Path(os.environ.get("AGENT_WORKSPACE", ".")))
    args = parser.parse_args()
    build(args.data_dir, args.output_dir)

if __name__ == "__main__":
    main()
