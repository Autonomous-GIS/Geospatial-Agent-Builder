from pathlib import Path
import os,re,subprocess
W=Path(os.environ['AGENT_WORKSPACE']);html=(W/'index.html').read_text();src=re.search(r'<script>(.*?)</script>',html,re.S).group(1)
src=src.replace('window.addEventListener(\'resize\',resize);load();','window.addEventListener(\'resize\',resize);await load();')
wrapper=r'''const fs=imports.gi.Gio.File;const root=ARGV[0];
function readJson(name){const [ok,b]=fs.new_for_path(root+'/'+name).load_contents(null);return JSON.parse(new TextDecoder().decode(b));}
class E{constructor(id=''){this.id=id;this.value='';this.checked=['showParks','showSchools','showNta'].includes(id);this.textContent='';this.children=[];this.attributes={};this.handlers={};this.classList={add(){},remove(){}};this.clientWidth=id==='map'?900:300;this.clientHeight=id==='map'?640:300;this.width=0;this.height=0;this.ctx={lineTo(){stats.lines++},moveTo(){},closePath(){},beginPath(){},fill(){},stroke(){},clearRect(){},fillRect(){},setTransform(){},arc(){},strokeText(){},fillText(){}};}
 getContext(){return this.ctx}getBoundingClientRect(){return {left:0,top:0,width:this.clientWidth,height:this.clientHeight}} addEventListener(k,fn){this.handlers[k]=fn}setPointerCapture(){}setAttribute(k,v){this.attributes[k]=v}append(...a){this.children.push(...a)}replaceChildren(...a){this.children=[...a]}}
const stats={lines:0};const els=new Map();const document={getElementById(id){if(!els.has(id))els.set(id,new E(id));return els.get(id)},createElement(tag){return new E(tag)}};
const window={devicePixelRatio:1,addEventListener(){},dispatchEvent(){}};const Event=class{};const console={error(...x){throw Error(x.join(' '))}};
async function fetch(name){const f=readJson(name);return {ok:true,json:async()=>f}};
(async()=>{const result=await (new Function('document','window','fetch','Event','console',`return (async()=>{${SRC}\nreturn {app,setNta,currentParks,currentSchools,selectTab,renderResults,selectFeature};})()`))(document,window,fetch,Event,console);
return result;})().then(({app,setNta,currentParks,currentSchools,selectTab,renderResults,selectFeature})=>{
 if(app.parks.length!==2061||app.schools.length!==600||app.ntas.length!==69)throw Error('full counts mismatch');
 const full=[currentParks().length,currentSchools().length];setNta('BK0101',false);const green=[currentParks().length,currentSchools().length];setNta('BK0102',false);const will=[currentParks().length,currentSchools().length];
 if(String(full)!=='2061,600'||String(green)!=='14,5'||String(will)!=='32,11')throw Error('membership mismatch '+[full,green,will]);
 setNta('',false);const search=document.getElementById('search');search.value='13K003';selectTab('schools');renderResults();if(document.getElementById('resultCount').textContent!=='1 match')throw Error('search mismatch '+document.getElementById('resultCount').textContent);
 selectFeature(app.schools[0],'school',false);if(app.selected.f.properties.ATS!=='13K003')throw Error('identify/detail mismatch');
 print(JSON.stringify({runtime:'mock-DOM/canvas execution',counts:{parks:full[0],schools:full[1],ntas:app.ntas.length},greenpoint:green,williamsburg:will,searchMatches:document.getElementById('resultCount').textContent,canvasLineToCalls:stats.lines,selectedSchool:app.selected.f.properties.ATS}));
}).catch(e=>{printerr(e.stack||String(e));imports.mainloop.quit()});
'''.replace('${SRC}',src)
(W/'_harness_tmp.js').write_text(wrapper)
p=subprocess.run(['/usr/bin/gjs',str(W/'_harness_tmp.js'),str(W)],capture_output=True,text=True,timeout=60)
print('exit',p.returncode,'stdout',p.stdout[-1200:],'stderr',p.stderr[-1600:])
