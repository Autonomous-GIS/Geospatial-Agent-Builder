import numpy as np
vals=np.array([220346,14883,482302,481399,479464,151627,87423,105769,3246886,412276,253915,114224,162124,3868,102370,39183])
codes=[11,12,21,22,23,24,31,41,42,43,52,71,81,82,90,95]
d=dict(zip(codes,vals)); total=vals.sum(); dev=sum(d[x] for x in [21,22,23,24]); water=d[11]; missing=0
print(total,dev,water,total-dev-water,dev/total*100,dev/(total-water)*100, total*900/1e6,dev*900/1e6,water*900/1e6,(total-dev-water)*900/1e6)
print('shares',*[100*x/total for x in [dev,water,total-dev-water]])
