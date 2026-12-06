from pathlib import Path
from playwright.sync_api import sync_playwright
import os
s=Path('src/main.template.js').read_text(); methods=s[s.index(' bindCompactToolbarDrag('):s.index(' cycleToolbarDisplay(')]
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ.get('CHROMIUM','/usr/bin/chromium'),args=['--no-sandbox']); page=b.new_page()
 for kind in ['pdf','markdown','office','pptx','epub']:
  page.close();page=b.new_page()
  page.set_content('<div id="root" style="position:relative;width:400px;height:300px"><div id="bar" style="position:absolute;left:100px;top:100px;width:40px;height:40px"><button style="width:40px;height:40px"><svg width="20" height="20"><path d="M0 0L20 20" stroke="black"/></svg></button></div></div>')
  page.evaluate('''([methods,kind])=>{const P=eval('(class {'+methods+'})'); const p=new P();window.p=p;p.db={items:[{id:'keep'}]};p.saved=0;p.save=()=>p.saved++;const root=document.querySelector('#root'),bar=document.querySelector('#bar'),handle=bar.firstChild;window.st={layout:'compact'};p.toolbarState=()=>st;window.clicks=0;handle.onclick=()=>{clicks++;st.layout='vertical'};p.bindCompactToolbarDrag(handle,bar,{root},kind==='pdf'?'pdf':'reader')}''',[methods,kind]);
  button=page.locator('button'); r=button.bounding_box(); x=r['x']+20;y=r['y']+20
  page.mouse.move(x,y);page.mouse.down();page.mouse.move(x+2,y+2);page.mouse.up();assert page.evaluate('clicks')==1;assert page.evaluate('p.saved')==0
  page.evaluate("st.layout='compact'");page.mouse.move(x,y);page.mouse.down();page.mouse.move(x+70,y+50,steps=5);page.mouse.up();assert page.evaluate('clicks')==1;assert page.evaluate('st.layout')=='compact';assert page.evaluate('p.saved')==1;assert page.evaluate('document.querySelector("#bar").offsetLeft')==170;assert page.evaluate('p.db.items[0].id')=='keep';assert page.evaluate('p.db.'+('pos' if kind=='pdf' else 'mdToolbarPos'))=={'x':170,'y':150}
  r=button.bounding_box();page.mouse.move(r['x']+20,r['y']+20);page.mouse.down();page.mouse.move(650,450,steps=5);page.mouse.up();assert page.evaluate('document.querySelector("#bar").offsetLeft')==360;assert page.evaluate('document.querySelector("#bar").offsetTop')==260;assert page.evaluate('clicks')==1
  button.click();assert page.evaluate('clicks')==2
  page.evaluate("st.layout='compact'");button.focus();page.keyboard.press('Enter');assert page.evaluate('clicks')==3
  print('PASS:',kind,'click, jitter, drag, bounds, persistence, keyboard')
 b.close()
