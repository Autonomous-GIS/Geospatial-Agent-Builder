# Centre County nearest-hospital comparison

## Finding

The county-only distances can look unexpectedly large because the supplied inventory contains just **3 recorded OPEN hospital locations inside Centre County**, compared with **264 recorded OPEN Pennsylvania locations**. The three in-county records are one GENERAL ACUTE CARE, one PSYCHIATRIC, and one REHABILITATION facility; thus the literal inventory is not equivalent to a set of general acute-care hospitals. The points agree with Centre County FIPS 42027 and fall inside its supplied county polygon.

Across the county’s 41 census tracts, using Census internal-point coordinates, nearest straight-line distance averages **9.73 km** (median **5.92**, maximum **33.51**) with only in-county destinations. Searching all recorded OPEN PA locations gives **8.92 km** (median **5.92**, maximum **30.46**). The nearest facility changes for **4/41** tracts: two find a closer recorded facility in Clinton County and two in Blair County. The largest reduction is **13.21 km** (tract 42027010801: 33.51 to 20.31 km). Thus cross-county destinations explain specific long county-only distances, while most tract distances do not change; the median is unchanged.

## Method and limits

`results.csv` gives one row per tract, the selected facility IDs/counties/types, both distances, and the reduction. Origins are tract Census internal points (not population-weighted); distances are WGS84 ellipsoidal point-to-point geodesics in km. The county set uses recorded county FIPS 42027, checked against the supplied polygon; the statewide set uses state=PA and status=OPEN, with valid coordinates. No facility-type restriction was applied. This measures geometric separation, **not road distance, travel time, realized access, or service availability**. Tract means are unweighted; no tract population input was supplied. Facility status/type and inventory completeness are only as recorded and undated here. A service-specific inventory, residentially weighted origins, and routing would be needed for a practical access assessment.

Reproduce with `python analysis.py` in the provided environment (reads `AGENT_DATA_DIR`, writes `AGENT_WORKSPACE`).