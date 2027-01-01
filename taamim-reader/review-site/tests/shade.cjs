// Shading button. Run `npx wrangler dev --port 8125` first (see ../README.md), then `node tests/shade.cjs`.
const{chromium}=require(require('child_process').execSync('npm root -g').toString().trim()+'/playwright');
const assert=require('assert');
(async()=>{const b=await chromium.launch(),out=process.env.SHOTS;
for(const[w,h]of[[360,740],[1366,768]]){const g=await(await b.newContext({viewport:{width:w,height:h},deviceScaleFactor:out?2:1})).newPage(),err=[];g.on('pageerror',e=>err.push(e+''));
await g.goto('http://127.0.0.1:8125/');await g.fill('#name','t');await g.click('#begin');await g.waitForTimeout(2000);
const st=()=>g.evaluate(()=>{const r=i=>document.getElementById(i).getBoundingClientRect(),u=r('under'),s=r('sel'),p=r('pic');return{shadow:document.getElementById('sel').style.boxShadow,hidden:document.getElementById('under').hidden,which:document.getElementById('which').textContent,dx:Math.abs(u.x-s.x),dw:Math.abs(u.width-s.width),gap:u.y-p.bottom,wide:document.documentElement.scrollWidth}});
let a=await st();assert(a.hidden&&a.shadow.includes('3000px')&&a.which==='bright');if(out)await g.screenshot({path:`${out}/on-${w}.png`});
await g.click('#shade');for(const z of[0,50,100]){await g.fill('#zoom',z+'');await g.waitForTimeout(400);a=await st();assert(a.shadow==='none'&&!a.hidden&&a.which==='underlined'&&a.dx<2&&a.dw<2&&a.gap>=0&&a.gap<5&&a.wide<=w,JSON.stringify(a));if(out)await g.screenshot({path:`${out}/off-${w}-${z}.png`})}
await g.setViewportSize({width:w+40,height:h});await g.waitForTimeout(300);a=await st();assert(a.dx<2&&a.dw<2&&a.gap<5,'resize '+JSON.stringify(a));
await g.reload();await g.waitForTimeout(2000);a=await st();assert(a.shadow==='none'&&!a.hidden,'kept after reload');
await g.click('#shade');a=await st();assert(a.hidden&&a.shadow.includes('3000px'));assert.deepStrictEqual(err,[]);console.log(w,'ok')}
await b.close()})().catch(e=>{console.error(e);process.exit(1)});
