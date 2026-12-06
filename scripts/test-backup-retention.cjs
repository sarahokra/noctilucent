const assert=require('node:assert/strict'),fs=require('node:fs');
const src=fs.readFileSync('src/main.template.js','utf8');
const methods=src.slice(src.indexOf(' backupFolder(){'),src.indexOf(' closeDocumentAnnotationCards('));
const T=x=>x,notices=[],Notice=function(x){notices.push(x)},normalizePath=x=>x,clone=x=>JSON.parse(JSON.stringify(x)),window={confirm:()=>true};
if(!globalThis.crypto)globalThis.crypto=require('node:crypto').webcrypto;
const P=eval('(class {'+methods+'})');
const folder='.obsidian/plugins/noctilucent/backups',day=86400000,now=Date.now();
const stamp=t=>new Date(t).toISOString().replace(/[:.]/g,'-');
const name=(age,id='abc12',pending=false)=>`${folder}/before-delete-${pending?'pending-':''}${stamp(now-age*day)}-${id}.json`;
const json=JSON.stringify({items:[{id:'x'}]});
function fixture(){const p=new P(),files=new Map();let existsFolder=false,clock=1;const remove=[];const adapter={exists:async x=>x===folder?existsFolder:files.has(x),mkdir:async()=>{existsFolder=true},list:async()=>({files:[...files.keys()],folders:[]}),stat:async x=>files.has(x)?{type:'file',size:Buffer.byteLength(files.get(x).value),mtime:files.get(x).mtime}:null,read:async x=>files.get(x).value,write:async(x,value)=>{files.set(x,{value,mtime:clock++});},remove:async x=>{remove.push(x);files.delete(x)},rename:async(a,b)=>{files.set(b,files.get(a));files.delete(a)}};
 p.manifest={id:'noctilucent',dir:'.obsidian/plugins/noctilucent'};p.app={vault:{adapter}};p.db={items:[]};p.undoHistory=[];p.redoHistory=[];p.rev=p.sideRev=p.renderRev=0;p.saveError=false;p.pathEnabled=()=>true;p.flushSave=async()=>true;p.save=async()=>true;for(const k of ['scan','mdRefresh','refreshSidebars','closeDocumentAnnotationCards'])p[k]=()=>{};
 return {p,files,adapter,remove,add:async(path,value=json)=>{existsFolder=true;await adapter.write(path,value)}};}
