## Reconciliation

The supplied summaries give **4,188** and **10,030**, but those figures match different counts in `facilities_brooklyn.csv`:

- **10,030** is the row count; all rows have a unique `uid`. It is defensible as a count of **records**, not necessarily of physical sites.
- **4,188** exactly matches the number of distinct values in the `bin` field **when `0` is included**. There are 1,564 rows with `bin=0`; excluding that placeholder leaves **4,187 distinct nonzero values**. This is a plausible explanation for the smaller summary, but the summary does not document its method, so that attribution is not proven.

Neither figure is established as a count of distinct physical premises. The records do not provide a documented site-level key or deduplication rule. Other counts are also only proxies: there are **5,754 distinct nonzero latitude/longitude pairs**, but identical coordinates do not prove that records share one premise, and distinct coordinates do not prove that they represent distinct premises.

## Locations not resolved by the supplied fields

**148 records** have `(0,0)` latitude/longitude and blank geometry; all also have `bin=0` and `bbl=0`. Of those, **38 also lack a street address**. Those 38 cannot be placed using the structured location fields supplied; facility names may help with follow-up, but do not resolve the locations on their own. The other 110 have address text but no usable point geometry to verify it.

The source and summaries do not supply a data date, CRS/datum metadata, a data dictionary, or counting methods. So the coordinate and identifier counts should be treated as proxies, not verified physical-site totals.

I saved the 38 unresolved records in `Workspace/brooklyn_unlocated_no_address.csv` and the calculation record in `Workspace/skill_task_state.json`.
