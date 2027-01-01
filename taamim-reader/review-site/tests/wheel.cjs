// The mouse wheel over the photo: up zooms in, down zooms out. Uses a stand-in server, so nothing is saved anywhere.
// Run: node tests/wheel.cjs (needs Playwright, installed globally or in CI).
let pw;try{pw=require('playwright')}catch(e){pw=require(require('child_process').execSync('npm root -g').toString().trim()+'/playwright')}
const fs=require('fs'),path=require('path'),D=path.join(__dirname,'../public/'),BASE='http://127.0.0.1:9/',read=f=>fs.readFileSync(D+f,'utf8');
let bad=0,n=0;const ok=(name,x,info='')=>{n++;if(!x){bad++;console.log('FAIL',name,info)}};
(async()=>{const b=await pw.chromium.launch();
for(const [at,view] of [['desktop',{width:1366,height:700}],['narrow',{width:700,height:600}]]){
  const g=await(await b.newContext({viewport:view})).newPage();g.on('pageerror',e=>ok('page error',0,e+''));
  await g.route('**/*',r=>{const u=new URL(r.request().url());if(u.origin+'/'!==BASE)return /iiifimage/.test(u.pathname)?r.fulfill({contentType:'image/svg+xml',body:'<svg xmlns="http://www.w3.org/2000/svg" width="9" height="9"/>'}):r.abort();if(u.pathname==='/')return r.fulfill({contentType:'text/html',body:read('index.html')});if(u.pathname==='/words.json')return r.fulfill({contentType:'application/json',body:read('words.json')});return r.fulfill({json:{exists:false,ok:true}})});
  await g.goto(BASE);await g.fill('#name','x');await g.click('#begin');await g.waitForSelector('#word button');
  const z=()=>g.$eval('#zoom',e=>+e.value),width=()=>g.$eval('#img',e=>parseFloat(e.style.width)),turn=async y=>{await g.mouse.wheel(0,y);await g.waitForTimeout(100)};
  await g.hover('#pic');const full=await width();
  await turn(100);ok(at+' down zooms out',await z()===20&&await width()<full,await z());
  await turn(-100);ok(at+' up zooms in',await z()===0&&Math.abs(await width()-full)<.01,await z());
  await turn(-100);ok(at+' stops at the word',await z()===0,await z());
  for(let i=0;i<8;i++)await turn(100);ok(at+' stops at the widest',await z()===100,await z());
  await turn(-100);ok(at+' comes back from the end at once',await z()===80,await z());
  ok(at+' page stays put',await g.evaluate(()=>scrollY)===0);
  for(let i=0;i<10;i++)await turn(-2);ok(at+' small trackpad steps add up',await z()===76,await z());
  await g.keyboard.down('Control');await turn(-10);await g.keyboard.up('Control');ok(at+' pinch out zooms in',await z()===66,await z());
  await g.close()}
await b.close();console.log(bad?`${bad} of ${n} checks failed`:`All ${n} checks passed`);process.exit(bad?1:0)})();
