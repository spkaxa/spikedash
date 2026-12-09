import re
src = open('index (3).html', encoding='utf-8').read()
js = re.search(r'<script type="module">(.*?)</script>', src, re.S).group(1)
jl = js.split('\n')

# 1. восстановить заголовок renderEditorHome
hdr = "function renderEditorHome(){const box=$('#ehList');if(!box)return;box.innerHTML='';"
i = [k for k,l in enumerate(jl) if l.startswith("if(!MYLEVELS.length){box.innerHTML=")][0]
A = jl[:i] + [hdr] + jl[i:]

# 2. удалить заглушку, затирающую функцию
i = [k for k,l in enumerate(A) if l.strip()=='renderEditorHome = function(){'][0]
B = A[:i] + A[i+4:]

# 3. починить обрубок try
fix = """try{await FB.set('levels/'+editor.id,rec);
const mi=MYLEVELS.findIndex(x=>x.id===editor.id);
if(mi>=0){MYLEVELS[mi].publishedOnline=true;await saveLevels()}
ACH.publisher=true;checkAch();toast('🌐 Опубликовано!');show('online')}catch(e){toast('Ошибка')}};"""
i = [k for k,l in enumerate(B) if l.startswith("try{await FB.set('levels/'+editor.id,rec);const mi=")][0]
C = B[:i] + fix.split('\n') + B[i+5:]

# 4. убрать вторую boot и мусорную скобку
i = [k for k,l in enumerate(C) if l.startswith("(async function boot(){resize();")][0]
j = [k for k,l in enumerate(C) if l.strip()=='}' and k>i+15][0]
js = '\n'.join(C[:i] + C[i+1:j] + C[j+1:])

# 5. логические фиксы
reps = [
 ("   else if(this.mode==='ship'){if(this.vy>0)this.y=bB-sb[3];else this.y=bT-sb[1];this.vy=0}\n   else{this.dead=true;return}}}",
  "   else{this.dead=true;return}}}"),
 ("const merged=arr.concat(LOCAL_CHAT.filter(l=>!arr.some(a=>a.text===l.text&&Math.abs((a.ts||0)-l.ts)<4000)));\nmerged.sort((a,b)=>(a.ts||0)-(b.ts||0));renderChat(merged)",
  "const seen={};arr.forEach(a=>{if(a.uid&&a.text)seen[a.uid+'|'+a.text]=1});\nconst keep=LOCAL_CHAT.filter(l=>!seen[l.uid+'|'+l.text]);\nconst merged=arr.concat(keep);\nmerged.sort((a,b)=>(a.ts||0)-(b.ts||0));renderChat(merged.slice(-150))"),
 ("if(LOCAL_CHAT.length>100)LOCAL_CHAT.shift();", "if(LOCAL_CHAT.length>300)LOCAL_CHAT.shift();"),
 ("function seg_gap(){return[[O('s',3,0),O('ss',6,0),O('s',9,0)],14]}",
  "function seg_gap(){return[[O('s',3,0),O('ss',9,0)],16]}"),
 ("function seg_mini(){return[[O('ss',3,0),O('ss',4,0),O('ss',5,0),O('ss',6,0)],12]}",
  "function seg_mini(){return[[O('ss',3,0),O('ss',4,0),O('ss',10,0),O('ss',11,0)],18]}"),
 ("function seg_side(){return[[O('b',3,0),O('b',3,1),O('sR',4,1),O('b',5,0),O('b',5,1),O('sL',2,1),O('ss',7,0)],12]}",
  "function seg_side(){return[[O('sl',2,0),O('b',3,0),O('b',3,1),O('b',4,0),O('b',4,1),O('sr',5,1),O('b',5,0),O('ss',8,0)],14]}"),
 ("['deco',3],['mini'],['sp1'],['orb6'],['hill'],['gap'],['sp1'],['plateau'],['ship',300,'a']",
  "['deco',3],['sp1'],['hill'],['orb6'],['sp1'],['plateau'],['deco',3],['sp1'],['ship',300,'a']"),
 ("['orb8'],['side'],['stairs'],['sp2'],['gap'],['ship',320,'a']",
  "['orb8'],['stairs'],['sp2'],['gap'],['deco',3],['ship',320,'a']"),
 ("['deco',3],['mini'],['sp2'],['hill'],['flat',6]", "['deco',3],['sp2'],['hill'],['flat',6]"),
]
for a,b in reps:
    assert a in js, 'не найдено: '+a[:50]
    js = js.replace(a,b)

