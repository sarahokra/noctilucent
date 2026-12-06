"""Chromium regression for nested Markdown list selection. Synthetic, no personal data."""
from pathlib import Path
import os
from playwright.sync_api import sync_playwright
src=(Path(__file__).resolve().parents[1]/'src/main.template.js').read_text()
methods=src[src.index(' mdBlock(node,body)'):src.index(' mdScheduleRefresh(')]+src[src.index(' mdAdd(comment,view)'):src.index(' mdClearCommentAction(')]+src[src.index(' mdOnMouseUp('):src.index(' async mdJump(')]+src[src.index(' orderProjection('):src.index(' // Quote every line')]
fingerprint=src[src.index('const epubFingerprint='):src.index('class NoctilucentEpubAdapter')]
with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path=os.getenv('CHROMIUM','/usr/bin/chromium'),args=['--no-sandbox'])
 page=browser.new_page()
 page.set_content('''<main id="left"><p id="before">前段原文。</p><ol><li id="parent">解釋歧視對<strong id="bold">健康相關</strong><em id="em">結果</em>的可能機制。<ul><li id="child">確保包括健康相關結果與研究證據。<ul><li id="grand">第三層清單文字。</li></ul></li><li id="sibling">其他子項目。</li></ul>補充說明。</li><li id="loose"><p id="loosep">獨立段落的文字。</p><ul><li>內部清單文字。</li></ul></li></ol><p id="inline">一般 <strong>粗體</strong>及<a href="#">連結文字</a>，後文。</p><table><tr><td id="cell">表格內容</td><td>另一欄</td></tr></table><p>程式 <code id="code">some code</code>。</p><p id="after">後段原文。</p></main><main id="right"><p id="other">其他分頁健康相關結果。</p></main>''')
 result=page.evaluate('''async ({methods,fingerprint})=>{
  const P=eval(fingerprint+'\\n(class {'+methods+'})'),p=new P(),q=id=>document.getElementById(id),left=q('left'),right=q('right');
  const source='前段原文。\\n\\n1. 解釋歧視對**健康相關**_結果_的可能機制。\\n   - 確保包括健康相關結果與研究證據。\\n     - 第三層清單文字。\\n   - 其他子項目。\\n   補充說明。\\n2. 獨立段落的文字。\\n   - 內部清單文字。\\n\\n一般 **粗體**及[連結文字](#)，後文。\\n\\n| 表格內容 | 另一欄 |\\n\\n程式 `some code`。\\n\\n後段原文。';
  const views=[left,right].map((body,i)=>({body,root:body,reading:body,path:i?'right.md':'left.md',kind:'markdown',leaf:{view:{containerEl:body}}}));const [v,w]=views;
  const files=new Map(views.map(x=>[x.path,{extension:'md',stat:{mtime:1,size:source.length}}]));let saves=0,notices=[];
  if(!crypto.randomUUID)crypto.randomUUID=()=>String(Math.random());window.COLORS=['#F5D547'];window.T=x=>x;window.Notice=class{constructor(x){notices.push(x)}};
  Object.assign(p,{app:{vault:{getAbstractFileByPath:x=>files.get(x),cachedRead:async f=>f===files.get(v.path)?source:right.textContent}},db:{items:[]},sideRev:0,mdViews:new Map(views.map(x=>[x.leaf,x])),mdLeaves:()=>views.map(x=>x.leaf),mdReadingLeaf:l=>views.find(x=>x.leaf===l),toolbarState:()=>({color:0,continuous:false}),undoHistory:[],invalidateRedo(){},save(){saves++},mdRefresh(){},refreshSidebars(){},mdCard(){}});
  await p.orderEnsure(v.path);await p.orderEnsure(w.path);
  const assert=(ok,msg)=>{if(!ok)throw Error(msg)},select=(a,ao,b,bo)=>{const r=document.createRange();r.setStart(a,ao);r.setEnd(b,bo);getSelection().removeAllRanges();getSelection().addRange(r);return r.toString()},pick=(a,ao,b,bo,view=v)=>{const text=select(a,ao,b,bo);const snap=p.mdCapture(document);assert(snap?.quote===text,'capture '+text);assert(snap.leaf===view.leaf,'wrong pane');p.mdSelection=snap;p.mdAdd(false,view);assert(!notices.length,'unexpected notice: '+notices.join());const record=p.db.items.at(-1);assert(record.text===text,'wrong stored quote');assert(p.mdFindRange(view,record,p.mdLookup(view))?.toString()===text,'range round trip');return record;};
  const legacy=p.mdBlocks(left).map(b=>b.id||b.textContent);assert(!legacy.includes('parent')&&!legacy.includes('child')&&legacy.includes('grand'),'legacy namespace changed');
  const before=pick(q('before').firstChild,0,q('before').firstChild,4),parent=pick(q('bold').firstChild,0,q('em').firstChild,2),child=pick(q('child').firstChild,4,q('child').firstChild,10),grand=pick(q('grand').firstChild,0,q('grand').firstChild,5),loose=pick(q('loosep').firstChild,0,q('loosep').firstChild,4),tail=pick(q('parent').lastChild,0,q('parent').lastChild,4),cell=pick(q('cell').firstChild,0,q('cell').firstChild,4),code=pick(q('code').firstChild,0,q('code').firstChild,9),after=pick(q('after').firstChild,0,q('after').firstChild,4);
  assert(parent.mdAnchor.nested&&child.mdAnchor.nested&&!grand.mdAnchor.nested&&!loose.mdAnchor.nested&&!before.mdAnchor.nested&&code.mdAnchor.code,'namespace flags');
  assert(!p.mdBlockText(q('parent'),null,true).includes('確保包括'),'child text leaked');assert(parent.mdAnchor.sourceOffset<child.mdAnchor.sourceOffset,'parent/child source order '+JSON.stringify([parent.mdAnchor,child.mdAnchor]));
  // Element endpoints and inline formatting, with no text changes.
  const bold=pick(q('inline'),1,q('inline'),4);assert(bold.text==='粗體及連結文字','element endpoints');
  // Continuous highlighting follows the same path for an ordinary direct-text list parent.
  select(q('parent').firstChild,0,q('parent').firstChild,5);p.toolbarState=()=>({color:0,continuous:true});p.mdOnMouseUp({target:q('parent'),button:0});assert(p.db.items.at(-1).text==='解釋歧視對'&&p.db.items.at(-1).mdAnchor.nested,'continuous parent capture');p.toolbarState=()=>({color:0,continuous:false});
  const count=p.db.items.length;select(q('bold').firstChild,0,q('em').firstChild,2);p.mdSelection=p.mdCapture(document);p.mdAdd(false,v);assert(p.db.items.length===count,'duplicate parent highlight');
  // Cross-item or cross-descendant selection must not create a synthetic concatenated quote.
  select(q('bold').firstChild,0,q('child').firstChild,5);assert(!p.mdCapture(document),'parent to child accepted');
  select(q('bold').firstChild,0,q('parent').lastChild,4);assert(!p.mdCapture(document),'selection across child list accepted');
  select(q('cell').firstChild,0,q('cell').nextElementSibling.firstChild,2);assert(!p.mdCapture(document),'cross cell accepted');
  // Reject invalid selection and clear previous snapshot instead of adding stale text.
  p.mdSelection={leaf:v.leaf};p.mdOnMouseUp({target:q('cell'),button:0});assert(!p.mdSelection,'stale selection');p.mdAdd(false,v);assert(notices.length===1&&p.db.items.length===count,'stale add');notices=[];
  const other=pick(q('other').firstChild,4,q('other').firstChild,10,w);assert(other.path==='right.md'&&!other.mdAnchor.nested,'split view isolation');
  // JSON reload and DOM reconstruction, old ordinals unaffected by new parent support.
  const saved=JSON.stringify(p.db),html=left.innerHTML;left.innerHTML=html;p.db=JSON.parse(saved);const lookup=p.mdLookup(v);
  assert(JSON.stringify(p.mdBlocks(left).map(b=>b.id||b.textContent))===JSON.stringify(legacy),'legacy order changed');
  for(const a of p.db.items.filter(x=>x.path===v.path))assert(p.mdFindRange(v,a,lookup)?.toString()===a.text,'reload '+a.text);
  const ordered=p.exportSort(p.db.items.filter(x=>x.path===v.path).reverse(),v.path);assert(ordered.findIndex(x=>x.id===parent.id)<ordered.findIndex(x=>x.id===child.id),'source ordering');assert(JSON.stringify(p.db)===saved,'sort mutated data');
  return {records:p.db.items.length,legacyBlocks:legacy.length,nestedBlocks:p.mdNestedBlocks(left).length,saves};
 }''',{'methods':methods,'fingerprint':fingerprint})
 print('PASS: nested parent/child/grandchild, loose list, inline element endpoints, table/code, cross-block rejection, split panes, duplicate protection, reload and ordering',result)
 browser.close()
