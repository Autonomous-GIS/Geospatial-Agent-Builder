# Python GIS Skill: Proportional-Symbol Mapping

## Purpose

Create, review, and verify maps in which symbols represent the magnitude of a numeric attribute. Use this skill when a map should communicate **how much** exists at locations or within areas—for example, population totals, facility counts, sales, or event totals.

A proportional-symbol map is not the same as a choropleth:

- **Proportional symbols** encode magnitude with symbol size, usually circle area.
- **Choropleths** encode normalized values such as rates or percentages with color by area.
- A map may combine both, but each visual channel should have a clear, non-conflicting meaning.

## Core cartographic concepts

### Make area proportional to value

For circle symbols, the circle’s **area**, not its radius or diameter, should be proportional to the mapped value:

\[
A_i = k v_i
\]

For circles, \(A_i = \pi r_i^2\), so:

\[
r_i \propto \sqrt{v_i}
\]

A common error is to make radius or diameter proportional to the value. That makes area grow quadratically and exaggerates differences.

In Matplotlib, `scatter(..., s=...)` uses marker area in points squared. Therefore, set `s` proportional to the value:

```python
sizes = max_diameter_pt**2 * values / values.max()
```

This gives a maximum nominal diameter of `max_diameter_pt`; it preserves area proportionality for every positive value.

### Choose appropriate data

Use proportional symbols for nonnegative magnitudes, especially totals and counts. Consider a choropleth instead when the intended comparison is a rate, density, or percentage. Mapping raw totals over differently sized populations or areas can be misleading; choose the variable that answers the map’s question.

- **Zero:** draw no circle, or use an explicitly explained zero symbol if distinguishing zero from missing is important.
- **Missing or invalid:** omit the symbol and, if relevant, show missingness separately.
- **Negative values:** conventional proportional circles cannot represent them. Use a different design, such as separate positive and negative symbols or a diverging map, and explain the encoding.
- **Wide value ranges:** retain linear area scaling when accurate magnitude comparison matters. If using a nonlinear transform to improve visibility, disclose it because the result is no longer strictly proportional.

### Choose symbol locations and projection

- For point data, use the supplied point locations.
- For polygon data, choose a meaningful point location. A polygon’s centroid can fall outside a concave polygon; a representative point is guaranteed to lie inside the geometry.
- For lines, do not use an arbitrary representative point without justification. Use a meaningful point location or a different mapping method.
- Use a suitable projected CRS for regional or local maps. Geographic longitude/latitude coordinates can distort shapes, distances, and visual context. Select a projection appropriate to the study area; do not assume one automatic projection is appropriate everywhere.
- Reproject all spatial layers to a common CRS before overlaying them.

### Manage overlap and visual hierarchy

Large circles can obscure small ones. Draw larger symbols first and smaller symbols afterward so smaller features remain visible. Use transparency and restrained outlines as needed, but do not rely on transparency to fix severe overlap. For dense data, consider aggregation, clustering, small multiples, or an interactive map.

Keep the basemap subdued. Do not let boundaries, labels, or background colors compete with the symbols.

## Recommended workflow

1. **Clarify the measure.** Confirm that the attribute is the intended magnitude, not a rate that should be mapped differently.
2. **Inspect the data.** Check the field type, units, nulls, zeros, negative values, duplicates, and outliers.
3. **Prepare geometry.** Confirm geometry validity and decide where each symbol belongs.
4. **Check joins.** Match keys and CRS; validate join cardinality so records are not duplicated or dropped unexpectedly.
5. **Choose a projection.** Reproject to a suitable CRS for the map’s area and purpose.
6. **Scale symbols.** Make circle area linear in the value. Set a maximum diameter that fits the map.
7. **Compose the map.** Add a readable legend, a title, units, and any necessary source or missing-data note.
8. **Verify the result.** Test the scaling mathematically and inspect the rendered map for placement, overlap, and misleading visual emphasis.

## Reusable GeoPandas and Matplotlib implementation

This function draws a simple static map with proportional circles. It supports point and polygon geometries; it uses representative points for symbol placement. It plots valid geometries as a neutral base and omits zero, missing, and non-finite values. It rejects negative values rather than silently assigning them an unsuitable symbol size.

