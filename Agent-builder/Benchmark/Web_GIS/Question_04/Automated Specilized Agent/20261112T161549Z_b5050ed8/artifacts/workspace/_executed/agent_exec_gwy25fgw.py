from pathlib import Path
import os
p=Path(os.environ['AGENT_WORKSPACE'])/'brooklyn_school_explorer.html'
s=p.read_text()
old="const colors={'13':'#007c91','14':'#7652a1','15':'#b76a00','17':'#596773'};\nconst byATS="
new="const colors={'13':'#007c91','14':'#7652a1','15':'#b76a00','17':'#596773'};\nconst legend=document.getElementById('legend'); for(const [code,color] of Object.entries(colors)){const item=document.createElement('span');item.innerHTML='<i class=\"swatch\" style=\"background:'+color+'\"></i>Geographic code '+code;legend.appendChild(item)}\nconst byATS="
assert old in s
p.write_text(s.replace(old,new))
print('legend patched')