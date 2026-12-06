"""Real Chromium DOM, simulated reading view virtualization; no Obsidian runtime."""
from pathlib import Path
import os
from playwright.sync_api import sync_playwright
src=(Path(__file__).resolve().parents[1]/'src/main.template.js').read_text()
methods=src[src.index(' mdBlock(node,body)'):src.index(' mdScheduleRefresh(')]+src[src.index(' mdAdd(comment,view)'):src.index(' mdClearCommentAction(')]+src[src.index(' orderProjection('):src.index(' // Quote every line')]
fingerprint=src[src.index('const epubFingerprint='):src.index('class NoctilucentEpubAdapter')]
with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path=os.getenv('CHROMIUM','/usr/bin/chromium'),args=['--no-sandbox'])
 page=browser.new_page();page.set_content('<main id="body"><p>第一段：原始文件內容。</p><p>第二段：相同詞語，前文不一樣。</p><p>第三段：相同詞語，後文也不一樣。</p></main>')
 result=page.evaluate('''({methods,fingerprint})=>{
  const P=eval(fingerprint+'\\n(class {'+methods+'})'),p=new P(),body=document.querySelector('main'),paragraphs=[...body.children];const source=paragraphs.map(x=>x.textContent).join('\\n\\n');
  const v={body,root:body,reading:body,path:'note.md',kind:'markdown',leaf:{view:{containerEl:body}}};const file={extension:'md',stat:{mtime:1,size:source.length}};let saves=0;if(!crypto.randomUUID)crypto.randomUUID=()=>String(Math.random());window.COLORS=['#F5D547'];window.T=x=>x;window.Notice=class{constructor(x){throw Error(x)}};
  Object.assign(p,{app:{vault:{getAbstractFileByPath:()=>file,cachedRead:async()=>source}},db:{items:[]},sideRev:0,mdViews:new Map([[v.leaf,v]]),mdLeaves:()=>[v.leaf],mdReadingLeaf:()=>v,toolbarState:()=>({color:0}),undoHistory:[],invalidateRedo(){},save(){saves++},mdRefresh(){},refreshSidebars(){},mdCard(){}});
  return (async()=>{await p.orderEnsure(v.path);const pick=(el,quote)=>{const n=el.firstChild,at=n.data.indexOf(quote),r=document.createRange();r.setStart(n,at);r.setEnd(n,at+quote.length);const sel=getSelection();sel.removeAllRanges();sel.addRange(r);const snap=p.mdCapture(document);if(!snap)throw Error('capture failed');p.mdSelection=snap;p.mdAdd(false,v);return snap.anchor;};
  const first=pick(paragraphs[1],'相同詞語');paragraphs[0].remove();paragraphs[1].remove();const second=pick(paragraphs[2],'相同詞語');if(first.block!==1||second.block!==0||first.sourceOffset>=second.sourceOffset)throw Error('unstable DOM order or wrong source offset');if(p.db.items.length!==2)throw Error('distinct repeated quotes incorrectly merged');body.prepend(paragraphs[0],paragraphs[1]);pick(paragraphs[1],'相同詞語');if(p.db.items.length!==2)throw Error('duplicate across re-render');const before=JSON.stringify(p.db);const ordered=p.exportSort(p.db.items.slice().reverse(),v.path);if(ordered[0].id!==p.db.items[0].id||before!==JSON.stringify(p.db))throw Error('incorrect order or mutated DB');return {domBlocks:[first.block,second.block],sourceOffsets:[first.sourceOffset,second.sourceOffset],annotations:p.db.items.length,saves};})();
 }''',{'methods':methods,'fingerprint':fingerprint})
 print('PASS: DOM partial rendering, stable source capture, duplicate prevention, ordering and DB preservation',result)
 browser.close()
