import os
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE'])
script='''#!/usr/bin/env python3
"""Join King County tract geography to supplied ACS estimates.

Inputs are read-only. By default reads tracts_wa.gpkg and acs_wa.csv from
AGENT_DATA_DIR and writes results.csv to AGENT_WORKSPACE.
"""
from pathlib import Path
import os
import sqlite3
import pandas as pd

DATA = Path(os.environ["AGENT_DATA_DIR"])
OUT = Path(os.environ["AGENT_WORKSPACE"])
GEO_FILE = DATA / "tracts_wa.gpkg"
ACS_FILE = DATA / "acs_wa.csv"


def main():
    acs = pd.read_csv(ACS_FILE, dtype={"GEOID": "string"})
    with sqlite3.connect(GEO_FILE) as con:
        geo = pd.read_sql_query(
            "SELECT GEOID, STATEFP, COUNTYFP, TRACTCE, NAMELSAD, ALAND, AWATER FROM tracts",
            con,
        )
    geo["GEOID"] = geo["GEOID"].astype("string")
    if acs["GEOID"].isna().any() or geo["GEOID"].isna().any():
        raise ValueError("Missing GEOID in a source table")
    if acs["GEOID"].duplicated().any() or geo["GEOID"].duplicated().any():
        raise ValueError("GEOID must be unique in both inputs")

    # Require a complete one-to-one match before filtering to King County.
    joined = acs.merge(geo, on="GEOID", how="outer", validate="one_to_one", indicator=True)
    unmatched = joined["_merge"] != "both"
    if unmatched.any():
        raise ValueError(f"Unmatched source GEOIDs: {int(unmatched.sum())}")
    joined = joined.drop(columns="_merge")
    king = joined[(joined["state"].astype(int) == 53) & (joined["COUNTYFP"] == "033")].copy()

    # Comparison requires an observed median income estimate and positive
    # tract population. Missing income stays missing; it is never set to zero.
    income = pd.to_numeric(king["median_household_income_usd_est"], errors="coerce")
    population = pd.to_numeric(king["total_population_est"], errors="coerce")
    king["income_comparison_eligible"] = income.notna() & population.gt(0)
    king["ineligibility_reason"] = ""
    king.loc[income.isna(), "ineligibility_reason"] = "median household income unavailable"
    zero_pop = population.isna() | population.le(0)
    king.loc[zero_pop & income.notna(), "ineligibility_reason"] = "population not positive"
    king.loc[zero_pop & income.isna(), "ineligibility_reason"] = (
        "median household income unavailable; population not positive"
    )

    king = king.rename(columns={"NAMELSAD": "tract_name_geography", "NAME": "tract_name_acs"})
    columns = [
        "GEOID", "STATEFP", "COUNTYFP", "TRACTCE", "tract_name_geography", "tract_name_acs",
        "total_population_est", "median_household_income_usd_est", "poverty_universe_est",
        "below_poverty_est", "ALAND", "AWATER", "income_comparison_eligible", "ineligibility_reason",
    ]
    king[columns].sort_values("GEOID").to_csv(OUT / "results.csv", index=False, na_rep="")

    eligible = king["income_comparison_eligible"]
    print(f"King County tracts: {len(king)}")
    print(f"Eligible tracts: {int(eligible.sum())}")
    print(f"Eligible population (sum of tract total_population_est): {int(population[eligible].sum())}")
    print(f"County population (sum of tract total_population_est): {int(population.sum())}")
    print("Ineligible tracts:")
    print(king.loc[~eligible, ["GEOID", "NAME", "total_population_est", "ineligibility_reason"]].to_string(index=False))


if __name__ == "__main__":
    main()
'''
(w/'analysis.py').write_text(script)
print('wrote',w/'analysis.py')