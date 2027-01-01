// Median times in ms from benchmarks/results/platforms/README.md, section S15.
const TIMES={
  first:{1:[755,1530],4:[486,867],16:[650,1044]},
  warm:{1:[700,1180],4:[363,542],16:[311,459]}
};
const SLOW=4,TASKS=16,$=s=>document.querySelector(s);
const lanes=[...document.querySelectorAll('.race .lane')],still=matchMedia('(prefers-reduced-motion:reduce)');
let mode='first',n=4,raf=0;
function build(){
  const cols={1:1,4:2,16:4}[n];
  for(const lane of lanes){
    const pool=lane.querySelector('.pool');pool.style.setProperty('--cols',cols);
    pool.replaceChildren(...Array.from({length:n},()=>{
      const w=document.createElement('div');w.className='worker';
      for(let t=0;t<TASKS/n;t++)w.append(document.createElement('i'));
      return w;
    }));
  }
}
// The total is measured. The moment each square fills is only a drawing.
function draw(now){
  lanes.forEach((lane,k)=>{
    const total=TIMES[mode][n][k],p=Math.min(1,now/total);
    lane.classList.toggle('done',p===1);
    lane.querySelector('.clock').textContent=Math.round(Math.min(now,total)).toLocaleString('en-US')+' ms';
    lane.querySelectorAll('.worker').forEach((w,i)=>[...w.children].forEach((s,j)=>{
      s.classList.toggle('on',p>=.3+.65*(j+(i+1)/n)/(TASKS/n));
    }));
  });
}
function verdict(){
  const [z,d]=TIMES[mode][n];
  $('#verdict').innerHTML=`<b>${(d/z).toFixed(1)}× faster</b> with ${n} ${mode==='first'?'new':'warm'} worker${n>1?'s':''}.`+
    (n===16&&mode==='first'?' Both engines were slower than with four. All 16 had to start at once on one Mac.':'');
}
function play(){
  cancelAnimationFrame(raf);build();
  const end=Math.max(...TIMES[mode][n]);
  if(still.matches){draw(end);verdict();return}
  $('#verdict').textContent='';
  const t0=performance.now();
  (function tick(t){
    const now=Math.max(0,t-t0)/SLOW;draw(now);
    now<end?raf=requestAnimationFrame(tick):verdict();
  })(t0);
}
document.querySelectorAll('.controls button[data-set]').forEach(b=>b.addEventListener('click',()=>{
  b.parentNode.querySelectorAll('button').forEach(x=>x.setAttribute('aria-pressed',x===b));
  b.dataset.set==='n'?n=+b.dataset.value:mode=b.dataset.value;play();
}));
$('#replay').addEventListener('click',play);
$('#race').hidden=false;build();draw(1e9);verdict();
if(!still.matches)new IntersectionObserver((e,o)=>{if(e[0].isIntersecting){o.disconnect();play()}},{threshold:.6}).observe($('.race'));

// Arithmetic only: 1 PB at 1 GB/s per worker.
const K={share:1,workers:1,start:1};
function span(s){
  const f=(x,u)=>(x<10?+x.toFixed(1):Math.round(x)).toLocaleString('en-US')+' '+u;
  return s<120?f(s,'s'):s<7200?f(s/60,'min'):s<172800?f(s/3600,'hours'):f(s/86400,'days');
}
function calc(){
  const move=1e15*K.share/(K.workers*1e9),total=move+K.start,w=K.start/total;
  $('#total').textContent=span(total);$('#wait').style.width=w*100+'%';
  $('#waitText').textContent='Starting up: '+span(K.start);$('#moveText').textContent='Moving data: '+span(move);
  $('#lesson').textContent=w>.5?'Startup now takes more time than the data does. This is where a small worker pays off.':
    w>.08?'Startup is becoming a real part of the wait. Adding workers can’t shrink it.':
    K.share===1?'Almost all of this is moving data. A faster engine can’t fix that, so read less.':
    K.workers<1e4?'Moving data still takes most of the time. More workers will help.':'Moving data still takes most of the time. Reading less will help.';
}
document.querySelectorAll('.knobs button').forEach(b=>b.addEventListener('click',()=>{
  b.parentNode.querySelectorAll('button').forEach(x=>x.setAttribute('aria-pressed',x===b));K[b.dataset.k]=+b.dataset.value;calc();
}));
$('#calc').hidden=false;calc();

const v=$('#v'),L=[...document.querySelectorAll('.chapters a')],at=a=>+a.hash.slice(3);
function seek(s,go){
  const f=()=>{v.currentTime=s;if(go)v.play().catch(()=>{})};
  v.readyState?f():(v.addEventListener('loadedmetadata',f,{once:true}),v.load());
}
L.forEach(a=>a.addEventListener('click',e=>{
  if(e.metaKey||e.ctrlKey||e.shiftKey)return;
  e.preventDefault();history.replaceState(null,'',a.hash);seek(at(a),true);
  v.scrollIntoView({block:'nearest',behavior:still.matches?'auto':'smooth'});
}));
function mark(){const c=L.filter(a=>at(a)<=v.currentTime+.05).pop();L.forEach(a=>a===c?a.parentNode.setAttribute('aria-current','true'):a.parentNode.removeAttribute('aria-current'))}
v.addEventListener('timeupdate',mark);v.addEventListener('seeked',mark);
function fromHash(){const m=location.hash.match(/^#t=(\d+(?:\.\d+)?)$/);if(m)seek(+m[1]&&+m[1]+1.3,false)} // scenes fade in
addEventListener('hashchange',fromHash);fromHash();
