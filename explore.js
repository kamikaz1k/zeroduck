const $=i=>document.getElementById(i),W=132,H=108,N=14252,fmt=n=>n.toLocaleString('en-US');
const Q={ads8:['Which ads brought visitors?',"SELECT AdvEngineID, count(*) FROM t WHERE AdvEngineID <> 0 GROUP BY 1 ORDER BY count(*) DESC, 1"],
google:['How many pages mention Google?',"SELECT count(*) FROM t WHERE URL LIKE '%google%'"],
users:['How many different visitors?',"SELECT count(DISTINCT UserID) FROM t"],
phrases:['What did people search for?',"SELECT SearchPhrase, count(*) n FROM t WHERE SearchPhrase <> '' GROUP BY 1 ORDER BY n DESC LIMIT 10"]};
const ASK={ads8:'Count the page views that came from each ad system, biggest first. ZeroDuck’s answer: system 27, with 107,433 of the 8 million page views.',
google:'Count the page views whose web address contains “google”. ZeroDuck’s answer: 95, out of 1 million page views.',
users:'Count each visitor once, however many pages they opened. ZeroDuck’s answer: 79,842 visitors behind 1 million page views.',
phrases:'List the 10 most common searches that led to a page view. ZeroDuck’s answer: the top one appeared 4,943 times in 1 million page views.'};
const JOB=['Reads the SQL','Reads the file’s table of contents','Splits work between copies','Unpacks the data','Counts','Combines, sorts and prints'];
const BUSY=['reading the SQL','reading the table of contents','splitting the work','unpacking data','counting','combining, sorting and printing'];
const MARKS=[['Find the end of the file',61,'ads8'],['Split the SQL into words',12460,'ads8'],['Unpack the data',9782,'ads8'],['Count a whole run at once',9094,'ads8'],['Apply the WHERE',9143,'ads8'],['Search for “google”',11898,'google'],['Sort the answer',2144,'ads8'],['Zstandard support, unused here',3680,'ads8']];
const WHY={61:'Near the start of the check that this really is a Parquet file. Its marker and table-of-contents size are in the last 8 bytes.',12460:'The start of the code that cuts your SQL text into words, numbers and symbols.',9782:'Part of the main Snappy loop. It reads the next command: either “here are new bytes” or “repeat earlier ones”.',9094:'x5 is the running tally and x15 is the length of the run. One addition covers the whole run.',9143:'Loads one condition from the WHERE. This runs once per distinct value, not once per row.',11898:'Part of the text search that looks for “google” in each URL.',2144:'The way into the sort that puts the rows in order.',3680:'Part of the Zstandard decompressor. These files use Snappy, so it never runs here.'};
const C={bg:[25,19,34],base:[58,48,76],pink:[244,169,184],hot:[255,244,246],amber:[255,201,143],tint:[116,64,95]};
// map layout: generalized Hilbert curve, after github.com/jakubcerveny/gilbert
const pos=[];
(function g(x,y,ax,ay,bx,by){const s=Math.sign,w=Math.abs(ax+ay),h=Math.abs(bx+by),dax=s(ax),day=s(ay),dbx=s(bx),dby=s(by),f=v=>Math.floor(v/2);
 if(h===1){for(let i=0;i<w;i++){pos.push([x,y]);x+=dax;y+=day}return}
 if(w===1){for(let i=0;i<h;i++){pos.push([x,y]);x+=dbx;y+=dby}return}
 let ax2=f(ax),ay2=f(ay),bx2=f(bx),by2=f(by);const w2=Math.abs(ax2+ay2),h2=Math.abs(bx2+by2);
 if(2*w>3*h){if(w2%2&&w>2){ax2+=dax;ay2+=day}g(x,y,ax2,ay2,bx,by);g(x+ax2,y+ay2,ax-ax2,ay-ay2,bx,by)}
 else{if(h2%2&&h>2){bx2+=dbx;by2+=dby}g(x,y,bx2,by2,ax2,ay2);g(x+bx2,y+by2,ax,ay,bx-bx2,by-by2);g(x+(ax-dax)+(bx2-dbx),y+(ay-day)+(by2-dby),-bx2,-by2,-(ax-ax2),-(ay-ay2))}
})(0,0,W,0,0,H);
const at=new Int32Array(W*H).fill(-1);pos.slice(0,N).forEach(([x,y],k)=>at[y*W+x]=k);
let D,B,q='ads8',sel=9094,hover=-1,bin=-1,playing=false,last=0,acc=0;const act=new Float32Array(N);
const cv=$('c'),cx=cv.getContext('2d');let S=6;
const mix=(a,b,t)=>`rgb(${a.map((v,i)=>Math.round(v+(b[i]-v)*t)).join()})`;
const ramp=Array.from({length:65},(_,i)=>{const v=i/64;return v<.55?mix(C.base,C.pink,v/.55):mix(C.pink,C.hot,(v-.55)/.45)});
function draw(){
 if(!D)return;cx.fillStyle=mix(C.bg,C.bg,0);cx.fillRect(0,0,cv.width,cv.height);
 const R=D.runs[q],mx=D.max[q],g=S>8?2:1,ds=S-g,shown=hover>=0?hover:sel,job=D.cat[shown],diff=$('diff').checked&&q!=='ads8',whole=bin<0;
 for(let k=0;k<N;k++){const [x,y]=pos[k];let v=whole?(R[k]?.18+.82*Math.pow(R[k]/mx,.2):0):act[k];
  cx.fillStyle=v>.03?(diff&&!D.runs.ads8[k]?mix(C.base,C.amber,Math.min(1,v+.35)):ramp[Math.min(64,Math.round(v*64))]):mix(C.bg,job>=0&&D.cat[k]===job?C.tint:C.base,job>=0&&D.cat[k]===job?.85:R[k]?.85:.55);
  cx.fillRect(x*S,y*S,ds,ds)}
 const ring=(k,c,r)=>{const [x,y]=pos[k];cx.strokeStyle=c;cx.lineWidth=Math.max(2,S/4);cx.beginPath();cx.arc((x+.5)*S-g/2,(y+.5)*S-g/2,S*r,0,7);cx.stroke()};
 const j=D.jump[shown];
 if(j!==undefined){const [a,b]=pos[shown],[c,d]=pos[j];cx.strokeStyle='#ffc98f';cx.lineWidth=Math.max(1.5,S/6);cx.setLineDash([S,S*.8]);cx.beginPath();cx.moveTo((a+.5)*S,(b+.5)*S);cx.lineTo((c+.5)*S,(d+.5)*S);cx.stroke();cx.setLineDash([]);ring(j,'#ffc98f',.9)}
 ring(shown,'#fff',1.35)}
