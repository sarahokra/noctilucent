const assert=require('node:assert/strict'), fs=require('node:fs');
const src=fs.readFileSync('src/main.template.js','utf8');
const methods=src.slice(src.indexOf(' orderProjection('),src.indexOf(' // Quote every line'));
const fingerprint=src.match(/const epubFingerprint=.*?;\n/)[0];
const point=a=>a.rects?.[0]||a.anchor;
const officeSpecial=a=>['office-region','office-note'].includes(a.type);
const P=eval(fingerprint+'\n(class {'+methods+'})');
const p=new P();
let reads=0,refreshes=0,raw='';const file={extension:'md',stat:{mtime:1,size:0}};p.app={vault:{getAbstractFileByPath:x=>x==='note.md'?file:null,cachedRead:async()=>{reads++;return raw;}}};p.sideRev=0;p.refreshSidebars=()=>refreshes++;
const mk=(id,paragraph,quote,block,start=paragraph.indexOf(quote),path='note.md')=>({id,path,type:'markdown-highlight',created:Number(id)||1,mdAnchor:{block,start,quote,prefix:paragraph.slice(Math.max(0,start-48),start),suffix:paragraph.slice(start+quote.length,start+quote.length+48)}});
(async()=>{
const A='First paragraph: this is alpha and its clear supporting context.', B='Second paragraph: this is beta and a different supporting context.', C='Third paragraph: this is alpha but a different supporting context.';
raw=A+'\n\n'+B+'\n\n'+C;file.stat.size=raw.length;
const rows=[mk('1',A,'alpha',9),mk('2',B,'beta',5),mk('3',C,'alpha',5)];const old=JSON.stringify(rows);
assert.deepEqual(p.exportSort(rows,'note.md').map(a=>a.id),['3','2','1']);
await Promise.all([p.orderEnsure('note.md'),p.orderEnsure('note.md')]);assert.equal(reads,1);assert.equal(refreshes,1);
assert.deepEqual(p.exportSort(rows,'note.md').map(a=>a.id),['1','2','3']);assert.deepEqual((await p.orderAcross(rows.slice().reverse())).map(a=>a.id),['1','2','3']);assert.equal(JSON.stringify(rows),old);
assert.equal(p.orderSourceRecord(p.orderCached('note.md'),rows[1]).sourceOffset,raw.indexOf('beta'));
// Reordering the underlying file invalidates offsets; identical contexts are never resolved by arbitrary old ordinals.
raw=C+'\n\n'+A+'\n\n'+B;file.stat.mtime++;p.orderInvalidate('note.md');await p.orderEnsure('note.md');assert.deepEqual(p.exportSort(rows,'note.md').map(a=>a.id),['3','1','2']);
const repeated=p.orderSourceIndex(A+'\n\n'+A);assert.equal(p.orderSourcePosition(repeated,rows[0]),null);
const markup='Before **bold text** then [link text](https://example.test) and after.';const rendered='Before bold text then link text and after.';const m=mk('4',rendered,'bold text then link text',2);assert.equal(p.orderSourcePosition(p.orderSourceIndex(markup),m),markup.indexOf('bold text'));
const inline=mk('5','before code snippet after','code snippet',4);inline.mdAnchor.code=true;assert.equal(p.orderSourcePosition(p.orderSourceIndex('before `code snippet` after'),inline),null); // uncertain short code context must not guess
const unicode='第一段😀研究結果與支持證據。';const un=mk('6',unicode,'研究結果',1);assert.equal(p.orderSourcePosition(p.orderSourceIndex(unicode),un),unicode.indexOf('研究結果'));
const notFound=mk('7','Unrelated paragraph with missing text','missing text',0);assert.equal(p.orderSourcePosition(p.orderCached('note.md'),notFound),null);assert.equal(p.exportSort([notFound,...rows],'note.md').at(-1).id,'7');
const pdf=[{id:'p2',path:'f.pdf',page:2,rects:[{x:.2,y:.1}]},{id:'p1b',path:'f.pdf',page:1,rects:[{x:.3,y:.2}]},{id:'p1a',path:'f.pdf',page:1,rects:[{x:.1,y:.2}]}];assert.deepEqual(p.exportSort(pdf,'f.pdf').map(a=>a.id),['p1a','p1b','p2']);
const ppt=[{id:'r2',path:'f.pptx',type:'office-region',officeAnchor:{slideNumber:2,index:0},officeRect:{y:.2,x:.1}},{id:'t3',path:'f.pptx',type:'office-highlight',mdAnchor:{slideNumber:3,block:0,start:0}},{id:'t1',path:'f.pptx',type:'office-highlight',mdAnchor:{slideNumber:1,block:0,start:0}}];assert.deepEqual(p.exportSort(ppt,'f.pptx').map(a=>a.id),['t1','r2','t3']);
const ep=[{id:'e2',path:'f.epub',type:'epub-region',epubAnchor:{chapter:2,image:1}},{id:'e1',path:'f.epub',type:'epub-highlight',epubAnchor:{chapter:1,start:4}}];assert.deepEqual(p.exportSort(ep,'f.epub').map(a=>a.id),['e1','e2']);
// A rendered Office group uses one common geometry for notes, regions and text.
const liveView={path:'f.docx',kind:'office',body:{},leaf:{}},word=[{id:'wt',path:'f.docx',type:'office-highlight',mdAnchor:{block:0,start:0},y:100},{id:'wr',path:'f.docx',type:'office-region',officeAnchor:{index:0},officeRect:{x:0,y:0},y:20}];p.mdViews=new Map([[liveView.leaf,liveView]]);p.mdReadingLeaf=()=>liveView;p.mdLookup=()=>({});p.officeBox=(v,a)=>({top:a.y,left:0,width:10,height:10});p.mdFindRange=(v,a)=>({getBoundingClientRect:()=>({top:a.y,left:0,width:10,height:10})});p.db={items:word};assert.deepEqual(p.exportSort(word,'f.docx').map(a=>a.id),['wr','wt']);assert.deepEqual(p.exportSort([word[1]],'f.docx').map(a=>a.id),['wr']);p.mdViews.clear();p.db={items:[]};
// Test a stale asynchronous read cannot install an old source index.
let resolve;p.app.vault.cachedRead=()=>new Promise(r=>resolve=r);file.stat.mtime++;const pending=p.orderEnsure('note.md');file.stat.mtime++;p.orderInvalidate('note.md');resolve(A);assert.equal(await pending,null);assert.equal(p.orderCached('note.md'),null);
console.log('PASS: stable raw positions, context disambiguation, inline Markdown, CJK, cache sharing and invalidation, unresolved fallback, PDF and PPT/EPUB chapter fallback, read race, no data mutation');
if(process.env.NOCTILUCENT_FIXTURE){
 const data=JSON.parse(fs.readFileSync(process.env.NOCTILUCENT_FIXTURE,'utf8')),actual=data.items.filter(a=>a.path===process.env.NOCTILUCENT_FIXTURE_PATH);assert.equal(actual.length,10);const before=JSON.stringify(data);
 // Reconstruct only the known paragraph fragments from the real anchor contexts and offsets.
 // This is not the original Markdown file; paragraph order is supplied by the screenshot.
 const groups=[actual.slice(0,1),actual.slice(1,3),actual.slice(3,6),actual.slice(6)];const paragraphs=groups.map(g=>{const buf=[];for(const a of g){const k=a.mdAnchor,t=k.prefix+k.quote+k.suffix,at=k.start-k.prefix.length;for(let i=0;i<t.length;i++){assert.ok(buf[at+i]===undefined||buf[at+i]===t[i]);buf[at+i]=t[i];}}return Array.from(buf,x=>x??'·').join('');});
 const reconstructed=paragraphs.join('\n\n'),index=p.orderSourceIndex(reconstructed),oldOrder=actual.slice().sort((a,b)=>a.mdAnchor.block-b.mdAnchor.block||a.mdAnchor.start-b.mdAnchor.start||a.created-b.created);
 assert.notDeepEqual(oldOrder.map(a=>a.id),actual.map(a=>a.id));p.orderCached=()=>index;const sorted=p.exportSort(actual,actual[0].path);assert.deepEqual(sorted.map(a=>a.id),actual.map(a=>a.id));assert.ok(actual.every(a=>p.orderSourcePosition(index,a)!==null));assert.equal(JSON.stringify(data),before);console.log('PASS: ten real anchors sorted against reconstructed paragraph fragments; all '+data.items.length+' original records unchanged');
}
})().catch(e=>{console.error(e);process.exitCode=1;});
