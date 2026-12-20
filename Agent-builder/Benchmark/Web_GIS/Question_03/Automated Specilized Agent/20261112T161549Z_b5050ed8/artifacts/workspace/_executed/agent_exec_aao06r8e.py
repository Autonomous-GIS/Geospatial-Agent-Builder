import pathlib,os,re
APP=pathlib.Path(os.environ['AGENT_WORKSPACE'])/'brooklyn-webgis'
p=APP/'index.html'; s=p.read_text();s=s.replace("return [R*lon*Math.PI/180,R*Math.log(Math.tan(Math.PI/4+clamped*Math.PI/360))]","return [R*lon*Math.PI/180,-R*Math.log(Math.tan(Math.PI/4+clamped*Math.PI/360))]")
s=s.replace("d+=`${i?'L':'M'}${x.toFixed(2)},${(-y).toFixed(2)} `","d+=`${i?'L':'M'}${x.toFixed(2)},${y.toFixed(2)} `")
s=s.replace("translate(${group.xy[0]} ${-group.xy[1]})","translate(${group.xy[0]} ${group.xy[1]})")
s=s.replace('<rect class="water" x="-100000000" y="-100000000" width="200000000" height="200000000"></rect>','')
s=s.replace("function setView(v){view=v;svg.setAttribute('viewBox',`${v.x} ${v.y} ${v.w} ${v.h}`)}","function setView(v){view=v;svg.setAttribute('viewBox',`${v.x} ${v.y} ${v.w} ${v.h}`);updateMarkerRadii()}\nfunction updateMarkerRadii(){if(!view)return;const rect=svg.getBoundingClientRect();if(!rect.width)return;const unit=view.w/rect.width;schoolLayer.querySelectorAll('circle').forEach(c=>{const g=c.parentNode;c.setAttribute('r',unit*(g.classList.contains('multi')?6:4.4))})}")
s=s.replace("load();\n})();","load();window.addEventListener('resize',()=>{if(view)updateMarkerRadii()});\n})();")
p.write_text(s)
print('modified map; contains old inversion?', '(-y).toFixed' in s, 'data rect?', 'class="water"' in s)