function size(){const w=cv.clientWidth*Math.min(3,devicePixelRatio||1);S=Math.max(2,Math.floor(w/W));cv.width=W*S;cv.height=H*S;draw()}
// ---- plain English
const CC={eq:'they were equal',ne:'they were different',lo:'the first was smaller',hs:'the first was at least as big',hi:'the first was bigger',ls:'the first was no bigger',lt:'the first was smaller',ge:'the first was at least as big',gt:'the first was bigger',le:'the first was no bigger',mi:'the result was negative',pl:'the result wasn’t negative',vs:'it overflowed',vc:'it didn’t overflow'};
const val=s=>s===undefined?'':/^[wx]zr$/.test(s)?'0':s[0]==='#'?String(Number(s.slice(1).replace(/^-0x/,'0x'))*(s[1]==='-'?(s.includes('0x')?-1:1):1)):s;
function plain(k){const s=D.dis[k];if(!s)return k<44?'File header, not an instruction':'Data, not an instruction';
 const [m,...r]=s.split(' '),o=[];let d=0,t='';for(const c of r.join(' ')){if(c==='['||c==='{')d++;if(c===']'||c==='}')d--;if(c===','&&!d){o.push(t.trim());t=''}else t+=c}if(t)o.push(t.trim());
 const a=val(o[0]),b=val(o[1]),c=val(o[2])+(o[3]&&/^(lsl|lsr|asr|uxt|sxt)/.test(o[3])?' (shifted)':''),vec=/^v|^q|^d|^s\d/.test(o[0]||''),j=D.jump[k];
 const op={add:'+',adds:'+',sub:'−',subs:'−',mul:'×',udiv:'÷',sdiv:'÷',and:'AND',ands:'AND',orr:'OR',eor:'XOR'};
 if(j===undefined&&/^(b|bl|b\..*|cbn?z|tbn?z)$/.test(m))return'Data, not an instruction';if(m==='nop')return'Do nothing';if(m==='udf')return'Padding or data, not a real step';
 if(m==='svc')return'Ask Linux to do something';if(m==='ret')return'Go back to where this was called from';
 if(m==='bl')return`Call the routine at ${fmt(j)}, then come back`;if(m==='b')return`Jump to ${fmt(j)}`;
 if(m.startsWith('b.'))return`Jump to ${fmt(j)} if ${CC[m.slice(2)]||'the condition holds'}`;
 if(m==='cbz')return`If ${a} is 0, jump to ${fmt(j)}`;if(m==='cbnz')return`If ${a} isn’t 0, jump to ${fmt(j)}`;
 if(m==='tbz'||m==='tbnz')return`If bit ${b} of ${a} is ${m==='tbz'?0:1}, jump to ${fmt(j)}`;
 if(m==='cmp'||m==='cmn')return`Compare ${a} with ${b}`;if(m==='tst')return`Check some bits of ${a}`;if(m==='ccmp')return'Compare again, if the last check passed';
 if(op[m]&&!vec)return a===b?({'+':`Add ${c} to ${a}`,'−':`Subtract ${c} from ${a}`}[op[m]]||`Set ${a} to ${a} ${op[m]} ${c}`):`Set ${a} to ${b} ${op[m]} ${c}`;
 if(/^(mov|movz)$/.test(m)&&!vec)return`Set ${a} to ${b}`;if(m==='movk')return`Fill in part of the number in ${a}`;if(m==='adr'||m==='adrp')return`Point ${a} at a place in the program`;
 if(m==='neg')return`Set ${a} to minus ${b}`;if(m==='lsl')return`Shift ${b} left by ${c} bits, into ${a}`;if(m==='lsr'||m==='asr')return`Shift ${b} right by ${c} bits, into ${a}`;
 if(/^(csel|csinc|cinc|cset|csetm|cneg|cinv|csneg)$/.test(m))return`Set ${a} one of two ways, depending on the last check`;
 if(/^(ldxr|ldaxr|ldar)/.test(m))return`Read a value shared between copies into ${a}`;if(/^(stxr|stlxr|stlr)/.test(m))return'Write a value shared between copies';
 if(/^(ldp|ldnp)/.test(m))return`Read two values from memory into ${a} and ${b}`;if(/^(stp|stnp)/.test(m))return'Write two values to memory';
 if(/^ld(u)?r/.test(m))return`Read ${/b$/.test(m)?'one byte ':/h$/.test(m)?'two bytes ':''}from memory into ${a}`;if(/^st(u)?r/.test(m))return`Write ${/b$/.test(m)?'one byte of ':/h$/.test(m)?'two bytes of ':''}${a} to memory`;
 if(m==='prfm')return'Ask for memory early, before it’s needed';if(/^crc32/.test(m))return'Mix a value into a hash';if(m==='clz')return`Count the leading zero bits of ${b}`;
 if(/^(ubfx|ubfiz|bfxil|bfi|sbfx)/.test(m))return`Copy a few bits of ${b} into ${a}`;
 if(/^(uaddlp|uadalp|sadalp|addv|addp)/.test(m))return'Add up neighbouring values, several at once';
 if(/^cm/.test(m)&&vec)return'Compare several values at once';if(m==='dup')return`Copy one value into every lane of ${a}`;
 if(vec)return'Work on several values at once';return'A less common instruction'}
