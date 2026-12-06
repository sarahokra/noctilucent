"""Chromium tests for shared note editor keyboard behavior (mock Obsidian host)."""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright
src=(Path(__file__).resolve().parents[1]/'src/main.template.js').read_text()
methods=src[src.index(' changePreference('):src.index('\n scan(){',src.index(' changePreference('))]
with sync_playwright() as p:
 browser=p.chromium.launch(executable_path=os.getenv('CHROMIUM','/usr/bin/chromium'),args=['--no-sandbox'])
 page=browser.new_page()
 page.set_content('<div id="host"></div>')
 page.evaluate('''methods=>{window.T=x=>x;window.clone=x=>JSON.parse(JSON.stringify(x));window.Notice=class{};window.P=eval('(class {'+methods+'})');window.setup=(mode='newline',kind='pdf')=>{let p=window.plugin=new P();let a={id:'a',type:kind,note:'',created:1,modified:1};Object.assign(p,{db:{items:[a]},pref:{auto:false,delay:500,button:true,status:true,enterAction:mode},rev:0,savedRev:0,renderRev:0,sideRev:0,writing:null,saveError:false,editors:new Map(),pendingNoteUI:new Set(),views:new Map(),mdViews:new Map(),scan(){},refreshSidebars(){},saveData:async s=>{if(p.fail)throw Error('test save failure');if(p.gate)await p.gate;p.persisted=clone(s)}});let host=document.querySelector('#host');host.replaceChildren();let card=document.createElement('div');let ta=document.createElement('textarea');card.append(ta);host.append(card);window.ta=ta;window.ui=p.bindEditor(ta,a,card,()=>{p.releaseEditors(card);card.remove()});ta.focus();return p;};}''',methods)
 for kind in ['pdf','sticky-note','area','markdown-highlight','office-highlight','office-note','office-region','epub-highlight','epub-note','epub-region']:
  page.evaluate('kind=>setup("finish",kind)',kind)
  page.keyboard.insert_text('批註')
  page.keyboard.press('Shift+Enter');page.keyboard.insert_text('第二行')
  assert page.locator('textarea').input_value()=='批註\n第二行'
  page.keyboard.press('Enter');page.wait_for_selector('textarea',state='detached')
  assert page.evaluate('plugin.persisted.items[0].note')=='批註\n第二行'
 print('PASS: finish, Shift+Enter, persisted multiline note across 10 annotation types')
 page.evaluate('setup()');page.keyboard.insert_text('one');page.keyboard.press('Enter');page.keyboard.insert_text('two')
 assert page.locator('textarea').input_value()=='one\ntwo'
 page.locator('button').click();page.wait_for_selector('textarea',state='detached');assert page.evaluate('plugin.persisted.items[0].note')=='one\ntwo'
 print('PASS: default newline and Save close')
 page.evaluate('setup("finish")');page.keyboard.insert_text('中文');page.evaluate('''()=>{ta.dispatchEvent(new CompositionEvent('compositionstart',{bubbles:true}));let e=new KeyboardEvent('keydown',{key:'Enter',bubbles:true,cancelable:true,isComposing:true});ta.dispatchEvent(e);if(e.defaultPrevented)throw Error('IME Enter suppressed');ta.dispatchEvent(new CompositionEvent('compositionend',{bubbles:true}));let e2=new KeyboardEvent('keydown',{key:'Enter',keyCode:229,bubbles:true,cancelable:true});ta.dispatchEvent(e2);if(e2.defaultPrevented)throw Error('IME 229 suppressed');}''');assert page.locator('textarea').count()==1
 page.keyboard.press('Enter');page.wait_for_selector('textarea',state='detached');assert page.evaluate('plugin.persisted.items[0].note')=='中文'
 print('PASS: IME composition and legacy keyCode 229')
 page.evaluate('setup("finish");plugin.fail=true');page.keyboard.insert_text('keep');page.keyboard.press('Enter');page.wait_for_function('plugin.saveError&&!ui.manualPending');assert page.locator('textarea').input_value()=='keep';page.evaluate('plugin.fail=false');page.keyboard.press('Enter');page.wait_for_selector('textarea',state='detached');assert page.evaluate('plugin.persisted.items[0].note')=='keep'
 print('PASS: save failure retains card and retry works')
 page.evaluate('setup("finish");void (plugin.gate=new Promise(r=>window.release=r))');page.keyboard.insert_text('first');page.keyboard.press('Enter');page.keyboard.insert_text(' second');page.evaluate('release()');page.wait_for_function('!ui.manualPending');assert page.locator('textarea').input_value()=='first second';page.keyboard.press('Enter');page.wait_for_selector('textarea',state='detached');assert page.evaluate('plugin.persisted.items[0].note')=='first second'
 print('PASS: edits during pending save do not close newer draft')
 page.evaluate('setup();plugin.changePreference("enterAction","finish")');page.keyboard.insert_text('live');page.keyboard.press('Enter');page.wait_for_selector('textarea',state='detached');assert page.evaluate('plugin.persisted.savePreferences.enterAction')=='finish'
 page.evaluate('setup("finish")');page.keyboard.insert_text('shortcut');page.keyboard.press('Control+s');page.wait_for_function('plugin.persisted?.items[0].note==="shortcut"');assert page.locator('textarea').count()==1
 print('PASS: immediate setting change, persisted preference, existing Ctrl+S behavior')
 browser.close()
