const{chromium}=require('/'+require('child_process').execSync('npm root -g').toString().trim().slice(1)+'/playwright');const cp=require('child_process'),fs=require('fs');
const W='/home/user/marks-cloud',D='/tmp/md',env={...process.env,CI:'1',WRANGLER_SEND_METRICS:'false'};fs.rmSync(D,{recursive:true,force:true});fs.rmSync('/tmp/bk',{recursive:true,force:true});
const wr=(...a)=>cp.execFileSync('npx',['wrangler',...a],{cwd:W,env,stdio:['ignore','pipe','pipe']}).toString();
const sql=c=>wr('d1','execute','marks-check','--local','--persist-to',D,'--command',c);
const later=['0003_letters.sql','0004_notes.sql','0005_maqaf.sql'];
const U='http://127.0.0.1:8125';const post=(id,b)=>fetch(U+'/api/sheet/'+id,{method:'POST',body:JSON.stringify(b)}).then(r=>r.status),get=id=>fetch(U+'/api/sheet/'+id).then(r=>r.json());
(async()=>{for(const x of later)fs.renameSync(W+'/migrations/'+x,'/tmp/'+x);try{wr('d1','migrations','apply','marks-check','--local','--persist-to',D)}finally{for(const x of later)fs.renameSync('/tmp/'+x,W+'/migrations/'+x)}
const P='r_plannedplannedplanned',L='r_legacylegacylegacy00';const plan=[...Array(1000)].map((_,i)=>(((i*7)%1000)+1).toString(36)).join('.');
sql(`INSERT INTO reviewers VALUES('${P}','Old Planned','${P}','2026','2026','${plan}'),('${L}','Old Legacy','${L}','2026','2026',NULL);INSERT INTO answers VALUES('${P}','w001','MERKHA','2026'),('${P}','w008','NONE','2026'),('${L}','w001','TIPEHA+MUNAH','2026');`);
wr('d1','migrations','apply','marks-check','--local','--persist-to',D);
fs.writeFileSync(W+'/.dev.vars','INVITE=testinvite1234\nADMIN=testadmin12345678\nBACKUP_KEY=testbackup12345\n');
const p=cp.spawn('npx',['wrangler','dev','--port','8125','--ip','127.0.0.1','--persist-to',D],{cwd:W,env,stdio:'ignore',detached:true});
try{for(let i=0;i<40;i++){await new Promise(r=>setTimeout(r,500));try{await fetch(U+'/robots.txt');break}catch(e){}}
const X='r_'+'z'.repeat(20);
console.log('old client post',await post(X,{name:'x',a:{w001:'MERKHA',w002:'NONE'}}),'new',await post(X,{name:'x',a:{w003:'MERKHA_ONLY',w004:'SHALSHELET',w005:'QARNEY_PARA+MERKHA_KEFULA',w2130:'METEG+PASHTA'},l:{w003:'2',w2130:'1+?'}}),'bad',await Promise.all([{a:{w001:'NONE'},l:{w001:'1'}},{a:{w001:'MUNAH'},l:{w001:'1+2'}},{a:{w001:'MUNAH'},l:{w002:'1'}},{a:{w001:'MUNAH'},l:{w001:'x'}},{a:{w2131:'MUNAH'}},{a:{w001:'MUNAH'},l:[]}].map(b=>post(X,{name:'x',...b}))),JSON.stringify(await get(X)));
await post(X,{name:'x',a:{w003:'MUNAH'}});console.log('old client overwrites -> letters cleared',JSON.stringify((await get(X)).l));
const b=await chromium.launch({executablePath:'/usr/bin/google-chrome'});const err=[];
const who=async(w,h,hash='')=>{const g=await(await b.newContext({viewport:{width:w,height:h}})).newPage();g.on('pageerror',e=>err.push(e+''));await g.route('https://fonts.g*/**',r=>r.abort());await g.goto(U+'/'+hash);await g.waitForTimeout(900);return g};
const T=(g,s)=>g.innerText(s),wait=(g,n)=>g.waitForTimeout(n);
const oldW=(await who(400,800,'#'+P));console.log('planned:',await T(oldW,'#count'),'| order kept',await oldW.evaluate(`(()=>{const s=JSON.parse(localStorage['marks-check-v3']);return s.plan.split('.').length+' '+s.plan.slice(0,12)})()`));
await oldW.click('#prev');console.log(' old merkha shows:',await T(oldW,'#hint'),'|',await T(oldW,'#ref'));
const leg=await who(400,800,'#'+L);console.log('legacy:',await T(leg,'#count'),await T(leg,'#ref'));
const g=await who(1280,650);await g.screenshot({path:'d0.png'});await g.fill('#name','New');await g.keyboard.press('Enter');await wait(g,2500);
const fits=()=>g.evaluate(()=>({page:document.documentElement.scrollHeight<=innerHeight,main:document.querySelector('main').scrollHeight-document.querySelector('main').clientHeight,navBottom:Math.round(document.getElementById('nav').getBoundingClientRect().bottom),lastBtn:Math.round(document.querySelector('#next').getBoundingClientRect().bottom),h:innerHeight}));
console.log('fit',JSON.stringify(await fits()));await g.screenshot({path:'d1.png'});
const w1=await T(g,'#ref');await g.keyboard.press('3');await wait(g,300);console.log('ask:',await T(g,'#ask'),'same word',w1===await T(g,'#ref'));await g.screenshot({path:'d2.png'});await g.keyboard.press('2');await wait(g,900);console.log('moved on',w1!==await T(g,'#ref'),await T(g,'#count'),await T(g,'#save'));
await g.keyboard.press('0');await wait(g,400);await g.check('#two');await g.click('[data-m=QADMA_AZLA]');await g.locator('#word button').first().click();await wait(g,300);console.log('second:',await T(g,'#ask'));await g.click('[data-m=METEG]');await g.click('#unsure');await wait(g,900);
const S=JSON.parse(await g.evaluate(()=>localStorage['marks-check-v3']));console.log('local',JSON.stringify([S.a,S.l,S.p]),'server',JSON.stringify(await get(S.rid)).replace(/"plan":"[^"]*"/,m=>'plan:'+m.length));
const ids=S.plan.split('.').map(x=>parseInt(x,36));console.log('plan n',ids.length,new Set(ids).size,'shared in first 20',ids.slice(0,20).filter(x=>x<=10).length,'ms19 in first 200',ids.slice(0,200).filter(x=>x>1000).length,'next',ids.slice(20,32).join());
await g.evaluate(()=>{const z=document.getElementById('zoom');z.value=100;z.dispatchEvent(new Event('input'))});await wait(g,3000);await g.screenshot({path:'d3.png'});
const nineteen=ids.findIndex((x,i)=>x>1000&&i>4);for(let i=5;i<=nineteen+1;i++)0;
await g.reload();await wait(g,1200);console.log('reload',await T(g,'#count'));
for(let i=0;i<40&&!/ebr\.19/.test(await T(g,'#ref'));i++){await g.click('#next')}await wait(g,2500);await g.screenshot({path:'d4.png'});await g.evaluate(()=>{const z=document.getElementById('zoom');z.value=100;z.dispatchEvent(new Event('input'))});await wait(g,3000);await g.screenshot({path:'d5.png'});
const f=await who(390,844);await f.fill('#name','Phone');await f.click('#begin');await wait(f,2500);await f.screenshot({path:'p1.png'});await f.locator('#skip').scrollIntoViewIfNeeded();await wait(f,300);await f.screenshot({path:'p2.png'});console.log('phone photo top after scroll',await f.evaluate(()=>[Math.round(document.getElementById('pic').getBoundingClientRect().top),document.documentElement.scrollWidth]));
const a=await who(1000,900,'a/testadmin12345678/');await a.click('#see');await wait(a,900);console.log((await T(a,'#sum')).slice(0,1200));
await b.close();
fs.mkdirSync('/tmp/bk');fs.copyFileSync(W+'/mini/backup.mjs','/tmp/bk/backup.mjs');fs.writeFileSync('/tmp/bk/key','testbackup12345');console.log(cp.execFileSync('node',['/tmp/bk/backup.mjs'],{env:{...process.env,MARKS_URL:U,NO_PROXY:'127.0.0.1'}}).toString());
console.log('errors',err)}finally{process.kill(-p.pid);fs.rmSync(W+'/.dev.vars',{force:true})}})().catch(e=>{console.error(e);process.exit(1)})