function panel(){const k=hover>=0?hover:sel;
 $('where').textContent=k<44?`Slot ${fmt(k)} of 14,252`:`Slot ${fmt(k)} of 14,252 · byte ${fmt(k*4)} of the file`;
 $('plain').textContent=plain(k);$('why').textContent=WHY[k]||'';$('why').hidden=!WHY[k];const h=D.words.slice(k*8,k*8+8).match(/../g).join(' ');$('asm').textContent=(D.dis[k]?D.dis[k]+'  ·  ':'')+h;
 const j=D.jump[k];$('jumpp').hidden=j===undefined;$('jump').textContent=j===undefined?'':`Go to ${fmt(j)}: ${plain(j)}`;
 $('job').textContent=D.cat[k]>=0?JOB[D.cat[k]]:'Not labelled. The ads question barely used it, or not at all.';
 const n=D.note[k],own=/->|→/.test(D.own[k]||'')?'':D.own[k];$('nb').hidden=n<0&&!own;$('note').textContent=[n>=0?D.notes[n].replace(/^s?\d+[.:]?\s+(?=\S)/,''):'',own&&`This line: ${own}`].filter(Boolean).join(' · ');
 const l=D.line[k];$('src').href=`https://github.com/kamikaz1k/zeroduck/blob/c0fc898a02908521d7192c816a925151b4854753/engine/sql/${l<0?'frontend':'reader'}.hex#L${Math.abs(l)}`;
 $('runs').replaceChildren(...Object.keys(Q).map(x=>{const r=document.createElement('tr');if(x===q)r.setAttribute('aria-current','true');for(const s of[Q[x][0],D.runs[x][k]?fmt(D.runs[x][k]):'never']){const d=document.createElement('td');d.textContent=s;r.append(d)}return r}))}
