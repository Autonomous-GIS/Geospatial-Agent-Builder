import matplotlib.pyplot as plt
for name in ['terrain','gist_earth','gist_earth_r','viridis','gist_terrain']:
 c=plt.get_cmap(name)
 print(name,[tuple(round(v,2) for v in c(i)[:3]) for i in [0,.5,.8,1]])