```python
import warnings

import geopandas as gpd
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


def proportional_symbol_map(
    gdf,
    value_col,
    *,
    max_diameter_pt=36,
    symbol_color="#d73027",
    symbol_alpha=0.75,
    base_color="#eeeeee",
    edge_color="#777777",
    figsize=(10, 8),
    title=None,
    ax=None,
):
    """
    Draw a circle proportional-symbol map.

    Circle area is linear in the mapped value. Point geometries retain their
    locations; other geometries use representative points.

    Returns
    -------
    fig, ax
        Matplotlib figure and axes.
    """
    if value_col not in gdf.columns:
        raise KeyError(f"Column {value_col!r} is not in the GeoDataFrame.")
    if gdf.geometry.name not in gdf.columns:
        raise ValueError("The GeoDataFrame has no active geometry column.")
    if max_diameter_pt <= 0:
        raise ValueError("max_diameter_pt must be greater than zero.")
    if gdf.empty:
        raise ValueError("The GeoDataFrame is empty.")

    if gdf.crs is None:
        warnings.warn(
            "The GeoDataFrame has no CRS. Confirm coordinates and projection "
            "before interpreting the map.",
            stacklevel=2,
        )
    elif gdf.crs.is_geographic:
        warnings.warn(
            "The GeoDataFrame is in a geographic CRS. Reproject to a suitable "
            "projected CRS for the study area before mapping.",
            stacklevel=2,
        )

    values = pd.to_numeric(gdf[value_col], errors="coerce")
    finite = pd.Series(
        np.isfinite(values.to_numpy(dtype=float, na_value=np.nan)),
        index=gdf.index,
    )

    negative = finite & values.lt(0)
    if negative.any():
        raise ValueError(
            f"{int(negative.sum())} finite value(s) in {value_col!r} are "
            "negative. Conventional proportional circles require "
            "nonnegative values."
        )

    geom_ok = gdf.geometry.notna() & ~gdf.geometry.is_empty

    if ax is None:
        fig, ax = plt.subplots(figsize=figsize)
    else:
        fig = ax.figure

    # Plot valid geometries as context, including features with missing values.
    base = gdf.loc[geom_ok]
    if not base.empty:
        base.plot(
            ax=ax,
            color=base_color,
            edgecolor=edge_color,
            linewidth=0.5,
            zorder=1,
        )

    # Plot only finite, strictly positive values. Zero has no visible circle.
    draw_mask = geom_ok & finite & values.gt(0)
    if not draw_mask.any():
        raise ValueError(
            "No positive finite values with non-empty geometries are available "
            "to draw."
        )

    selected = gdf.loc[draw_mask]
    symbol_values = values.loc[draw_mask].to_numpy(dtype=float)

    # Representative points work for polygon placement and preserve point locations.
    locations = selected.geometry.representative_point()
    x = locations.x.to_numpy()
    y = locations.y.to_numpy()

    # Matplotlib `s` is area in points squared. This formula makes area linear
    # in value and sets the largest nominal circle diameter to max_diameter_pt.
    sizes = (max_diameter_pt**2) * symbol_values / symbol_values.max()

    # Draw large symbols first, so smaller symbols are less likely to be hidden.
    order = np.argsort(symbol_values)[::-1]
    ax.scatter(
        x[order],
        y[order],
        s=sizes[order],
        marker="o",
        color=symbol_color,
        alpha=symbol_alpha,
        edgecolors="white",
        linewidths=0.4,
        zorder=3,
    )

    # Reference circles use the same area-to-value scaling as the map symbols.
    reference_values = np.unique(
        np.quantile(symbol_values, [0.25, 0.5, 1.0])
    )
    handles = []
    labels = []
    max_value = symbol_values.max()

    for ref_value in reference_values:
        ref_size = max_diameter_pt**2 * ref_value / max_value
        handle = ax.scatter(
            [],
            [],
            s=ref_size,
            marker="o",
            color=symbol_color,
            alpha=symbol_alpha,
            edgecolors="white",
            linewidths=0.4,
        )
        handles.append(handle)
        labels.append(f"{ref_value:,.3g}")

    ax.legend(
        handles,
        labels,
        title=f"{value_col}\n(circle area ∝ value)",
        loc="best",
        frameon=True,
    )

    if title:
        ax.set_title(title)

    ax.set_aspect("equal", adjustable="datalim")
    ax.set_axis_off()
    fig.tight_layout()

    return fig, ax
```

Example:

```python
import geopandas as gpd
import matplotlib.pyplot as plt

areas = gpd.read_file("areas.gpkg")

# Use an appropriate projected CRS for the study area.
areas = areas.to_crs("EPSG:YOUR_SUITABLE_PROJECTED_CRS")

fig, ax = proportional_symbol_map(
    areas,
    "population_total",
    max_diameter_pt=34,
    title="Population by area",
)
plt.show()
```

