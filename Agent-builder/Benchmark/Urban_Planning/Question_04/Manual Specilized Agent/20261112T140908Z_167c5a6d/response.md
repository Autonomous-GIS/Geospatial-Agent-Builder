## Assessment

- **Jurisdiction:** Bronx, New York City.
- **Decision stage:** Draft report and hypothetical scenario analysis.
- **Objective:** Reconcile neighborhood allocations with the stated **12,000-unit scenario total** while preserving the scenario’s allocation meaning.
- **Effective policy date:** Not supplied. This is not a finding about current zoning or an effective housing policy.

I found the scenario CSV and two 50-feature neighborhood layers. The CSV has fields for scenario, total units, distribution rule, and status, but the inspection result did **not** expose the actual row values. The neighborhood layers each have 50 multipolygons in EPSG:4326, with `nta2020` as a key. Each layer passed its individual geometry/key validation; that does **not** verify that their neighborhood records or allocation totals agree. Both layers lack documented source, custodian, license, and valid-time metadata. The `older_adult_share_pct` field has 9 nulls.

**I therefore cannot responsibly state the draft’s actual unit sum, its numerical difference from 12,000, or which neighborhoods account for it from the tool results available.** The reported 12,000 is a hypothetical scenario target, not observed housing, legal capacity, or an entitlement.

## Defensible correction

Use the scenario table’s intended distribution rule and retain **12,000 as the scenario-wide total**. First reconcile the neighborhood records to the intended geography—one allocation per `nta2020`, with no unintended duplicates or omissions—and verify which layer is the authoritative allocation layer.

If the intended rule is proportional to the draft’s existing neighborhood allocations \(a_i\), and their verified sum is \(S>0\), calculate:

\[
u_i^* = 12{,}000 \times \frac{a_i}{S}
\]

For whole-unit reporting, take the floors of \(u_i^*\) and assign the remaining units to neighborhoods with the largest fractional remainders, using `nta2020` as a deterministic tie-break. This preserves the existing distribution as closely as possible while making the integer allocations sum to exactly 12,000. **Do not use proportional rescaling** if the table specifies a different rule; in that case, recompute from that rule and the documented inputs.

The corrected report should show the original draft sum, the difference from 12,000, the correction method, and a check that the final neighborhood allocations total exactly 12,000. Until the CSV values and neighborhood allocations can be read and cross-checked, an exact numerical correction remains unverified. The missing source/vintage information and allocation assumptions should be disclosed before public or municipal review.