(async()=>{
 let f=fixture(),p=f.p;assert.deepEqual(p.backupPolicy(),{auto:true,days:30,max:30});assert.deepEqual(await p.backupInventory(),[]);assert.deepEqual(await p.cleanupBackups(),{removed:0,failed:false});assert.equal(await f.adapter.exists(folder),false);
 for(let i=0;i<40;i++)await f.add(name(i/10));await f.add(name(40));await f.add(name(80,'abc12',true));await f.add(name(-1));await f.add(`${folder}/manual.json`);await f.add(`${folder}/nested/before-delete-${stamp(now-99*day)}-abc12.json`);await f.add(`${folder}/before-delete-2025-02-31T00-00-00-000Z-abc12.json`);await f.add(name(60,'bad12'),'not JSON');await f.add(name(70,'bad13'),'{}');await f.add(name(90,'empty'),'');
 let result=await p.cleanupBackups();assert.equal(result.removed,11);assert.equal(result.failed,true);assert.equal(f.remove.includes(name(40)),true);assert.equal(f.files.has(name(80,'abc12',true)),true);assert.equal(f.files.has(name(-1)),true);assert.equal(f.files.has(name(60,'bad12')),true);assert.equal(f.files.has(name(70,'bad13')),true);assert.equal(f.files.has(name(90,'empty')),true);assert.equal(f.files.has(`${folder}/manual.json`),true);assert.equal(f.files.has(`${folder}/nested/before-delete-${stamp(now-99*day)}-abc12.json`),true);
 f=fixture();p=f.p;for(let i=40;i<46;i++)await f.add(name(i));assert.equal((await p.cleanupBackups()).removed,3);assert.deepEqual([...f.files.keys()],[name(40),name(41),name(42)]);
 p.db.backupRetention={auto:false,days:7,max:10};await f.add(name(46));assert.equal((await p.cleanupBackups()).skipped,true);assert.equal((await p.cleanupBackups(true)).removed,4);assert.equal(f.files.size,0);p.db.backupRetention={auto:true,days:0,max:0};await f.add(name(100));assert.equal((await p.cleanupBackups()).removed,0);p.db.backupRetention={auto:true,days:7,max:0};p.saveError=true;assert.equal((await p.cleanupBackups()).skipped,true);p.saveError=false;p.backupDeleteBusy=true;assert.equal((await p.cleanupBackups()).skipped,true);p.backupDeleteBusy=false;
 // Manual clear overrides age, count and protected-three rules, even if automatic cleanup is disabled.
 f=fixture();p=f.p;p.db.backupRetention={auto:false,days:0,max:0};p.db.items=[{id:'live',path:'live.pdf'}];p.undoHistory=[{kind:'batch-delete',items:[{index:0,item:{id:'undo'}}]}];let live=clone(p.db),history=clone(p.undoHistory);
 for(let i=0;i<3;i++)await f.add(name(i));assert.equal((await p.cleanupBackups()).skipped,true);assert.equal(f.files.size,3);
 assert.deepEqual(await p.cleanupBackups(true),{removed:3,failed:false});assert.equal(f.files.size,0);assert.deepEqual(p.db,live);assert.deepEqual(p.undoHistory,history);
 assert.deepEqual(await p.cleanupBackups(true),{removed:0,failed:false});assert.equal(notices.at(-1),'沒有可清空的正常備份。');
 await f.add(name(0));await f.add(name(-1));await f.add(name(80,'abc12',true));await f.add(name(3,'bad12'),'{}');await f.add(name(4,'empty'),'');await f.add(`${folder}/manual.json`);
 assert.deepEqual(await p.cleanupBackups(true),{removed:2,failed:true});assert.equal(f.files.size,4);assert.equal(f.files.has(name(80,'abc12',true)),true);assert.equal(f.files.has(name(3,'bad12')),true);assert.equal(f.files.has(name(4,'empty')),true);assert.equal(f.files.has(`${folder}/manual.json`),true);
 await f.add(name(5));p.saveError=true;assert.equal((await p.cleanupBackups(true)).skipped,true);p.saveError=false;p.backupDeleteBusy=true;assert.equal((await p.cleanupBackups(true)).skipped,true);p.backupDeleteBusy=false;assert.equal(f.files.has(name(5)),true);
 p.db.backupRetention={auto:true,days:7,max:10};
 // Change policy during enumeration; abort before any deletion.
 const oldList=f.adapter.list;f.adapter.list=async()=>{const l=await oldList();p.db.backupRetention.auto=false;return l};assert.equal((await p.cleanupBackups()).removed,0);
 // If the protected newest files cannot be verified, do not prune older good files.
 f=fixture();p=f.p;for(let i=40;i<46;i++)await f.add(name(i));await f.add(name(39),'{}');assert.equal((await p.cleanupBackups()).removed,0);assert.equal(f.files.size,7);
 // Concurrent external change detected by the second stat is not deleted.
 f=fixture();p=f.p;for(let i=40;i<45;i++)await f.add(name(i));let origRead=f.adapter.read;f.adapter.read=async x=>{let v=await origRead(x);if(x===name(44))await f.adapter.write(x,v+' ');return v;};assert.equal((await p.cleanupBackups()).removed,1);assert.equal(f.files.has(name(44)),true);
 // Transaction: successful full snapshot and normal promotion, failed commit recovery retained.
 f=fixture();p=f.p;p.db.items=[{id:'one',path:'a.pdf',note:'keep'},{id:'two',path:'b.pdf'}];let before=clone(p.db);await p.deleteAllForDocument('a.pdf');assert.deepEqual(p.db.items,[before.items[1]]);let files=[...f.files.keys()];assert.equal(files.length,1);assert.equal(p.backupEntry(folder,files[0]).pending,false);assert.deepEqual(JSON.parse(await f.adapter.read(files[0])),before);assert.equal(p.undoHistory[0].backup,files[0]);assert.deepEqual(p.undoHistory[0].items,[{index:0,item:before.items[0]}]);
 // Wait for post-commit cleanup's microtasks to finish.
 while(p.backupCleanupBusy)await new Promise(r=>setImmediate(r));
 let calls=0;p.flushSave=async()=>++calls===1;p.db.items=[{id:'three',path:'c.pdf'}];before=clone(p.db);await p.deleteAllForDocument('c.pdf');assert.deepEqual(p.db,before);assert.equal(p.saveError,true);let pending=[...f.files.keys()].filter(x=>p.backupEntry(folder,x).pending);assert.equal(pending.length,1);assert.deepEqual(JSON.parse(await f.adapter.read(pending[0])),before);
 // Failed write/read verification must not mutate the database; rename failure must preserve pending.
 f=fixture();p=f.p;p.db.items=[{id:'x',path:'x.pdf'}];before=clone(p.db);f.adapter.read=async()=> 'corrupt';await p.deleteAllForDocument('x.pdf');assert.deepEqual(p.db,before);assert.equal(p.undoHistory.length,0);assert.equal([...f.files.keys()].every(x=>p.backupEntry(folder,x).pending),true);
 f=fixture();p=f.p;p.db.items=[{id:'x',path:'x.pdf'}];f.adapter.rename=async()=>{throw Error('rename fail')};await p.deleteAllForDocument('x.pdf');assert.equal(p.db.items.length,0);assert.equal([...f.files.keys()].every(x=>p.backupEntry(folder,x).pending),true);
 while(p.backupCleanupBusy)await new Promise(r=>setImmediate(r));
 // Reject overlapping transactions without deleting twice.
 f=fixture();p=f.p;p.db.items=[{id:'x',path:'x.pdf'}];let release;const gate=new Promise(r=>release=r);p.flushSave=async()=>{await gate;return true};const first=p.deleteAllForDocument('x.pdf');await p.deleteAllForDocument('x.pdf');assert.equal(p.db.items.length,1);assert.equal((await p.cleanupBackups()).skipped,true);release();await first;assert.equal(p.db.items.length,0);assert.equal(f.files.size,1);
 console.log('PASS: empty folder, defaults, age/count limits, newest three, protected pending, invalid/future/unrelated files, opt-out/manual clear all (including newest three), empty manual clear, protected recovery and malformed files, unchanged live data/history, unlimited, save error, policy race, full backup verification, commit rollback, promotion failure, overlapping transactions');
})().catch(e=>{console.error(e);process.exitCode=1});