Replace the example CRS with one selected for the actual study area. Do not copy a CRS code without checking that it is appropriate.

## Joining attributes safely

When joining a table to spatial features, check keys and cardinality before mapping. A one-to-one join is appropriate only if each spatial feature and each table row has a unique matching key.

```python
table = pd.read_csv("attributes.csv")

if areas["area_id"].duplicated().any():
    raise ValueError("Spatial area_id values are not unique.")
if table["area_id"].duplicated().any():
    raise ValueError("Table area_id values are not unique.")

mapped = areas.merge(
    table,
    on="area_id",
    how="left",
    validate="one_to_one",
    indicator=True,
)

print(mapped["_merge"].value_counts())
```

Review unmatched records and missing values before mapping. If the relationship is one-to-many or many-to-one, use an appropriate aggregation or join validation rather than suppressing the warning or accepting duplicated features.

## Assumptions and limitations

- Each mapped value is a valid, nonnegative magnitude.
- Each row represents the intended geographic feature or event.
- Symbol position is an acceptable representation of the feature’s location.
- The chosen maximum symbol diameter is suitable for the map’s scale and density.
- The input CRS is known and appropriate, or the data have been reprojected before composition.
- Reference values in the legend communicate the same linear area scaling as the plotted symbols.

The function does not determine whether the attribute is statistically appropriate, repair invalid geometries, select a projection, resolve duplicate records, or account for visual overlap. Those are data and design decisions that must be checked separately.

## Common errors and remedies

| Error | Why it is a problem | Remedy |
|---|---|---|
| Making radius or diameter linear in value | Overstates large-to-small differences | Make circle area linear in value; for circle radius use the square root of value |
| Mapping rates as though they were totals | Can make larger-population areas look important solely because of population size | Map the measure that answers the question; use a choropleth for rates when appropriate |
| Treating missing values as zero | Hides the difference between unknown and none | Preserve missingness and explain how it is represented |
| Using negative values as ordinary circle areas | Standard circle size cannot encode a negative magnitude | Use a design intended for signed data or choose a different map |
| Plotting in longitude/latitude without consideration | Can distort geography and spatial context | Reproject to a suitable CRS |
| Using polygon centroids blindly | Some centroids fall outside their polygons | Use representative points or an explicitly chosen location method |
| Joining without checking duplicates | Can multiply features and distort the map | Validate keys and join cardinality; aggregate where needed |
| Drawing small circles before large ones | Large circles can hide smaller symbols | Draw large circles first, then smaller ones |
| Choosing a maximum diameter that is too large | Causes excessive overlap and obscures the map | Reduce the maximum diameter, simplify context, or use aggregation |
| Using a nonlinear scale without disclosure | Readers may assume area is proportional when it is not | Keep linear area scaling or clearly label the transformed scale |

## Expected outcomes

A successful output should have:

- Circles whose **areas** increase linearly with the mapped values.
- Symbol positions that correspond to the intended points or areas.
- A legend with values that match the symbol scaling.
- A subdued geographic background that provides context without competing with symbols.
- Clearly handled missing, zero, and invalid values.
- A projection and map extent appropriate to the study area.
- No unexplained distortion from joins, duplicates, or data conversion.

## Verification checklist

### Verify the scaling mathematically

For any two positive values \(v_1\) and \(v_2\), the marker areas should satisfy:

\[
\frac{s_1}{s_2} = \frac{v_1}{v_2}
\]

Because circle diameter is proportional to the square root of area, the diameter ratio should satisfy:

\[
\frac{d_1}{d_2} = \sqrt{\frac{v_1}{v_2}}
\]

A simple check for the implementation’s size calculation:

```python
test_values = np.array([10.0, 40.0, 90.0])
test_sizes = 36**2 * test_values / test_values.max()

assert np.allclose(
    test_sizes / test_values,
    test_sizes[0] / test_values[0],
)
assert np.isclose(test_sizes[-1], 36**2)
```

### Verify the data and map

- Confirm that the mapped field is numeric and has known units.
- Count and inspect null, non-numeric, infinite, zero, and negative values.
- Compare the number of features before and after joins; inspect unmatched keys and duplicates.
- Confirm that all spatial layers use compatible CRSs and that the selected projection fits the study area.
- Inspect symbol locations, particularly for multipart, concave, or unusually shaped polygons.
- Check that the smallest positive values remain visible and the largest symbols do not overwhelm the map.
- Confirm that legend values are readable and that a legend circle at a given value is sized using the same formula as map symbols.
- Review the exported image at its intended display or print size, not only in a notebook preview.