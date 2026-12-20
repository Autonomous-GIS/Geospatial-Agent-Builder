The three deliverables are ready:

- [results.csv](sandbox:/tmp/gis_run_sukvbn_9/workspace/results.csv)
- [decision_note.md](sandbox:/tmp/gis_run_sukvbn_9/workspace/decision_note.md)
- [analysis.py](sandbox:/tmp/gis_run_sukvbn_9/workspace/analysis.py)

The CSV reports 15 observed class codes over **3,211,251 valid included cells**. I independently recomputed the counts and confirmed they match; percentages sum to 100% within floating-point precision. The reusable function also passed synthetic checks for NoData handling, valid zero and sparse/negative codes, and an empty valid-cell scope.
