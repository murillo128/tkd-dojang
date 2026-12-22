#!/usr/bin/env python3
"""Check layout, touch scrolling and selection persistence on the bundled screens."""
import argparse
import functools
import http.server
import json
import os
from pathlib import Path
import threading
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
VERSION = '1.4.5'
parser = argparse.ArgumentParser()
parser.add_argument('--browser', default=os.environ.get('TKD_TEST_BROWSER'))
parser.add_argument('--web-root', type=Path, default=ROOT / 'web')
parser.add_argument('--out', type=Path, default=ROOT / 'qa' / f'revision-{VERSION}')
args = parser.parse_args()
args.out.mkdir(parents=True, exist_ok=True)
sizes = [(320,320),(320,400),(320,480),(320,568),(360,640),(360,700),(360,728),
         (375,667),(393,800),(412,890),(430,932),(540,320),(640,320),(800,393),
         (800,600),(800,1024)]
results = []
errors = []

class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *_):
        pass

def bounds(page):
    return page.evaluate("""() => {
        const rect = s => document.querySelector(s).getBoundingClientRect();
        const q = s => document.querySelector(s);
        const fixed = ['.hero','.grade-control','.section-head','.sub-actions','.bottom-dock'];
        const list = q('.category-list');
        const last = rect('.category-card:last-child');
        const track = rect('.category-list');
        const hero = rect('.hero');
        const dock = rect('.bottom-dock');
        const start = rect('[data-action="start"]');
        const label = rect('.dock-note');
        const footerBottom = label.height ? label.bottom : start.bottom;
        return {width:innerWidth,height:innerHeight,
            documentScroll:scrollY, documentHeight:document.scrollingElement.scrollHeight,
            documentWidth:document.scrollingElement.scrollWidth,
            homeHeight:q('.home').scrollHeight, listHeight:list.clientHeight,
            listOverflow:list.scrollHeight-list.clientHeight, listOffset:list.scrollTop,
            listTop:track.top, listBottom:track.bottom, lastTop:last.top, lastBottom:last.bottom,
            headerHeight:hero.height, dockTop:dock.top, bottomGap:innerHeight-footerBottom,
            scrollWidth:list.scrollWidth, clientWidth:list.clientWidth,
            fixed:fixed.map(s=>[rect(s).x, rect(s).y, rect(s).width, rect(s).height]),
            obscured:[...document.querySelectorAll('.home button:not(.category-card)')]
                .filter(b=>b.offsetWidth && b.offsetHeight).filter(b=>{
                    const r=b.getBoundingClientRect();
                    const hit=document.elementFromPoint(r.x+r.width/2,r.y+r.height/2);
                    return !hit || !b.contains(hit) || r.top<0 || r.left<0 || r.bottom>innerHeight+1 || r.right>innerWidth+1;
                }).map(b=>b.dataset.action)};
    }""")

def swipe(page, selector):
    box = page.locator(selector).bounding_box()
    x = round(box['x'] + box['width'] * .6)
    y = round(box['y'] + box['height'] * .85)
    cdp = page.context.new_cdp_session(page)
    def touch(kind, top):
        points = [] if kind == 'touchEnd' else [{'x':x, 'y':top}]
        cdp.send('Input.dispatchTouchEvent', {'type':kind, 'touchPoints':points})
    touch('touchStart', y)
    for i in range(1, 11):
        touch('touchMove', round(y - box['height']*.68*i/10))
        page.wait_for_timeout(16)
    touch('touchEnd', 0)
    page.wait_for_timeout(350)
    cdp.detach()

def check_sizes(page, saved):
    for w,h in sizes:
        page.set_viewport_size({'width':w,'height':h})
        page.locator('.category-list').evaluate('el=>el.scrollTop=0')
        b=bounds(page)
        assert page.locator('.brand small').evaluate(
            'el => el.offsetHeight <= Math.ceil(parseFloat(getComputedStyle(el).lineHeight))'), (w, h)
        assert not b['obscured'], b
        assert b['documentHeight']<=h+1 and b['homeHeight']<=h+1 and b['documentWidth']<=w+1, b
        assert b['scrollWidth']<=b['clientWidth']+1 and b['listHeight']>=53, b
        assert 0<=b['bottomGap']<=13, b
        assert b['headerHeight']<=170, b
        if w<h:
            assert b['listBottom']<=b['dockTop'], b
        if (w,h) in [(393,800),(412,890),(360,640),(360,700),(320,568)]:
            assert b['listOverflow']==0, b
        if (w,h)==(320,480):
            assert b['listOverflow']>0, b
        page.locator('.category-list').evaluate('el=>el.scrollTop=el.scrollHeight')
        after=bounds(page)
        assert after['listOffset']==b['listOverflow'] and after['fixed']==b['fixed'], after
        assert after['lastTop']>=after['listTop']-1 and after['lastBottom']<=after['listBottom']+1, after
        assert after['documentScroll']==0, after
        page.locator('.category-card').last.tap()
        assert page.locator('.btn-count').text_content()=='51'
        assert bounds(page)['listOffset']==after['listOffset'], b
        page.locator('.category-card').last.tap()
        assert page.locator('.btn-count').text_content()=='74'
        page.locator('[data-grade="2"]').tap()
        assert bounds(page)['listOffset']==after['listOffset'], b
        page.locator('[data-grade="3"]').tap()
        assert bounds(page)['fixed']==b['fixed'], b
        results.append(dict(savedSession=saved,**{k:b[k] for k in ['width','height','listHeight','listOverflow','bottomGap','headerHeight']}))
        print('PASS',w,h,'saved' if saved else 'new',flush=True)

