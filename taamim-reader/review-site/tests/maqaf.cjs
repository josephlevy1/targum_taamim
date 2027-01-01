// The maqqaf button, from a click to the downloads. Runs the real Worker with a throwaway local database, so nothing is saved anywhere.
// Runs from any copy of the repo, after npm install: node tests/maqaf.cjs [folder for screenshots]. Needs Playwright.
const cp=require('child_process'),fs=require('fs'),os=require('os'),path=require('path');
const pw=()=>{try{return require('playwright')}catch(e){return require(cp.execSync('npm root -g').toString().trim()+'/playwright')}};
const{chromium}=pw(),ROOT=path.join(__dirname,'..'),SHOT=process.argv[2],U='http://127.0.0.1:8127',env={...process.env,CI:'1',WRANGLER_SEND_METRICS:'false'},DB=fs.mkdtempSync(path.join(os.tmpdir(),'maqaf-'));
const sql=(...a)=>cp.execFileSync('npx',['wrangler','d1',...a,'--local','--persist-to',DB],{cwd:ROOT,env,stdio:['ignore','pipe','inherit']});
const A='/a/testadmin12345678/',V='/v/testviewer123456/',B='/b/testbackup12345',json=u=>fetch(U+u).then(r=>r.json()),text=u=>fetch(U+u).then(r=>r.text()),post=(id,b)=>fetch(U+'/api/sheet/'+id,{method:'POST',body:JSON.stringify(b)}).then(r=>r.status);
let bad=0,n=0;const ok=(t,x,i='')=>{n++;if(!x){bad++;console.log('FAIL',t,typeof i==='string'?i:JSON.stringify(i))}};
(async()=>{
// A note from before this change must come through the database change as it was.
const M=path.join(ROOT,'migrations'),old=fs.readdirSync(M).filter(f=>f<'0005').sort();
fs.writeFileSync(path.join(DB,'old.sql'),old.map(f=>fs.readFileSync(path.join(M,f),'utf8')).join('\n')+`
CREATE TABLE d1_migrations(id INTEGER PRIMARY KEY AUTOINCREMENT,name TEXT UNIQUE,applied_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP NOT NULL);
INSERT INTO d1_migrations(name) VALUES ${old.map(f=>`('${f}')`).join(',')};
INSERT INTO reviewers VALUES('r_oldoldoldoldoldoldold','Old','r_oldoldoldoldoldoldold','2026-12-31','2026-12-31',NULL);
INSERT INTO answers VALUES('r_oldoldoldoldoldoldold','w001','NONE','2026-12-31',NULL);
INSERT INTO notes VALUES('r_oldoldoldoldoldoldold','w001',1,'kept','2026-12-31');`);
sql('execute','marks-check','--file',path.join(DB,'old.sql'));sql('migrations','apply','marks-check');
const p=cp.spawn('npx',['wrangler','dev','--port','8127','--ip','127.0.0.1','--persist-to',DB,'--var','INVITE:testinvite1234','--var','VIEWER:testviewer123456','--var','ADMIN:testadmin12345678','--var','BACKUP_KEY:testbackup12345'],{cwd:ROOT,env,stdio:'ignore',detached:true});let b;
try{for(let i=0;i<60;i++){await new Promise(r=>setTimeout(r,500));try{await fetch(U+'/robots.txt');break}catch(e){}}
// The server
const O='r_oldoldoldoldoldoldold';let s=await json('/api/sheet/'+O);ok('old answer and note unchanged',s.a.w001==='NONE'&&s.n.w001.f===1&&s.n.w001.c==='kept'&&s.n.w001.m===0,s);
ok('saves a maqqaf',await post(O,{name:'Old',a:{},n:{w001:{f:1,c:'kept',m:1}}})===200&&(await json('/api/sheet/'+O)).n.w001.m===1);
ok('a page opened before the change doesn’t erase it',await post(O,{name:'Old',a:{},n:{w001:{f:0,c:'new'},w002:{f:1,c:''}}})===200);s=await json('/api/sheet/'+O);ok('… and its own change is saved',s.n.w001.m===1&&s.n.w001.c==='new'&&s.n.w001.f===0&&s.n.w002.m===0,s);
ok('takes it away again',await post(O,{name:'Old',a:{},n:{w001:{f:0,c:'new',m:0}}})===200&&(await json('/api/sheet/'+O)).n.w001.m===0);
for(const m of[2,'1',null,true])ok('refuses m='+m,await post(O,{name:'Old',a:{},n:{w001:{f:0,c:'',m}}})===400);
// The page
b=await chromium.launch();const open=async(w,h,u='/')=>{const g=await(await b.newContext({viewport:{width:w,height:h}})).newPage();g.on('pageerror',e=>ok('page error',0,e+''));await g.route(/^https:/,r=>r.abort());await g.goto(U+u);return g};
const g=await open(1366,768);await g.fill('#name','Tester');await g.click('#begin');await g.waitForSelector('#word button');
const L=()=>g.evaluate(()=>JSON.parse(localStorage['marks-check-v3'])),on=()=>g.getAttribute('#maqaf','aria-pressed'),hint=()=>g.innerText('#hint'),wait=()=>g.waitForTimeout(450),id=async()=>(await L()).at,saved=async()=>{await g.waitForFunction(()=>document.getElementById('save').textContent==='Saved');return json('/api/sheet/'+(await L()).rid)};
const w1=await id();await g.click('#maqaf');ok('pressed, still on the word',await on()==='true'&&await id()===w1&&/Maqqaf noted/.test(await hint()),await hint());ok('a maqqaf alone is no answer',/^0 of/.test(await g.innerText('#count')));
if(SHOT)await g.screenshot({path:SHOT+'/maqaf.png'});
await g.click('#none');await wait();const w2=await id();ok('“No mark” moves on, button is clear',w2!==w1&&await on()==='false');s=await saved();ok('both saved',s.a[w1]==='NONE'&&s.n[w1].m===1,s);
await g.keyboard.press('-');ok('- key',await on()==='true');await g.keyboard.press('-');ok('- again takes it away',await on()==='false');await g.keyboard.press('-');
await g.click('[data-m=MUNAH]');ok('mark and maqqaf together',await on()==='true');await g.locator('#word button').first().click();await wait();s=await saved();ok('mark, letter and maqqaf saved',s.a[w2]==='MUNAH'&&s.l[w2]==='0'&&s.n[w2].m===1,s);
await g.click('#prev');ok('comes back with it',await on()==='true'&&/with a maqqaf after it/.test(await hint()),await hint());await g.click('#maqaf');s=await saved();ok('taking it away leaves the answer',s.a[w2]==='MUNAH'&&s.l[w2]==='0'&&s.n[w2].m===0&&await id()===w2,s);await g.click('#next');
const w3=await id();await g.keyboard.press('/');
for(const q of['maqaf','makaf','maqqaf','maqqef','מקף','hyphen']){await g.fill('#q',q);ok('finds '+q,/^Maqqaf/.test(await g.innerText('#sug [role=option] b').catch(()=>'')))}
await g.keyboard.press('Enter');ok('typed: on, and ready for the mark',await on()==='true'&&await id()===w3&&await g.evaluate(()=>document.activeElement.id)==='q');
await g.keyboard.type('maqaf');await g.keyboard.press('Enter');ok('typing it twice keeps it',await on()==='true');await g.keyboard.press('-');ok('- in the empty box',await on()==='false'&&await g.inputValue('#q')==='');await g.keyboard.press('-');
await g.keyboard.type('no mark');await g.keyboard.press('Enter');await wait();s=await saved();ok('typed no mark with maqqaf',s.a[w3]==='NONE'&&s.n[w3].m===1,s);
await g.reload();await g.waitForSelector('#word button');ok('kept after a reload',(await L()).n[w1].m===1);
// The results, the view-only page, the downloads and the backup
const r=await json(V+'api/review'),R=r.reviewers.findIndex(x=>x.name==='Tester');ok('view-only data',r.notes.some(x=>x[0]===R&&x[1]===w1&&x[5]===1&&x[2]===0&&x[3]===''),r.notes);
const J=(await text(A+'answers.jsonl')).trim().split('\n').map(JSON.parse).filter(x=>x.name==='Tester');ok('answers.jsonl',J.length===3&&J.find(x=>x.word===w1).maqaf===1&&J.find(x=>x.word===w2).maqaf===0,J);
const c=(await json(B)).reviewers.find(x=>x.name==='Tester');ok('backup',JSON.parse(c.notes).some(x=>x[0]===w1&&x[4]===1),c);
const v=await open(1100,800,V);await v.waitForSelector('#list strong');ok('view-only page',(await v.$$eval('#list p',l=>l.filter(x=>x.textContent==='Maqqaf after this word').length))===2);ok('table column',/Tester\s+3\s+0\s+0\s+2/.test(await v.innerText('#who')),await v.innerText('#who'));
for(const[w,h]of[[375,667],[1024,600]]){const x=await open(w,h);await x.fill('#name','x');await x.click('#begin');await x.waitForSelector('#word button');const wide=await x.evaluate(()=>document.documentElement.scrollWidth-innerWidth);ok('fits '+w,wide<=0,wide+'');if(SHOT){await x.locator('#maqaf').scrollIntoViewIfNeeded();await x.screenshot({path:SHOT+`/maqaf-${w}.png`})}}
}finally{await b?.close();try{process.kill(-p.pid)}catch(e){}fs.rmSync(DB,{recursive:true,force:true})}
console.log(bad?`${bad} of ${n} failed`:`all ${n} passed`);process.exitCode=bad?1:0})();
