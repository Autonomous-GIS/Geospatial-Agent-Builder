import os,pathlib
p=pathlib.Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'; s=p.read_text(); old="""    pa['comparison_usable'] = False
    pa['comparison_record_status'] = 'alternate_representation'
    pa['_duration_rank'] = pa.sample_duration.map(PREFERENCE).fillna(99)
    eligible = pa[(pa.sample_duration != '1 HOUR') | (pa.observation_count == 24)].copy()
    eligible = eligible.sort_values(KEY + ['_duration_rank','_source_row'], kind='stable')
    selected_idx = eligible.drop_duplicates(KEY, keep='first').index
    pa.loc[selected_idx, 'comparison_usable'] = True
    pa.loc[selected_idx, 'comparison_record_status'] = 'selected_daily_record'
    ineligible_idx = pa.index.difference(eligible.index)
    pa.loc[ineligible_idx, 'comparison_record_status'] = 'excluded_incomplete_hourly_day'
"""
new="""    pa['comparison_usable'] = False
    pa['comparison_record_status'] = 'alternate_representation'
    pa['_duration_rank'] = pa.sample_duration.map(PREFERENCE).fillna(99)
    eligible = pa[(pa.sample_duration != '1 HOUR') | (pa.observation_count == 24)].copy()
    eligible = eligible.sort_values(KEY + ['_duration_rank','_source_row'], kind='stable')
    selected_idx = eligible.drop_duplicates(KEY, keep='first').index
    pa.loc[selected_idx, 'comparison_usable'] = True
    pa.loc[selected_idx, 'comparison_record_status'] = 'selected_daily_record'
    selected_keys = eligible.loc[selected_idx, KEY].drop_duplicates().assign(_has_usable=True)
    pa = pa.merge(selected_keys, on=KEY, how='left', sort=False)
    incomplete_only = (pa.sample_duration == '1 HOUR') & (pa.observation_count != 24) & pa._has_usable.isna()
    pa.loc[incomplete_only, 'comparison_record_status'] = 'excluded_incomplete_hourly_day'
"""
assert old in s
p.write_text(s.replace(old,new))
print('updated')
