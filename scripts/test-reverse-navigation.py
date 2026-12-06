"""Real pointer events against the production navigation methods and sidebar flash.
Synthetic reader DOMs and workspace; no user content or Obsidian runtime required."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import os
root=Path(__file__).resolve().parents[1]
src=(root/'src/main.template.js').read_text()
methods=src[src.index(' navigationContext('):src.index(' eraseHit(')]
side=src[src.index(' revealAnnotation('):src.index(' renderItem(')]
path=src[src.index(' sidebarPath(active='):src.index(' refreshSidebars()')]
area=src[src.index(' areaRect(a,p)'):src.index('\n',src.index(' areaRect(a,p)'))]
with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path=os.getenv('CHROMIUM','/usr/bin/chromium'),args=['--no-sandbox'])
 page=browser.new_page(viewport={'width':1100,'height':900},reduced_motion='reduce')
 page.set_content('''<style>body{margin:0}main{width:550px;height:180px;position:relative;padding:5px;box-sizing:border-box}p{margin:8px; font:20px Arial} .page{width:450px;height:160px;position:relative;background:#eee} #layer{position:absolute;inset:0;pointer-events:none} #side{position:fixed;left:600px;top:10px;width:400px;height:260px} #list{height:220px;overflow:auto;display:flex;flex-direction:column} .noctilucent-side-item{flex:none;height:65px} #area{position:absolute;left:250px;top:60px;width:120px;height:55px;pointer-events:none} iframe{width:500px;height:155px;border:0} button{margin:0}</style><main id="pdf"><div class="page" data-page-number="1"><div id="layer"></div><button class="noctilucent-marker" id="marker">+</button></div></main><main id="md"><p id="mt">Markdown text highlight and plain content</p><button class="noctilucent-marker" id="mdmarker">+</button><a href="#" id="link">link</a></main><main id="word"><p id="wt">Word text highlight and plain content</p><div id="area"></div></main><main id="ppt"><p id="pt">PowerPoint text highlight and plain content</p></main><iframe id="epub"></iframe><aside class="noctilucent-sidebar" id="side"><div id="list"></div></aside>''')
 page.add_style_tag(content=(root/'styles.css').read_text())
 page.evaluate('''({methods,side,path,areaMethod})=>{
 window.SIDEBAR='side';window.noctilucentLocale='en';window.notices=[];window.Notice=class{constructor(s){notices.push(s)}};
 window.sticky=a=>['sticky-note','office-note','epub-note'].includes(a?.type);window.area=a=>['area','office-region','epub-region'].includes(a?.type);window.special=a=>sticky(a)||window.area(a);
 const P=eval('(class {'+methods+path+areaMethod+'})'),S=eval('(class {'+side+'})'),p=window.p=new P(),s=window.s=new S(),q=id=>document.getElementById(id);
 const mk=(id,path,kind)=>{const body=q(id);return {kind,path,body,reading:body,root:body,leaf:{view:{file:{path}}},toolbarState:{continuous:false},officeMarkers:new Map(),officeShapes:new Map()}};
 const pdf=window.pdf=mk('pdf','paper.pdf','pdf'),md=window.md=mk('md','note.md','markdown'),word=window.word=mk('word','paper.docx','office'),ppt=window.ppt=mk('ppt','deck.pptx','pptx');pdf.page=q('pdf').querySelector('.page');pdf.layers=new Map([[pdf.page,q('layer')]]);pdf.sources=[pdf.body];pdf.rot=0;
 const frame=q('epub'),d=frame.contentDocument;d.body.innerHTML='<p style="font:20px Arial" id="et">EPUB text highlight and plain content</p><img id="image" style="position:absolute;left:250px;top:50px;width:120px;height:60px;background:#ddd">';
 const epub=window.epub={path:'book.epub',root:frame,leaf:{view:{file:{path:'book.epub'}}},frames:new Map(),mode:''},f={doc:d,body:d.body,layer:{style:{}},ranges:new Map()};epub.frames.set(frame,f);
 const range=(el,n)=>{const r=el.ownerDocument.createRange();r.setStart(el.firstChild,0);r.setEnd(el.firstChild,n);return r};
 const rec=(id,v,type,extra={})=>({id,path:v.path,color:'#78B8ED',type,...extra});
 const items=[rec('pdf-old',pdf,undefined,{page:1,rotation:0,rects:[{x:.1,y:.3,w:.3,h:.2}]}),rec('pdf-text',pdf,undefined,{page:1,rotation:0,rects:[{x:.1,y:.3,w:.3,h:.2}]}),rec('pdf-area',pdf,'area',{page:1,rotation:0,rects:[{x:.6,y:.3,w:.2,h:.3}]}),rec('md-text',md,'markdown-highlight'),rec('word-text',word,'office-highlight'),rec('word-area',word,'office-region'),rec('ppt-text',ppt,'office-highlight'),rec('epub-text',epub,'epub-highlight'),rec('epub-area',epub,'epub-region')];
 for(const [v,id,el] of [[md,'md-text','mt'],[word,'word-text','wt'],[ppt,'ppt-text','pt']])v.officeMarkers.set(id,{range:range(q(el),12)});
 word.officeShapes.set('word-area',{box:q('area')});f.ranges.set('epub-text',{a:items[7],r:range(d.getElementById('et'),12)});f.ranges.set('epub-area',{a:items[8]});
 const ws={activeLeaf:md.leaf,getLeavesOfType:()=>[{view:s}],rightSplit:{collapsed:false,containerEl:q('side')}};
 Object.assign(p,{db:{items},views:new Map([[pdf.root,pdf]]),mdViews:new Map([md,word,ppt].map(v=>[v.leaf,v])),epubAdapter:{views:new Map([[epub.leaf,epub]]),imageRect:()=>d.getElementById('image').getBoundingClientRect()},app:{workspace:ws},pathEnabled:()=>true,findView:t=>pdf.body.contains(t)?pdf:null,mdReadingLeaf:l=>p.mdViews.get(l),rotation:()=>pdf.rot,sidebarDocumentPath:l=>l?.view?.file?.path,isEditingNote:()=>false});
 Object.assign(s,{path:md.path,root:q('side'),list:q('list'),locked:false,hiddenId:null,refresh(){const path=p.sidebarPath();if(path!==this.path||!this.list.children.length){this.path=path;this.rebuild()}},rebuild(){this.list.replaceChildren();for(let i=0;i<8;i++){const el=document.createElement('div');el.className='noctilucent-side-item';el.textContent='Earlier annotation';this.list.append(el)}for(const a of items.filter(a=>a.path===this.path&&a.id!==this.hiddenId)){const el=document.createElement('div');el.className='noctilucent-side-item';el.dataset.annotationId=a.id;el.textContent=a.id;this.list.append(el);this.applyNavigationFlash(el,a.id)}this.list.scrollTop=0}});s.rebuild();
 window.markerClicks=0;for(const id of ['marker','mdmarker'])q(id).onclick=()=>markerClicks++;
 p.navigationSyncDocuments();window.original=JSON.stringify(p.db);window.flash=()=>s.list.querySelector('.noctilucent-side-locate')?.dataset.annotationId||null;
 }''',dict(methods=methods,side=side,path=path,areaMethod=area))
 def click_at(x,y): page.mouse.click(x,y)
 def expected(id):
  assert page.evaluate('flash()')==id, (id,page.evaluate('flash()'),page.evaluate('notices'))
 def clear(): page.evaluate('s.clearNavigationFlash()')
 def range_click(view,id):
  r=page.evaluate(f'''()=>{{const b={view}.officeMarkers.get('{id}').range.getBoundingClientRect();return [b.left+8,b.top+b.height/2]}}''');click_at(*r)
 # PDF overlap prefers latest text; area and rotated area; note marker still independently clickable.
 click_at(75,68);expected('pdf-text');assert page.evaluate('s.list.scrollTop')>0;assert page.evaluate('window.scrollY')==0
 clear();click_at(310,85);expected('pdf-area');clear();page.evaluate('pdf.rot=90');click_at(240,120);expected('pdf-area');clear();click_at(75,68);assert page.evaluate('flash()') is None;page.evaluate('pdf.rot=0')
 page.locator('#marker').click();assert page.evaluate('markerClicks')==1 and page.evaluate('flash()') is None
 # Reader range, Word area, PPT and iframe EPUB text and image.
 range_click('md','md-text');expected('md-text');clear();range_click('word','word-text');expected('word-text');clear();click_at(285,445);expected('word-area');clear();range_click('ppt','ppt-text');expected('ppt-text');clear()
 page.frame_locator('#epub').locator('#et').click(position={'x':30,'y':10});expected('epub-text');clear();page.frame_locator('#epub').locator('#image').click();expected('epub-area');clear()
 # No navigation for drag, active tool, marker, modifier, ordinary text, hidden sidebar.
 r=page.evaluate("()=>{const b=md.officeMarkers.get('md-text').range.getBoundingClientRect();return [b.left+8,b.top+b.height/2]}")
 page.mouse.move(*r);page.mouse.down();page.mouse.move(r[0]+70,r[1],steps=5);page.mouse.up();assert page.evaluate('flash()') is None;page.evaluate('getSelection().removeAllRanges()')
 for code,reset in [('md.toolbarState.continuous=true','md.toolbarState.continuous=false'),("p.eraserTarget={kind:'reader'}",'p.eraserTarget=null')]:
  page.evaluate(code);click_at(*r);assert page.evaluate('flash()') is None;page.evaluate(reset)
 page.keyboard.down('Control');click_at(*r);page.keyboard.up('Control');assert page.evaluate('flash()') is None
 page.locator('#mdmarker').click();assert page.evaluate('markerClicks')==2 and page.evaluate('flash()') is None
 page.evaluate("s.root.style.display='none'");click_at(*r);assert page.evaluate('flash()') is None;page.evaluate("s.root.style.display=''")
 page.evaluate("s.locked=true;s.path='paper.pdf';s.rebuild()");click_at(*r);assert page.evaluate('flash()') is None and page.evaluate('s.path')=='paper.pdf';page.evaluate('s.locked=false')
 page.evaluate("s.hiddenId='md-text';s.path='note.md';s.rebuild()");click_at(*r);assert page.evaluate('flash()') is None and page.evaluate('notices.length')==1;page.evaluate('s.hiddenId=null;s.rebuild()')
 click_at(*r);expected('md-text');page.evaluate('s.rebuild()');expected('md-text');page.wait_for_timeout(1600);assert page.evaluate('flash()') is None
 # Normal-motion smooth scrolling and no focus steal; already visible card only flashes.
 page.emulate_media(reduced_motion='no-preference');page.evaluate('s.list.scrollTop=0');click_at(*r);assert page.evaluate('flash()') is None;page.wait_for_function("flash()==='md-text'",timeout=4000);assert page.evaluate('s.list.scrollTop')>0
 assert page.evaluate("!s.root.contains(document.activeElement)");before=page.evaluate('s.list.scrollTop');click_at(*r);expected('md-text');page.wait_for_timeout(200);assert page.evaluate('s.list.scrollTop')==before
 # Force a long (2.1s) animated scroll so the former 1.5s timer would expire before arrival.
 clear();page.evaluate("""()=>{const list=s.list;list.scrollTop=0;const native=list.scrollTo.bind(list);let frame=null;
 window.restoreScroll=()=>{if(frame!==null)cancelAnimationFrame(frame);list.scrollTo=native};
 list.scrollTo=({top,behavior})=>{if(frame!==null)cancelAnimationFrame(frame);frame=null;if(behavior!=='smooth'){native({top,behavior:'instant'});return;}
 const start=performance.now(),from=list.scrollTop;const move=()=>{const t=Math.min(1,(performance.now()-start)/2100);native({top:from+(top-from)*t,behavior:'instant'});frame=t<1?requestAnimationFrame(move):null};frame=requestAnimationFrame(move)};
 }""")
 click_at(*r);assert page.evaluate('flash()') is None
 page.wait_for_timeout(1700);assert page.evaluate('flash()') is None and page.evaluate('s.navigationArrival!==null')
 page.wait_for_function("flash()==='md-text'",timeout=3000)
 assert page.evaluate("s.navigationFlash.until-Date.now() > 1250")
 assert page.evaluate("()=>{const a=s.list.querySelector('.noctilucent-side-locate').getBoundingClientRect(),b=s.list.getBoundingClientRect();return a.top>=b.top-2&&a.bottom<=b.bottom+2}")
 page.wait_for_timeout(1000);expected('md-text');page.wait_for_timeout(600);assert page.evaluate('flash()') is None
 # Superseding an in-flight request must cancel its scroll and never light the old target.
 page.evaluate("s.list.scrollTop=0; s.list.children[1].dataset.annotationId='near'")
 click_at(*r);page.wait_for_timeout(150);page.evaluate("s.revealAnnotation({id:'near',color:'#78B8ED'})");expected('near');page.wait_for_timeout(350);expected('near');assert page.evaluate('s.navigationArrival===null')
 clear();page.evaluate('restoreScroll();s.list.scrollTop=0');click_at(*r);page.evaluate('s.rebuild()');page.wait_for_function("flash()==='md-text'",timeout=4000);assert page.evaluate('s.navigationFlash.until-Date.now()>1250')
 # Cancellation when the target disappears during the scroll.
 clear();page.evaluate('s.list.scrollTop=0');click_at(*r);page.evaluate("s.hiddenId='md-text';s.rebuild()");page.wait_for_timeout(300);assert page.evaluate('flash()===null&&s.navigationArrival===null');page.evaluate('s.hiddenId=null;s.rebuild()')
 clear();page.evaluate('p.app.workspace.rightSplit.collapsed=true');click_at(*r);assert page.evaluate('flash()') is None;page.evaluate('p.app.workspace.rightSplit.collapsed=false')
 assert page.evaluate('JSON.stringify(p.db)===original')
 page.evaluate('p.navigationStop()');click_at(*r);assert page.evaluate('flash()') is None
 print('PASS: real pointer clicks across five reader formats including EPUB iframe, rotated PDF area, overlap, marker isolation, drag and tool guards, sidebar lock/filter/hidden, list-only scroll, flash restoration/expiry, no DB mutation, listener cleanup')
 browser.close()
