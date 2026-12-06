"""Run with Python Playwright and Chromium; no Obsidian runtime needed."""
import base64, io, os, json, sys
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
src=(root/'src/main.template.js').read_text()
methods=src[src.index(' officeCaptureError('):src.index('\n officeChange(')]
html='''<style>body{margin:0} #panel{position:relative;width:400px;height:200px;background:white;font:20px Arial;color:black;transform:scale(.75);transform-origin:top left} #panel table{border-collapse:collapse;position:absolute;left:10px;top:90px;width:120px;height:50px} td{background:#008000;border:1px solid black} .noctilucent-office-area{position:absolute;inset:0;background:#ff00ff} #panel .generated::before{content:"";display:block;width:20px;height:15px;background:#00ffff} </style><div id="panel"><div style="position:absolute;left:10px;top:10px">Office capture text</div><table><tr><td>table</td><td>cell</td></tr></table><svg width="100" height="70" viewBox="0 0 100 70" style="position:absolute;left:200px;top:20px"><rect width="100" height="70" fill="#ff0000"/><text x="10" y="20" fill="white">chart</text></svg><canvas width="40" height="40" style="position:absolute;left:320px;top:100px;width:40px;height:40px"></canvas><img style="position:absolute;left:200px;top:110px;width:50px;height:40px"><div class="generated" style="position:absolute;left:10px;top:160px"></div><div class="noctilucent-office-area"></div></div>'''
with sync_playwright() as p:
 browser=p.chromium.launch(executable_path=os.getenv('CHROMIUM','/usr/bin/chromium'),args=['--no-sandbox'])
 page=browser.new_page();page.set_content(html)
 page.evaluate('''async()=>{let c=document.querySelector('canvas');c.getContext('2d').fillStyle='#0000ff';c.getContext('2d').fillRect(0,0,40,40);let a=document.createElement('canvas');a.width=50;a.height=40;a.getContext('2d').fillStyle='#ffff00';a.getContext('2d').fillRect(0,0,50,40);let img=document.querySelector('img');img.src=a.toDataURL();await img.decode();}''')
 page.evaluate('''(methods)=>{window.T=x=>x;window.noctilucentLocale='en';window.P=eval('(class {'+methods+'})');window.plugin=new P();}''',methods)
 def crop(selector,q):
  result=page.evaluate('''async ({selector,q})=>{let el=document.querySelector(selector);let b=await plugin.officeRegionBlob({el},q);return await plugin.officeCaptureData(window,b)}''',{'selector':selector,'q':q})
  return Image.open(io.BytesIO(base64.b64decode(result.split(',')[1]))).convert('RGB')
 img=crop('#panel',dict(x=0,y=0,w=1,h=1)); print('full size',img.size,'pixels',[img.getpixel(pt) for pt in [(1500,300),(1950,720),(1350,750),(90,815),(2370,1170)]])
 assert img.size==(2400,1200)
 for pt, color in [((1500,300),(255,0,0)),((1950,720),(0,0,255)),((1350,750),(255,255,0)),((90,815),(0,128,0)),((2370,1170),(255,255,255)),((90,990),(0,255,255))]:assert img.getpixel(pt)==color,(pt,img.getpixel(pt),color)
 assert any(max(img.getpixel((x,y)))<100 for x in range(60,1140) for y in range(60,195)), 'text missing'
 part=crop('#panel',dict(x=.5,y=.1,w=.25,h=.35));assert part.size==(600,420);assert part.getpixel((300,300))==(255,0,0)
 direct=crop('img',dict(x=.2,y=.25,w=.4,h=.5));assert direct.size==(20,20);assert direct.getpixel((10,10))==(255,255,0)
 table=crop('table',dict(x=0,y=0,w=1,h=1));assert table.getpixel((10,10))==(0,128,0)
 assert page.locator('.noctilucent-office-area').count()==1
 # Real high-DPI text comparison against Chromium's device-scale screenshot.
 # Use an untransformed layout with tiny text and thin vector lines.
 ref=browser.new_page(viewport={'width':300,'height':160},device_scale_factor=6)
 ref.set_content('<style>body{margin:0}</style><div id="detail" style="position:relative;width:200px;height:80px;background:white;color:black;font:9px Arial"><div style="position:absolute;left:5px;top:5px">Prevention science: randomized controlled trials</div><svg width="120" height="28" style="position:absolute;left:5px;top:30px"><path d="M1 3 L118 25 M1 25 L118 3" stroke="black" stroke-width=".35" fill="none"/></svg></div>')
 ref.evaluate('(methods)=>{window.T=x=>x;window.noctilucentLocale="en";window.P=eval("(class {"+methods+"})");window.plugin=new P();}',methods)
 def detail(preferred):
  data=ref.evaluate('''async preferred=>{const original=plugin.officeCaptureAttempts.bind(plugin);plugin.officeCaptureAttempts=(w,h)=>original(w,h,preferred);try{return await plugin.officeCaptureData(window,await plugin.officeRegionBlob({el:document.querySelector('#detail')},{x:0,y:0,w:1,h:1}));}finally{plugin.officeCaptureAttempts=original;}}''',preferred)
  return Image.open(io.BytesIO(base64.b64decode(data.split(',')[1]))).convert('RGB')
 high=detail(6);low=detail(2);reference=Image.open(io.BytesIO(ref.locator('#detail').screenshot())).convert('RGB')
 assert high.size==reference.size==(1200,480) and low.size==(400,160)
 from PIL import ImageChops, ImageStat
 def error(im):return sum(ImageStat.Stat(ImageChops.difference(im,reference)).mean)/3
 high_error=error(high);low_error=error(low.resize(high.size,Image.Resampling.BICUBIC))
 print('6x high-DPI reference mean absolute error',round(high_error,3),'2x bicubic',round(low_error,3))
 assert high_error<low_error, 'high-resolution render did not improve reference fidelity'
 ref.close()
 # Very long panel: target is small and should not inherit the full-panel pixel budget.
 page.evaluate('''()=>{let el=document.createElement('div');el.id='long';el.style.cssText='position:relative;width:1000px;height:12000px;background:white';let marker=document.createElement('div');marker.style.cssText='position:absolute;left:400px;top:6000px;width:200px;height:100px;background:rgb(17,34,51)';el.append(marker);document.body.append(el)}''')
 long=crop('#long',dict(x=.4,y=.5,w=.2,h=100/12000));assert long.size==(1200,600) and long.getpixel((600,300))==(17,34,51)
 # Adaptive cap, bounded retry, and no upsampling of original raster assets.
 sizes=page.evaluate('''()=>[[600,400],[2400,3200],[100,100],[100000,100000]].map(([w,h])=>plugin.officeCaptureAttempts(w,h))''')
 assert sizes[0][0]['width']==3600 and sizes[0][0]['height']==2400
 for seq in sizes:
  assert 1<=len(seq)<=4 and all(x['width']<=8192 and x['height']<=8192 and x['width']*x['height']<=24000000 for x in seq)
  assert all(a['scale']>b['scale'] for a,b in zip(seq,seq[1:]))
 fallback=page.evaluate('''async()=>{let original=plugin.officeCapturePng.bind(plugin),calls=[];plugin.officeCapturePng=async c=>{calls.push([c.width,c.height]);if(calls.length===1)throw Error('simulated encoding failure');return original(c);};try{let b=await plugin.officeRegionBlob({el:document.querySelector('#panel')},{x:.5,y:.1,w:.25,h:.35});return {calls,size:b.size};}finally{plugin.officeCapturePng=original;}}''')
 assert fallback['calls']==[[600,420],[400,280]] and fallback['size']>0, fallback
 all_fail=page.evaluate('''async()=>{let original=plugin.officeCapturePng.bind(plugin),calls=0;plugin.officeCapturePng=async()=>{calls++;throw Error('simulated encoding failure')};try{await plugin.officeRegionBlob({el:document.querySelector('#panel')},{x:.5,y:.1,w:.25,h:.35});return {calls,failed:false};}catch(e){return {calls,failed:true};}finally{plugin.officeCapturePng=original;}}''')
 assert all_fail=={'calls':4,'failed':True},all_fail
 print('PASS: adaptive limits, tall-panel viewport crop, high-DPI fidelity, bounded fallback')
 # Simulate existing plugin view/clipboard bindings; capture itself is real Chromium.
 saved_path=os.getenv('NOCTILUCENT_TEST_DATA');a=None
 if saved_path:
  data=json.loads(Path(saved_path).read_text());a=next(x for x in data['items'] if x.get('type')=='office-region')
 else:a={'id':'fixture','type':'office-region','path':'fixture.pptx','officeAnchor':{'index':0},'officeRect':{'x':.5,'y':.1,'w':.25,'h':.35},'note':'original'}
 result=page.evaluate('''async a=>{let el=document.querySelector('#panel'),v={path:a.path,body:el,leaf:{}};let original=JSON.stringify(a);plugin.db={items:[a]};plugin.mdViews=new Map([[v.leaf,v]]);plugin.pathEnabled=()=>true;plugin.mdReadingLeaf=()=>v;plugin.officeResolve=()=>({el});window.Notice=class{constructor(t){window.notice=t}};let writes=[];window.ClipboardItem=class{constructor(map){this.map=map;this.types=Object.keys(map)}async getType(t){return this.map[t]}};Object.defineProperty(navigator,'clipboard',{configurable:true,value:{write:async items=>{writes.push(Object.fromEntries(await Promise.all(items[0].types.map(async t=>[t,t==='image/png'?(await items[0].getType(t)).size:await (await items[0].getType(t)).text()]))));}}});await plugin.officeCopy(a,false);await plugin.officeCopy(a,true);let stable=JSON.stringify(a)===original;plugin.officeResolve=()=>null;plugin.officeJump=async()=>{};plugin.mdRefresh=()=>{};await plugin.officeCopy(a,false);return {writes,stable,notice:window.notice}}''',a)
 assert result['stable'] and len(result['writes'])==2 and result['writes'][0]['image/png']>0
 assert 'data:image/png;base64,' in result['writes'][1]['text/html'] and result['writes'][1]['text/plain']==a.get('note','')
 assert f'width="{round(a["officeRect"]["w"]*400)}"' in result['writes'][1]['text/html']
 assert f'height="{round(a["officeRect"]["h"]*200)}"' in result['writes'][1]['text/html']
 assert '無法複製圖片' in result['notice']
 print('PASS: both clipboard modes (mock clipboard), stored anchor rectangle, data unchanged, missing source does not write clipboard')
 try:crop('#panel',dict(x=.8,y=.8,w=.3,h=.3));raise AssertionError('invalid region accepted')
 except Exception as e:assert '區域不在畫布內' in str(e)
 browser.close()
print('PASS: Chromium full-panel rasterization, text, table, SVG, Canvas, image, exact crop at viewer zoom, overlay excluded, direct image, invalid rectangle')
