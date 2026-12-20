from pathlib import Path
p=Path(__import__('os').environ['AGENT_WORKSPACE'])/'index.html';s=p.read_text();s=s.replace("const c=bb.map((v,i)=>i<2?(merc(bb[0],bb[1])[i]):v);const lo=merc", "const lo=merc");p.write_text(s)
print('removed unused fit extent expression')