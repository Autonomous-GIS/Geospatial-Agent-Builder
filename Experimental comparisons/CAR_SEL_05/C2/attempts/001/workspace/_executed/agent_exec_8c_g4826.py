import os
p=os.path.join(os.environ['AGENT_WORKSPACE'],'analysis.py')
s=open(p).read()
s=s.replace("label=f'{lo:.1f}–{hi:.1f} mi / 100 sq mi'))", "label=(f'{lo:.1f} to <{hi:.1f} mi / 100 sq mi' if i < 5 else f'{lo:.1f}–{hi:.1f} mi / 100 sq mi (incl.)')))" )
open(p,'w').write(s)
print('patched legend')