const T=()=>D.traces[q][+$('proc').value];
function level(b){const t=T();let o=t.off;for(let i=0;i<b;i++)o+=t.n[i];return B.subarray(o,o+t.n[b])}
function step(b){for(let k=0;k<N;k++)act[k]*=.62;for(const e of level(b)){const v=[.3,.5,.75,1][e&3];if(act[e>>2]<v)act[e>>2]=v}}
function show(b){bin=b;act.fill(0);if(b>=0)for(let i=Math.max(0,b-5);i<=b;i++)step(i);status();draw()}
function status(){const t=T();if(bin<0){$('when').textContent=`${fmt(D.ran[q])} of 14,252 slots ran, ${fmt(D.sum[q])} instructions in all. This is the whole run.`}
 else{const c=[0,0,0,0,0,0,0];for(const e of level(bin))c[D.cat[e>>2]+1]+=1+(e&3);let m=c.indexOf(Math.max(...c));$('when').textContent=`${fmt(t.at[bin])} of ${fmt(t.total)} instructions in. ${m?'Mostly '+BUSY[m-1]+'.':''}`}
 $('t').value=Math.max(0,bin)}
function stop(){playing=false;$('go').textContent='Play'}
function tick(n){if(!playing)return;acc+=Math.min(500,n-last);last=n;let m=false;while(acc>50){acc-=50;if(bin+1>=T().n.length){stop();break}bin++;step(bin);m=true}if(m){status();draw()}if(playing)requestAnimationFrame(tick)}
$('go').onclick=()=>{if(playing){stop();return}if(bin+1>=T().n.length||bin<0){bin=-1;act.fill(0)}playing=true;$('go').textContent='Pause';acc=51;last=performance.now();requestAnimationFrame(tick)};
$('t').oninput=e=>{stop();show(+e.target.value)};$('proc').onchange=()=>{stop();$('t').max=T().n.length-1;show(-1)};$('diff').onchange=draw;
function save(){history.replaceState(null,'',`#i=${sel}&q=${q}`)}
function pick(x){stop();q=x;document.querySelectorAll('#qs button').forEach(b=>b.setAttribute('aria-pressed',b.dataset.q===x));$('ask').textContent=ASK[x];$('sql').textContent=Q[x][1];$('proc').replaceChildren(...D.traces[x].map((t,i)=>new Option(t.name,i)));$('proc').value=1;$('t').max=T().n.length-1;$('cmp').hidden=x==='ads8';show(-1);panel()}
function choose(k,keep){sel=Math.max(0,Math.min(N-1,k));hover=-1;panel();draw();if(!keep)save()}
const hit=e=>{const r=cv.getBoundingClientRect(),x=Math.floor((e.clientX-r.left)/r.width*W),y=Math.floor((e.clientY-r.top)/r.height*H);return x>=0&&y>=0&&x<W&&y<H?at[y*W+x]:-1};
cv.onpointermove=e=>{if(e.pointerType!=='mouse'||!D)return;const k=hit(e);if(k!==hover){hover=k;panel();draw()}};
cv.onpointerleave=()=>{if(D&&hover>=0){hover=-1;panel();draw()}};cv.onclick=e=>{const k=D?hit(e):-1;if(k>=0)choose(k)};
cv.onkeydown=e=>{const s={ArrowLeft:-1,ArrowRight:1}[e.key];if(s&&D){e.preventDefault();choose(sel+s)}};
$('prev').onclick=()=>choose(sel-1);$('next').onclick=()=>choose(sel+1);$('jump').onclick=()=>{const j=D.jump[sel];if(j!==undefined)choose(j)};
for(const x in Q){const b=document.createElement('button');b.textContent=Q[x][0];b.dataset.q=x;b.onclick=()=>{if(D){pick(x);save()}};$('qs').append(b)}
for(const [n,k,x] of MARKS){const b=document.createElement('button');b.textContent=n;b.onclick=()=>{if(!D)return;if(q!==x)pick(x);choose(k);cv.scrollIntoView({block:'nearest'})};$('marks').append(b)}
function hash(){const m=location.hash.match(/^#i=(\d+)&q=(\w+)$/);if(m&&Q[m[2]]){sel=Math.min(N-1,+m[1]);return m[2]}return q}
Promise.all([fetch('explore.json').then(r=>{if(!r.ok)throw 0;return r.json()}),fetch('traces.bin').then(r=>{if(!r.ok)throw 0;return r.arrayBuffer()})]).then(([d,b])=>{
 D=d;B=new Uint16Array(b);D.max={};D.sum={};D.ran={};for(const x in Q){const r=D.runs[x];D.max[x]=Math.max(...r);D.sum[x]=r.reduce((a,v)=>a+v,0);D.ran[x]=r.filter(v=>v).length}
 $('go').disabled=$('t').disabled=false;pick(hash());size();new ResizeObserver(size).observe(cv);addEventListener('hashchange',()=>{pick(hash());draw()})
}).catch(()=>{$('when').textContent='The recording didn’t load. Refresh to try again.';$('plain').textContent='Nothing to show yet'});