server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(QuietHandler,directory=str(args.web_root)))
threading.Thread(target=server.serve_forever,daemon=True).start()
try:
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=args.browser,args=['--no-sandbox','--disable-dev-shm-usage'])
        page=browser.new_page(viewport={'width':393,'height':800},has_touch=True,is_mobile=True,reduced_motion='reduce')
        page.on('pageerror',lambda error:errors.append(str(error)))
        page.set_default_timeout(5000)
        page.add_init_script("localStorage.setItem('dojang3.teacher', JSON.stringify('bear'))")
        page.goto('http://127.0.0.1:%s/' % server.server_port)
        assert page.locator('.category-card').count()==4
        assert page.locator('.timing-panel').count()==0
        assert 'Un paso más' not in page.locator('.home').inner_text()
        check_sizes(page,False)
        page.evaluate("""() => {
            localStorage.setItem('dojang3.session',JSON.stringify({deck:TKD_DATA.techniques.map(t=>t.id),
                index:30,answers:[],delay:5,remainingMs:2200}));
            localStorage.setItem('dojang3.progress',JSON.stringify(Object.fromEntries(
                TKD_DATA.techniques.slice(0,30).map(t=>[t.id,{status:'review'}]))));
        }""")
        page.reload()
        assert page.locator('.review-link').is_visible() and page.locator('.resume-banner').is_visible()
        check_sizes(page,True)
        page.set_viewport_size({'width':320,'height':480})
        page.locator('.category-list').evaluate('el=>el.scrollTop=0')
        before=bounds(page)
        swipe(page,'.category-list')
        moved=bounds(page)
        assert moved['listOffset']>0 and moved['documentScroll']==0 and moved['fixed']==before['fixed'], moved
        page.locator('[data-action="settings"]').tap()
        page.locator('[data-delay="10"]').tap()
        page.locator('[data-action="close-modal"]').tap()
        assert '10 s' in page.locator('.dock-note').inner_text() or not page.locator('.dock-note').is_visible()
        assert bounds(page)['listOffset']==moved['listOffset']
        page.locator('[data-action="catalog"]').tap()
        assert page.locator('.reference-row').count()==74
        for w,h in [(320,480),(393,800),(800,393),(360,302),(640,190)]:
            page.set_viewport_size({'width':w,'height':h})
            catalog=page.evaluate("""() => {
                const list=document.querySelector('.reference-list');
                const fixed=()=>['.page-header','.reference-controls','.result-count'].map(s=>document.querySelector(s).getBoundingClientRect().top);
                list.scrollTop=0;
                const before=fixed();
                list.scrollTop=list.scrollHeight;
                const last=list.lastElementChild.getBoundingClientRect();
                return {before,after:fixed(),offset:list.scrollTop,global:scrollY,docHeight:document.scrollingElement.scrollHeight,
                    lastBottom:last.bottom,visible:list.clientHeight};
            }""")
            assert catalog['offset']>0 and catalog['before']==catalog['after'] and catalog['global']==0, catalog
            assert catalog['docHeight']<=h+1 and catalog['lastBottom']<=h+1 and catalog['visible']>=56, catalog
        page.set_viewport_size({'width':320,'height':480})
        page.locator('.reference-row').last.tap()
        assert page.locator('#modal-title').inner_text()=='An Palmok Kumgang Momtong Maki'
        page.locator('[data-action="close-modal"]').tap()
        assert page.locator('.reference-list').evaluate('el=>el.scrollTop')>0
        page.locator('[data-filter="posiciones"]').tap()
        assert page.locator('.reference-row').count()==13
        assert page.locator('.reference-list').evaluate('el=>el.scrollTop')==0
        page.locator('[data-action="home"]').tap()
        assert bounds(page)['listOffset']==moved['listOffset']
        page.locator('[data-action="start-review"]').tap()
        assert '30' in page.locator('.practice-heading').inner_text()
        assert not errors,errors
        browser.close()
        (args.out/'home-verification.json').write_text(json.dumps({
            'appVersion':VERSION,'environment':'Chromium mobile emulation with touch input','cases':results,
            'touchSwipe':True,'catalogViewportChecks':5,'settingsAndCatalogPreserveListOffset':True,
            'pendingPractice':True,'javascriptErrors':errors},indent=2)+'\n')
        print('PASS',len(results),'layouts, touch scrolling, settings, catalog and pending practice')
finally:
    server.shutdown()
