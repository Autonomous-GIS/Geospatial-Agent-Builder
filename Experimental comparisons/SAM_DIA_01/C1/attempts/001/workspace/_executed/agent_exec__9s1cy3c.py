print(roads.MTFCC.value_counts(dropna=False).to_string()); print('county codes',roads.county_geoid.value_counts().head(10).to_dict());print('rt',roads.RTTYP.value_counts(dropna=False).to_dict())
