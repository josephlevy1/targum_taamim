// On phones, the part that stays on screen must be short, and tapping a mark and a letter must save both. Uses a stand-in server, so nothing is saved anywhere.
// Run: node tests/phone.cjs [folder for screenshots]. Needs Playwright.
let pw;try{pw=require('playwright')}catch(e){pw=require(require('child_process').execSync('npm root -g').toString().trim()+'/playwright')}
const fs=require('fs'),path=require('path'),D=path.join(__dirname,'../public/'),SHOT=process.argv[2];
let bad=0,n=0;const ok=(t,x,i='')=>{n++;if(!x){bad++;console.log('FAIL',t,typeof i==='string'?i:JSON.stringify(i))}};
(async()=>{const b=await pw.chromium.launch();await Promise.all([[375,667,52],[390,844,45],[320,568,66]].map(async([w,h,most])=>{
  const c=await b.newContext({viewport:{width:w,height:h},hasTouch:true,isMobile:true}),g=await c.newPage(),a={},l={};g.on('pageerror',e=>ok('page error',0,e+''));
  await g.route('**/*',r=>{const q=r.request(),u=new URL(q.url());if(u.host!=='127.0.0.1:9')return r.abort();if(u.pathname==='/')return r.fulfill({contentType:'text/html',body:fs.readFileSync(D+'index.html')});if(u.pathname==='/words.json')return r.fulfill({contentType:'application/json',body:fs.readFileSync(D+'words.json')});
    if(q.method()==='POST'){const o=q.postDataJSON();Object.assign(a,o.a);Object.assign(l,o.l);return r.fulfill({json:{ok:true}})}return r.fulfill({json:{exists:false}})});
  // The page's fonts are not loaded here, so heights differ by a few pixels from the live page.
  // w049 is a shortened word, and this mark has the longest note: the tallest case. The mark is picked for that alone; it says nothing about what is on the word.
  await g.addInitScript(()=>{if(!localStorage.getItem('marks-check-v3')){const r='r_testtesttesttesttest';localStorage.setItem('marks-check-v3',JSON.stringify({rid:r,name:'x',a:{},p:{},at:'w049',plan:'1.2.3',seed:r}))}});
  await g.goto('http://127.0.0.1:9/');await g.waitForSelector('[data-m=QADMA_AZLA]');
  const size=async t=>{const m=await g.evaluate(()=>{const box=e=>document.querySelector(e).getBoundingClientRect(),z=[...document.querySelectorAll('.zoom span,.zoom input,.zoom button')].filter(e=>e.offsetParent).map(e=>e.getBoundingClientRect());
      return{pct:box('#stage').height/innerHeight*100,x:document.documentElement.scrollWidth-innerWidth,hit:z.some((r,i)=>i&&r.left<z[i-1].right-1),cut:[...document.querySelectorAll('.zoom button,.row button,.grid button')].filter(e=>e.offsetParent&&e.scrollWidth>e.clientWidth+1).map(e=>e.textContent)}});
    ok(`${w} ${t} height`,m.pct<=most,m);ok(`${w} ${t} sideways`,m.x<=0,m);ok(`${w} ${t} zoom row`,!m.hit,m);ok(`${w} ${t} button text fits`,!m.cut.length,m.cut);if(SHOT)await g.screenshot({path:path.join(SHOT,`phone-${w}-${t}.png`)})};
  await size('start');ok(w+' photo credit',/Biblioteca/.test(await g.innerText('#ref')));await g.tap('[data-m=QADMA_AZLA]');await g.waitForTimeout(150);await size('asking');ok(w+' no letter box',!await g.isVisible('#lfind'));ok(w+' note shows',await g.isVisible('#where'));
  await g.tap('#word button >> nth=1');await g.waitForTimeout(400);ok(w+' saved',a.w049==='QADMA_AZLA'&&l.w049==='1',[a,l]);ok(w+' moved on',/^1 of/.test(await g.innerText('#count')));ok(w+' photo credit is back',await g.isVisible('#ref'))}));
await b.close();console.log(bad?`${bad} of ${n} failed`:`All ${n} checks passed`);process.exit(bad?1:0)})()
