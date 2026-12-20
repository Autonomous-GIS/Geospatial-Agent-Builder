import glob,os
p=sorted(glob.glob(os.path.join(os.environ['AGENT_WORKSPACE'],'_executed','agent_exec_m4pu_zi6.py')))[0]
s=open(p).read().replace('(low1&(lc1==c)*row_area[:,None])','((low1&(lc1==c))*row_area[:,None])')
# preserve False conditional branch but fix total computed branch expression
s=s.replace('((v1&dev)*row_area[:,None]).sum()', '((v1&dev)*row_area[:,None]).sum()')
exec(compile(s,p,'exec'))