## Assessment

**An exact neighborhood-by-neighborhood numerical comparison is not established by the available tool results.** The summary files have the same 69-feature structure, the same `nta2020` and `school_count` fields, and no reported nulls or invalid geometries. A spatial join between the summaries matched all 69 neighborhoods one-to-one, with no many-to-many matches. That supports geographic alignment, but **does not show whether the two `school_count` values agree or differ**.

The files have different SHA-256 hashes, so they are not byte-identical; that alone does not establish a difference in their counts, its size, or its pattern across neighborhoods.

| Evidence | What can be established |
|---|---|
| Summary A and B | 69 features each; same fields; no reported nulls or invalid geometries |
| Spatial correspondence of summaries | 69 targets matched; zero many-to-many matches in the `contains` join |
| School records | 600 point records; validation flagged 180 repeated point geometries |
| Point-to-neighborhood joins | The tool reported 56 matched neighborhood features for both `contains` and `intersects`, and flagged many-to-many matches. It did **not** expose the per-neighborhood aggregates needed to compare those counts with A and B. |

The repeated school-point geometries are a QA flag, **not proof of duplicate school records**: distinct records may share a location. Without checking school identifiers and the intended counting rule, they should not simply be removed.

## What remains unresolved

The available outputs do not provide the per-neighborhood values from A and B, or a row-level difference table. Consequently, I cannot defensibly report which neighborhoods disagree, the magnitude or direction of any differences, or whether either summary matches an independent recount of the school records.

The geometry and feature-count checks also cannot explain how either summary was produced. Explanations would require processing records or equivalent documentation, including the school inclusion and deduplication rules, the point assignment predicate and handling of boundary points, the aggregation procedure, and the dates and versions of the school and neighborhood data. Source provenance, licensing, dates, and positional accuracy were not independently verified.

**Conclusion:** geographic coverage appears aligned, but the numerical disagreement itself is unquantified on the evidence exposed here. This is a limitation of the available comparison, not evidence that the summaries agree. To resolve it, provide per-neighborhood values (or a readable export) and processing documentation; then compare by `nta2020` and audit the school records against the stated counting and boundary-assignment rules. Any resulting neighborhood counts would remain sensitive to those definitions and should not be interpreted as causal or as school-access measures.

Derived checks were saved locally: summary alignment join **D0006** and school-to-neighborhood joins **D0007–D0008**. These support the checks above but are not a QA certificate or publication-ready result.
