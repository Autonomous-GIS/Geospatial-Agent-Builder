import pathlib,os
ws=pathlib.Path(os.environ['AGENT_WORKSPACE']); p=ws/'_executed/agent_exec_8fm6rn9e.py'; s=p.read_text()
s=s.replace('from scipy.ndimage import convolve\n','from scipy.ndimage import convolve, correlate\n')
s=s.replace('dzdx=convolve(zcalc,kx,mode=', 'dzdx=correlate(zcalc,kx,mode=')
s=s.replace('dzdy=convolve(zcalc,ky,mode=', 'dzdy=correlate(zcalc,ky,mode=')
exec(compile(s,str(p),'exec'))
# synthetic sanity check: z increases 0.1 per metre east and 0.05 per metre north.
import numpy as np
from scipy.ndimage import correlate
r=60.; n=21
rows,cols=np.mgrid[:n,:n]
plane=0.1*cols*r - 0.05*rows*r
kx=np.array([[-1,0,1],[-2,0,2],[-1,0,1]],float)/(8*r)
ky=np.array([[1,2,1],[0,0,0],[-1,-2,-1]],float)/(8*r)
print('synthetic gradients',float(correlate(plane,kx)[10,10]),float(correlate(plane,ky)[10,10]),'expected',.1,.05)
