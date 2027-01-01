// Marks check on Cloudflare: open to anyone at /, private results link, no accounts, answers in D1. Word photos load from the Vatican Library's own server.
const MARKS='TIPEHA MERKHA MUNAH ETNACHTA ZAQEF_QATAN PASHTA QADMA MAHAPAKH REVIA TEVIR DARGA GERESH GERSHAYIM ZAQEF_GADOL YETIV TELISHA_QETANA TELISHA_GEDOLA SEGOL ZARQA PAZER OTHER MERKHA_ONLY METEG SHALSHELET MERKHA_KEFULA QARNEY_PARA QADMA_AZLA'.split(' ');
const RID=/^r_[a-z0-9]{16,40}$/,WORDS=2130,MAX_REVIEWERS=10000;
const okWord=i=>/^w\d{3,4}$/.test(i)&&+i.slice(1)>=1&&+i.slice(1)<=WORDS&&i==='w'+String(+i.slice(1)).padStart(3,'0');
const okValue=v=>{if(v===null)return true;if(typeof v!=='string'||v.length>50)return false;const b=v.replace(/\*$/,'');if(['NONE','UNCLEAR','CROP'].includes(b))return true;const m=b.split('+');return m.length<3&&m.every(x=>MARKS.includes(x))&&new Set(m).size===m.length};
// Which letter each mark sits on: its place in the word, counted from 0, in the same order as the marks. ? = not sure, - = not said.
const okLetters=(l,v)=>l==null||typeof l==='string'&&typeof v==='string'&&/^(\d{1,2}|\?|-)(\+(\d{1,2}|\?|-))?$/.test(l)&&!/^(NONE|UNCLEAR|CROP)/.test(v)&&l.split('+').length===v.split('+').length;
// A person's note on a word: f = possible manuscript error (0 or 1), c = comment of up to 100 characters, m = maqqaf after the word (0 or 1).
// A page opened before the maqqaf button existed sends no m. Then the saved one stays.
const okNote=n=>n&&typeof n==='object'&&(n.f===0||n.f===1)&&typeof n.c==='string'&&n.c.length<=100&&(n.m===undefined||n.m===0||n.m===1);
const HEAD={'X-Robots-Tag':'noindex, nofollow, noarchive','Referrer-Policy':'no-referrer','X-Content-Type-Options':'nosniff','X-Frame-Options':'DENY','Cache-Control':'no-store','Content-Security-Policy':"default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; font-src https://fonts.gstatic.com; img-src 'self' data: https://digi.vatlib.it; base-uri 'none'; form-action 'none'; frame-ancestors 'none'"};
const send=(c,b,t='text/plain; charset=utf-8',x={})=>new Response(b,{status:c,headers:{...HEAD,'Content-Type':t,...x}}),json=(c,o)=>send(c,JSON.stringify(o),'application/json');
const GATE='<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width"><meta name=robots content=noindex><title>Page not found</title><body style="font:17px/1.5 system-ui;max-width:34em;margin:15vh auto;padding:0 20px"><h1 style="font-size:24px">This page isn\u2019t here</h1><p><a href="/">Go to the Aramaic marks check</a>';
async function same(a,b){if(!b||b.length<12)return false;const h=s=>crypto.subtle.digest('SHA-256',new TextEncoder().encode(s)),[x,y]=await Promise.all([h(a),h(b)]);return crypto.subtle.timingSafeEqual(x,y)}
async function asset(env,q,name,type){const r=await env.ASSETS.fetch(new URL('/'+name,q.url));return r.ok?send(200,r.body,type):send(404,'Not found')}
async function sheets(env){const[R,A,N]=await env.DB.batch([env.DB.prepare('SELECT * FROM reviewers ORDER BY first_at'),env.DB.prepare('SELECT * FROM answers'),env.DB.prepare('SELECT * FROM notes ORDER BY at DESC')]);const m=new Map(R.results.map(r=>[r.id,{name:r.name,seed:r.seed,first:r.first_at,last:r.last_at,a:{},l:{}}]));for(const a of A.results){const s=m.get(a.reviewer);if(s){s.a[a.word]=a.value;if(a.letters)s.l[a.word]=a.letters}}return{list:[...m.values()],rows:A.results,notes:N.results.map(n=>({...n,name:m.get(n.reviewer)?.name})),names:new Map(R.results.map(r=>[r.id,r.name]))}}
async function review(env){const s=await sheets(env),ix=new Map([...s.names.keys()].map((id,i)=>[id,i]));return{reviewers:s.list.map(r=>({name:r.name,first:r.first})),answers:s.rows.map(a=>[ix.get(a.reviewer),a.word,a.value,a.letters,a.at]),notes:s.notes.map(n=>[ix.get(n.reviewer),n.word,n.flag,n.comment,n.at,n.maqaf])}}
async function handle(q,env){
  const u=new URL(q.url),p=u.pathname.split('/').slice(1),GET=q.method==='GET';
  if(u.pathname==='/robots.txt')return send(200,'User-agent: *\nDisallow: /\n');
  if(u.protocol==='http:'&&u.hostname.endsWith('taam.im')){u.protocol='https:';return send(301,null,undefined,{Location:u.href})}
  const open=u.pathname==='/'||u.pathname==='/words.json'||u.pathname==='/api/counts'||u.pathname.startsWith('/api/sheet/');
  const role=open?'r':p[0]==='v'&&p[1]&&await same(p[1],env.VIEWER)?'v':p[0]==='r'&&p[1]&&await same(p[1],env.INVITE)?'r':p[0]==='a'&&p[1]&&await same(p[1],env.ADMIN)?'a':'';
  if(GET&&p[0]==='b'&&p[1]&&p.length===2&&await same(p[1],env.BACKUP_KEY))return json(200,await copy(env));
  if(!role)return send(404,GATE,'text/html; charset=utf-8');
  if(!open&&p.length===2)return send(302,null,undefined,{Location:u.pathname+'/'});
  const f=open?u.pathname.slice(1):p.slice(2).join('/');
  if(GET&&f==='')return asset(env,q,role==='a'?'results.html':role==='v'?'review.html':'index.html','text/html; charset=utf-8');
  if(GET&&f==='words.json')return asset(env,q,f,'application/json');
  // Every reviewer's answers, for Joseph and for the view-only link. No model readings, and no ids, because an id opens that person's answers.
  if(GET&&(role==='a'||role==='v')&&f==='api/review')return json(200,await review(env));
  if(GET&&role==='a'){
    if(f==='review')return asset(env,q,'review.html','text/html; charset=utf-8');
    if(f==='key.json')return asset(env,q,f,'application/json');
    if(f==='api/sheets'){const s=await sheets(env);return json(200,{invite:env.INVITE,sheets:s.list,notes:s.notes.map(({word,flag,comment,maqaf,at,name})=>({word,flag,comment,maqaf,at,name}))})}
    if(f==='notes.jsonl'){const s=await sheets(env);return send(200,s.notes.map(n=>JSON.stringify(n)+'\n').join(''),'application/x-ndjson')}
    if(f==='answers.jsonl'){const s=await sheets(env),mq=new Set(s.notes.filter(n=>n.maqaf).map(n=>n.reviewer+' '+n.word));return send(200,s.rows.map(a=>JSON.stringify({...a,name:s.names.get(a.reviewer),maqaf:mq.has(a.reviewer+' '+a.word)?1:0})+'\n').join(''),'application/x-ndjson')}}
  if(GET&&f==='api/counts'){const c=await env.DB.prepare('SELECT word,count(*) n FROM answers GROUP BY word').all();return json(200,Object.fromEntries(c.results.map(x=>[x.word,x.n])))}
  const id=f.startsWith('api/sheet/')?f.slice(10):'';if(role!=='r'||!RID.test(id))return send(404,'Not found');
  const r=await env.DB.prepare('SELECT name,seed,plan FROM reviewers WHERE id=?').bind(id).first();
  if(GET){if(!r)return json(200,{exists:false});const[a,n]=await env.DB.batch([env.DB.prepare('SELECT word,value,letters FROM answers WHERE reviewer=?').bind(id),env.DB.prepare('SELECT word,flag f,comment c,maqaf m FROM notes WHERE reviewer=?').bind(id)]);return json(200,{exists:true,name:r.name,seed:r.seed,plan:r.plan,a:Object.fromEntries(a.results.map(x=>[x.word,x.value])),l:Object.fromEntries(a.results.filter(x=>x.letters).map(x=>[x.word,x.letters])),n:Object.fromEntries(n.results.map(x=>[x.word,{f:x.f,c:x.c,m:x.m}]))})}
  if(q.method!=='POST')return send(405,'Not allowed');
  if(+(q.headers.get('content-length')||0)>2e5)return json(413,{error:'too large'});
  const b=await q.text();if(b.length>2e5)return json(413,{error:'too large'});
  let o;try{o=JSON.parse(b)}catch(e){return json(400,{error:'bad json'})}
  const name=typeof o?.name==='string'?o.name.replace(/[\u0000-\u001f]/g,' ').trim().slice(0,60):'',a=o?.a,l=o?.l??{},nt=o?.n??{};
  if(!name||!a||typeof a!=='object'||Array.isArray(a)||!Object.entries(a).every(([i,v])=>okWord(i)&&okValue(v))||typeof l!=='object'||Array.isArray(l)||!Object.entries(l).every(([i,x])=>i in a&&okLetters(x,a[i]))||typeof nt!=='object'||Array.isArray(nt)||!Object.entries(nt).every(([i,x])=>okWord(i)&&okNote(x))||(o.seed!==undefined&&!RID.test(o.seed))||(o.plan!==undefined&&!(typeof o.plan==='string'&&o.plan.length<12000&&/^[0-9a-z]{1,3}(\.[0-9a-z]{1,3})*$/.test(o.plan))))return json(400,{error:'invalid'});
  if(!r&&(await env.DB.prepare('SELECT count(*) n FROM reviewers').first()).n>=MAX_REVIEWERS)return json(403,{error:'full'});
  const t=new Date().toISOString(),set=Object.fromEntries(Object.entries(a).filter(e=>e[1]!==null).map(([i,v])=>[i,[v,l[i]??null]])),del=Object.keys(a).filter(i=>a[i]===null),D=env.DB,S=[];
  if(!r||r.name!==name)S.push(D.prepare('INSERT INTO reviewers(id,name,seed,first_at,last_at,plan) VALUES(?1,?2,?3,?4,?4,?5) ON CONFLICT(id) DO UPDATE SET name=?2,last_at=?4').bind(id,name,o.seed||id,t,o.plan||null));
  if(Object.keys(set).length)S.push(D.prepare(`INSERT INTO answers(reviewer,word,value,letters,at) SELECT ?1,key,json_extract(value,'$[0]'),json_extract(value,'$[1]'),?3 FROM json_each(?2) WHERE true ON CONFLICT(reviewer,word) DO UPDATE SET value=excluded.value,letters=excluded.letters,at=excluded.at`).bind(id,JSON.stringify(set),t));
  if(del.length)S.push(D.prepare('DELETE FROM answers WHERE reviewer=?1 AND word IN (SELECT value FROM json_each(?2))').bind(id,JSON.stringify(del)));
  if(Object.keys(nt).length)S.push(D.prepare(`INSERT INTO notes(reviewer,word,flag,comment,maqaf,at) SELECT ?1,key,json_extract(value,'$.f'),json_extract(value,'$.c'),coalesce(json_extract(value,'$.m'),(SELECT maqaf FROM notes WHERE reviewer=?1 AND word=key),0),?3 FROM json_each(?2) WHERE true ON CONFLICT(reviewer,word) DO UPDATE SET flag=excluded.flag,comment=excluded.comment,maqaf=excluded.maqaf,at=excluded.at`).bind(id,JSON.stringify(nt),t));
  if(S.length)await D.batch(S);return json(200,{ok:true});
}
// A full copy of every answer, which the Mac mini fetches every hour.
async function copy(env){
  const[c,r]=await env.DB.batch([env.DB.prepare('SELECT (SELECT count(*) FROM reviewers) reviewers,(SELECT count(*) FROM answers) answers'),env.DB.prepare('SELECT r.id,r.name,r.seed,r.first_at,r.last_at,r.plan,(SELECT json_group_array(json_array(word,value,at,letters)) FROM answers WHERE reviewer=r.id) answers,(SELECT json_group_array(json_array(word,flag,comment,at,maqaf)) FROM notes WHERE reviewer=r.id) notes FROM reviewers r ORDER BY r.first_at,r.id')]);
  return{format:'marks-check-copy-1',made:new Date().toISOString(),counts:c.results[0],reviewers:r.results};
}
export default{async fetch(q,env){try{return await handle(q,env)}catch(e){console.error(e.message);return json(500,{error:'not saved'})}}};
