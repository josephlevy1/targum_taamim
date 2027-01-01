// The note on which letter to pick: what it says for each kind of mark, and that it changes no stored answer. Uses a stand-in server, so nothing is saved anywhere.
// Run: node tests/where.cjs (needs Playwright). SHOT=folder also saves pictures, with the real photos.
let pw;try{pw=require('playwright')}catch(e){pw=require(require('child_process').execSync('npm root -g').toString().trim()+'/playwright')}
const fs=require('fs'),path=require('path'),D=path.join(__dirname,'../public/'),SHOT=process.env.SHOT,BASE='http://127.0.0.1:9/';
const read=f=>fs.readFileSync(D+f,'utf8');let bad=0,n=0;const ok=(name,x,info='')=>{n++;if(!x){bad++;console.log('FAIL',name,info)}};
const KIND={MAHAPAKH:/drift left.*belongs to/,MERKHA:/drift left/,OTHER:/drift left/,QADMA_AZLA:/very end.*last letter.*belongs to/,TELISHA_QETANA:/end of the word.*last letter/,SEGOL:/last letter/,ZARQA:/last letter/,TELISHA_GEDOLA:/start of the word.*first letter/,YETIV:/first letter/};
(async()=>{const b=await pw.chromium.launch();
for(const [name,view] of [['desktop',{width:1366,height:768}],['small desktop',{width:1024,height:600}],['phone',{width:390,height:844}]]){
  const g=await(await b.newContext({viewport:view,deviceScaleFactor:SHOT?2:1})).newPage(),a={},l={};g.on('pageerror',e=>ok('page error',0,e+''));
  await g.route('**/*',r=>{const q=r.request(),u=new URL(q.url());if(u.origin+'/'!==BASE)return SHOT?r.continue():/iiifimage/.test(u.pathname)?r.fulfill({contentType:'image/svg+xml',body:'<svg xmlns="http://www.w3.org/2000/svg" width="9" height="9"/>'}):r.abort();if(u.pathname==='/')return r.fulfill({contentType:'text/html',body:read('index.html')});if(u.pathname==='/words.json')return r.fulfill({contentType:'application/json',body:read('words.json')});if(q.method()==='POST'){const o=q.postDataJSON();Object.assign(a,o.a);Object.assign(l,o.l);return r.fulfill({json:{ok:true}})}return r.fulfill({json:{exists:false}})});
  await g.addInitScript(s=>localStorage.setItem('marks-check-v3',s),JSON.stringify({rid:'r_'+'a'.repeat(20),name:'x',a:{},p:{},l:{},n:{},q:{},plan:['w001','w002'].map(i=>(+i.slice(1)).toString(36)).join('.'),at:'w001'}));await g.goto(BASE);await g.waitForSelector('#word button');
  ok(name+': no note before a mark is chosen',!await g.isVisible('#where'));
  for(const m in KIND){const before=await g.$eval('#word',e=>e.getBoundingClientRect().top-document.getElementById('stage').getBoundingClientRect().top);await g.click(`[data-m=${m}]`);const t=await g.innerText('#where');ok(`${name}: ${m}`,KIND[m].test(t.replace(/\n/g,' ')),t);
    ok(`${name}: letters stay put, ${m}`,Math.abs(await g.$eval('#word',e=>e.getBoundingClientRect().top-document.getElementById('stage').getBoundingClientRect().top)-before)<2);if(SHOT&&(m==='MAHAPAKH'||m==='QADMA_AZLA')){await g.waitForTimeout(2500);await g.screenshot({path:`${SHOT}/${name}-${m}.png`})}}
  if(view.width>=900)ok(name+': buttons still fit',await g.$eval('#next',e=>e.getBoundingClientRect().bottom<=innerHeight));ok(name+': nothing wider than the screen',await g.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
  // a made-up answer: the tests never use a real one
  await g.click('[data-m=PAZER]');await g.click('#word button:nth-child(1)');await g.waitForTimeout(400);ok(name+': stored as before',a.w001==='PAZER'&&l.w001==='0',JSON.stringify([a,l]));ok(name+': gone on the next word',!await g.isVisible('#where'));await g.close()}
await b.close();console.log(bad?`${bad} of ${n} checks failed`:`All ${n} checks passed`);process.exit(bad?1:0)})();
