import datetime
for x in [1723704945000,1723803860000]:print(datetime.datetime.fromtimestamp(x/1000,datetime.timezone.utc).isoformat())