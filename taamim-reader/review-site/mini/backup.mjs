// Copies every review answer from taam.im to this Mac. Dated files are never overwritten or deleted.
import fs from 'node:fs';import path from 'node:path';import{fileURLToPath}from'node:url';
const dir=path.dirname(fileURLToPath(import.meta.url)),out=path.join(dir,'copies'),stat=path.join(dir,'last-run.json');
process.umask(0o077);fs.mkdirSync(out,{recursive:true});
const done=(ok,x)=>{const old=fs.existsSync(stat)?JSON.parse(fs.readFileSync(stat,'utf8')):{};const now=new Date().toISOString();fs.writeFileSync(stat,JSON.stringify({...old,...x,ok,lastRun:now,...(ok?{lastGood:now,error:undefined}:{})},null,1));console.log(now,ok?'ok':'FAILED',JSON.stringify(x));process.exit(ok?0:1)};
const url=(process.env.MARKS_URL||'https://taam.im')+'/b/'+fs.readFileSync(path.join(dir,'key'),'utf8').trim();
let text,d;for(let n=1;;n++){try{const r=await fetch(url,{signal:AbortSignal.timeout(60000)});if(!r.ok)throw Error('HTTP '+r.status);text=await r.text();d=JSON.parse(text);break}catch(e){if(n===4)done(false,{error:e.message});await new Promise(f=>setTimeout(f,n*15000*(process.env.FAST?0.001:1)))}}
// Refuse a cut-off or wrong file
const n=Array.isArray(d.reviewers)?d.reviewers.reduce((t,r)=>t+JSON.parse(r.answers).length,0):-1;
if(d.format!=='marks-check-copy-1'||d.reviewers.length!==d.counts.reviewers||n!==d.counts.answers)done(false,{error:'The copy did not add up, so it was not saved'});
const files=fs.readdirSync(out).filter(f=>f.endsWith('.json')).sort(),last=files.at(-1),body=JSON.stringify(d.reviewers);
if(last&&JSON.stringify(JSON.parse(fs.readFileSync(path.join(out,last),'utf8')).reviewers)===body)done(true,{changed:false,file:last,...d.counts});
const name='answers-'+d.made.slice(0,19).replaceAll(':','-')+'Z.json',tmp=path.join(dir,'.partial');
fs.writeFileSync(tmp,text);if(fs.readFileSync(tmp,'utf8')!==text)done(false,{error:'The file did not save correctly'});
if(fs.existsSync(path.join(out,name)))done(false,{error:'A copy with that name already exists'});fs.renameSync(tmp,path.join(out,name));
done(true,{changed:true,file:name,...d.counts});