# 6. новые адские сегменты + переработка The Challenge
segs = """function seg_hell1(){const o=[O('py',2,0),O('s',3,0),O('s',4,0),O('s',5,0)];
for(const wx of[7,8])for(let j=0;j<3;j++)o.push(O('b4',wx,j));
o.push(O('sd',7,4),O('sd',8,4),O('s',10,0),O('s',11,0),O('oy',13,2));
for(let i=0;i<4;i++)o.push(O('s',12+i,0));
return[o,20]}
function seg_hell2(){const o=[O('ob',3,2)];
for(let i=1;i<=14;i++){o.push(O('b',3+i,6));o.push(O('s',3+i,0))}
o.push(O('sd',8,5),O('sd',13,5),O('pd',19,0),O('ss',22,0),O('ss',23,0));
return[o,28]}
function seg_hell3(){const o=[];
for(let i=0;i<10;i++)o.push(O('s',3+i,0));
o.push(O('oy',5,2),O('op',9,3),O('w',15.5,.15),O('ss',19,0),O('ss',20,0));
return[o,25]}
"""
js = js.replace("const SEG={", segs+"const SEG={")
js = js.replace("ship:seg_ship};", "ship:seg_ship,hell1:seg_hell1,hell2:seg_hell2,hell3:seg_hell3};")
old = """(function(){const seq=[['flat',8]];
for(let i=0;i<24;i++){seq.push(['blue']);if(i%4===3)seq.push(['deco',3])}
seq.push(['ship',156,'a']);seq.push(['sp2']);seq.push(['flat',6]);"""
new = """(function(){const seq=[['flat',8],['sp2'],['hell1'],['deco',3],['blue'],['hell2'],['sp3'],['hell1'],
 ['deco',3],['chain10'],['hell3'],['blue'],['hell2'],['padwall'],['hell1'],['deco',3],
 ['hell3'],['sp3'],['blue'],['hell2'],['chain10'],['hell1'],['deco',3],['hell3'],
 ['ship',156,'a'],['sp3'],['hell2'],['flat',6]];"""
assert old in js
js = js.replace(old,new)

# 7. экспорт/импорт уровней
exp = """
function exportLevels(){
 if(!MYLEVELS.length)return toast('Нет уровней');
 const blob=new Blob([JSON.stringify({v:7,levels:MYLEVELS},null,1)],{type:'application/json'});
 const a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download='spike-dash-levels.json';
 document.body.appendChild(a);a.click();document.body.removeChild(a);
 setTimeout(()=>URL.revokeObjectURL(a.href),2000);toast('Сохранено: '+MYLEVELS.length)}
function importLevels(){
 const inp=document.createElement('input');inp.type='file';inp.accept='.json,application/json';
 inp.onchange=()=>{const f=inp.files&&inp.files[0];if(!f)return;const rd=new FileReader();
  rd.onload=async()=>{try{const d=JSON.parse(String(rd.result));const arr=Array.isArray(d)?d:(d.levels||[]);
   const seen={};MYLEVELS.forEach(l=>{if(l&&l.id)seen[l.id]=1});let added=0;
   arr.forEach(l=>{if(l&&l.id&&l.objs&&!seen[l.id]){seen[l.id]=1;MYLEVELS.push(l);added++}});
   await saveLevels();renderEditorHome();toast(added?('Загружено: '+added):'Новых нет')}catch(e){toast('Ошибка файла')}};
  rd.readAsText(f)};inp.click()}
"""
js = js.replace("function renderEditorHome(){", exp+"\nfunction renderEditorHome(){", 1)
js = js.replace("(async function boot(){", "$('#expLv').onclick=exportLevels;\n$('#impLv').onclick=importLevels;\n\n(async function boot(){", 1)

btn = '<button class="btn ghost sm" id="importOld">📥 Найти старые</button>'
src = src.replace(btn, btn+'<button class="btn ghost sm" id="expLv">💾 В файл</button><button class="btn ghost sm" id="impLv">📂 Из файла</button>')
out = src.replace(re.search(r'<script type="module">(.*?)</script>', src, re.S).group(1), js).replace('beta 6','beta 7')
open('index.html','w',encoding='utf-8').write(out)
print('ГОТОВО -> index.html (beta 7)')
