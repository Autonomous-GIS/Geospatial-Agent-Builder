import os,json
p=os.path.join(os.environ['AGENT_WORKSPACE'],'skill_task_state.json');d=json.load(open(p))
d['verified_results']['Brooklyn']['weighted_records_per_10000']=2.249599
d['verified_results']['Brooklyn']['records_in_NTAs_with_missing_population']=8
d['verified_results']['Queens']['weighted_records_per_10000']=1.756310
d['verified_results']['Queens']['records_in_NTAs_with_missing_population']=0
d['validation']['population_nulls'] += ' Brooklyn has 8 records in 3 null-population NTAs, omitted from both mapped population rates and borough weighted-rate numerator; revised borough rate uses only records in valid-population NTAs (592 of 600). Queens has no records in null-population NTAs.'
open(p,'w').write(json.dumps(d,indent=2));print('updated')