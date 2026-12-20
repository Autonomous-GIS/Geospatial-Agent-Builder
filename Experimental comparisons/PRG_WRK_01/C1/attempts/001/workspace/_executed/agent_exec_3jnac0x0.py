import pathlib,os
p=pathlib.Path(os.environ['AGENT_WORKSPACE'])/'poverty_pipeline.py'
s=p.read_text()
s=s.replace('''        if df[field].lt(0).any():
            raise ValueError(f"{field} contains negative estimates")
''','''        if df[field].lt(0).any():
            raise ValueError(f"{field} contains negative estimates")
        if not np.equal(df[field], np.floor(df[field])).all():
            raise ValueError(f"{field} must contain integer count estimates")
''')
s=s.replace('''        if d[col].isna().any() or not np.isfinite(d[col]).all() or d[col].lt(0).any():
            raise ValueError(f"Invalid values in {col}")
''','''        if d[col].isna().any() or not np.isfinite(d[col]).all() or d[col].lt(0).any():
            raise ValueError(f"Invalid values in {col}")
        if not np.equal(d[col], np.floor(d[col])).all():
            raise ValueError(f"{col} must contain integer count estimates")
''')
s=s.replace('''    grouped["above_poverty_estimate"] = (
        grouped["poverty_universe_estimate"] - grouped["below_poverty_estimate"]
    )
''','''    count_columns = [
        "total_population_estimate", "poverty_universe_estimate",
        "below_poverty_estimate",
    ]
    grouped[count_columns] = grouped[count_columns].astype("int64")
    grouped["above_poverty_estimate"] = (
        grouped["poverty_universe_estimate"] - grouped["below_poverty_estimate"]
    ).astype("int64")
''')
s=s.replace('''    if "NAME" in counties.columns:
        counties = counties.rename(columns={"NAME": "county_name"})
    else:
        counties["county_name"] = counties["GEOID"]
''','''    if "NAME" in counties.columns:
        counties = counties.rename(columns={"NAME": "county_name"})
        counties["county_name"] = counties["county_name"].astype("string").str.strip()
        counties["county_name"] = counties["county_name"].where(
            counties["county_name"].str.lower().str.endswith("county"),
            counties["county_name"] + " County",
        )
    else:
        counties["county_name"] = counties["GEOID"]
''')
p.write_text(s)
print('updated')