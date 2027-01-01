// Words whose letters were corrected to the scribe's: what is shown, and that stored letter places don't move. Uses a stand-in server, so nothing is saved anywhere.
// Run: node tests/letters.cjs (needs Playwright, installed globally or in CI). SHOT=folder also saves pictures, with the real photos.
let pw;try{pw=require('playwright')}catch(e){pw=require(require('child_process').execSync('npm root -g').toString().trim()+'/playwright')}
const fs=require('fs'),path=require('path'),D=path.join(__dirname,'../public/'),SHOT=process.env.SHOT,BASE='http://127.0.0.1:9/';
const read=f=>fs.readFileSync(D+f,'utf8'),WORDS=JSON.parse(read('words.json')).words,X=Object.fromEntries(WORDS.map(w=>[w.id,w]));
let bad=0,n=0;const ok=(name,x,info='')=>{n++;if(!x){bad++;console.log('FAIL',name,info)}};
for(const w of WORDS){const m=[...(w.m||w.t)],i=w.i||m.map((_,k)=>k);
  if(w.m)ok('places '+w.id,i.length===m.length&&new Set(i).size===m.length&&i.every((x,k)=>x>=w.t.length||[...w.t][x]===m[k]),JSON.stringify(w));
  if(w.ab)ok('shortened '+w.id,(w.m||w.t).startsWith(w.ab)&&w.ab.length<m.length,JSON.stringify(w))}
ok('no Yaʻaqov with a vav',!WORDS.some(w=>/יעקוב/.test(w.m||w.t)));
const code=i=>(+i.slice(1)).toString(36);
(async()=>{const b=await pw.chromium.launch();
const open=async(ids,S={},view={width:1366,height:800})=>{const g=await(await b.newContext({viewport:view,deviceScaleFactor:SHOT?2:1})).newPage();g.a={};g.l={};g.on('pageerror',e=>ok('page error',0,e+''));
  await g.route('**/*',r=>{const q=r.request(),u=new URL(q.url());if(u.origin+'/'!==BASE)return SHOT?r.continue():/iiifimage/.test(u.pathname)?r.fulfill({contentType:'image/svg+xml',body:'<svg xmlns="http://www.w3.org/2000/svg" width="9" height="9"/>'}):r.abort();if(u.pathname==='/')return r.fulfill({contentType:'text/html',body:read('index.html')});if(u.pathname==='/words.json')return r.fulfill({contentType:'application/json',body:read('words.json')});if(q.method()==='POST'){const o=q.postDataJSON();Object.assign(g.a,o.a);Object.assign(g.l,o.l);return r.fulfill({json:{ok:true}})}return r.fulfill({json:{exists:false}})});
  await g.addInitScript(s=>localStorage.setItem('marks-check-v3',s),JSON.stringify({rid:'r_'+'a'.repeat(20),name:'x',a:{},p:{},l:{},n:{},q:{},plan:ids.map(code).join('.'),at:ids[0],...S}));await g.goto(BASE);await g.waitForSelector('#word button');return g};
const shown=g=>g.$$eval('#word button',l=>l.map(x=>x.firstChild.textContent).join('')),wait=g=>g.waitForTimeout(350);
{const g=await open(['w049','w054','w001']);
  ok('ḥaser',await shown(g)==='ליעקב',await shown(g));ok('note',/shortened this word to ליע׳/.test(await g.innerText('#abbr')),await g.innerText('#abbr'));if(SHOT){await g.waitForTimeout(2500);await g.screenshot({path:SHOT+'/short.png'})}
  await g.click('[data-m=TIPEHA]');await g.click('#word button:nth-child(5)');await wait(g);ok('last letter keeps place 5',g.a.w049==='TIPEHA'&&g.l.w049==='5',JSON.stringify([g.a,g.l]));
  ok('three yods',await shown(g)==='ייי',await shown(g));ok('no note',!await g.isVisible('#abbr'));if(SHOT){await g.waitForTimeout(2500);await g.screenshot({path:SHOT+'/yods.png'})}
  await g.click('[data-m=MUNAH]');await g.keyboard.press('3');await wait(g);ok('third yod is place 2',g.l.w054==='2',JSON.stringify(g.l));
  ok('other words as before',await shown(g)===X.w001.t,await shown(g));await g.close()}
{const g=await open(['w049','w001']);await g.keyboard.press('1');await g.keyboard.press('5');await wait(g);ok('key 5 is the fifth letter shown',g.l.w049==='5',JSON.stringify(g.l));await g.close()}
{const g=await open(['w049','w187'],{a:{w049:'TIPEHA',w187:'TIPEHA'},l:{w049:'4',w187:'4'},exists:true});
  ok('old answer on the vav is kept',/on ו\.$/.test(await g.innerText('#hint')),await g.innerText('#hint'));await g.click('#next');ok('old answer on ב',/on ב\.$/.test(await g.innerText('#hint'))&&await g.$$eval('#word button',l=>l.findIndex(x=>x.getAttribute('aria-pressed')==='true'))===3,await g.innerText('#hint'));
  const s=await g.evaluate(()=>JSON.parse(localStorage.getItem('marks-check-v3')).l);ok('stored places untouched',s.w049==='4'&&s.w187==='4',JSON.stringify(s));await g.close()}
{const g=await(await b.newContext()).newPage();g.on('pageerror',e=>ok('page error',0,e+''));const t='2026-12-31T20:00:00Z';
  await g.route('**/*',r=>{const u=new URL(r.request().url());if(u.origin+'/'!==BASE)return r.abort();if(u.pathname==='/')return r.fulfill({contentType:'text/html',body:read('review.html')});if(u.pathname==='/words.json')return r.fulfill({contentType:'application/json',body:read('words.json')});return r.fulfill({json:{reviewers:[{name:'x',first:t}],answers:[[0,'w049','TIPEHA','4',t],[0,'w415','TIPEHA','5',t],[0,'w001','TIPEHA','1',t]],notes:[]}})});
  await g.goto(BASE);await g.waitForSelector('#list div');const s=await g.innerText('#list');ok('answers page: vav kept',/on ו \(not in the manuscript\)/.test(s),s);ok('answers page: fifth letter',/on ב \(letter 5\)/.test(s),s);ok('answers page: others as before',/on א \(letter 2\)/.test(s),s);ok('answers page: shortened',/Shortened to ליע׳/.test(s),s)}
await b.close();console.log(bad?`${bad} of ${n} checks failed`:`All ${n} checks passed`);process.exit(bad?1:0)})();
