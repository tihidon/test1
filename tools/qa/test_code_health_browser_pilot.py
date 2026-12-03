"""Open training pilot: Chromium primitives, not Snail City gameplay or agent evaluation.
Sequential predeclared positive/negative controls. Separate fresh context per case.
Uses the existing pinned CI browser and no additional dependencies.
"""
import json
import unittest
from playwright.sync_api import sync_playwright

ORIGIN = "http://127.0.0.1:18765/"
HTML = "<!doctype html><html><head><meta charset='utf-8'></head><body></body></html>"
DB_HELPER = """async () => {
 const db=await new Promise((ok,bad)=>{const r=indexedDB.open('sc-pilot',1);
 r.onupgradeneeded=()=>r.result.createObjectStore('ops');
 r.onsuccess=()=>ok(r.result);r.onerror=()=>bad(r.error)});
 return db;
}"""


class CodeHealthBrowserPilot(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pw=sync_playwright().start()
        cls.addClassCleanup(cls.pw.stop)
        cls.browser=cls.pw.chromium.launch(headless=True, timeout=15000)
        cls.addClassCleanup(cls.browser.close)
        print("CH-PILOT browser="+cls.browser.version, flush=True)

    def setUp(self):
        self.ctx=self.browser.new_context(service_workers="block")
        self.addCleanup(self.ctx.close)
        self.ctx.set_default_timeout(5000)
        self.ctx.route("**/*", lambda route: route.fulfill(
            status=200, content_type="text/html", body=HTML
        ) if route.request.url==ORIGIN else route.abort())
        self.page=self.ctx.new_page()
        self.page.goto(ORIGIN, wait_until="load", timeout=5000)

    def check(self, script, expected):
        observed=self.page.evaluate(script)
        print("CH-PILOT",self._testMethodName,
              json.dumps({"expected":expected,"observed":observed},sort_keys=True),flush=True)
        self.assertEqual(observed,expected)

    def test_01_same_listener_is_not_duplicate(self):
        self.check("""() => {const x=new EventTarget();let n=0;const f=()=>n++;
            for(let i=0;i<5;i++)x.addEventListener('probe',f);
            x.dispatchEvent(new Event('probe'));return n}""",1)

    def test_02_distinct_listener_accumulates(self):
        self.check("""() => {const x=new EventTarget();let n=0;
            for(let i=0;i<5;i++)x.addEventListener('probe',()=>n++);
            x.dispatchEvent(new Event('probe'));return n}""",5)

    def test_03_listener_cleanup(self):
        self.check("""() => {const x=new EventTarget();let n=0;const f=()=>n++;
            x.addEventListener('probe',f);x.dispatchEvent(new Event('probe'));
            x.removeEventListener('probe',f);x.dispatchEvent(new Event('probe'));return n}""",1)

    def test_04_dynamic_delegation(self):
        self.check("""() => {let n=0;const p=document.createElement('div');
            document.body.append(p);p.addEventListener('click',e=>{if(e.target.matches('button'))n++});
            const b=document.createElement('button');p.append(b);b.click();p.click();return n}""",1)

    def test_05_sequential_raf_cancel(self):
        self.check("""() => new Promise((ok,bad)=>{let n=0;
            const t=setTimeout(()=>bad(Error('RAF timeout')),2000);
            const old=requestAnimationFrame(()=>n+=100);cancelAnimationFrame(old);
            requestAnimationFrame(()=>{n++;clearTimeout(t);ok(n)})})""",1)

    def test_06_parallel_raf_detected(self):
        self.check("""() => new Promise((ok,bad)=>{let n=0;
            const t=setTimeout(()=>bad(Error('RAF timeout')),2000);
            requestAnimationFrame(()=>n++);requestAnimationFrame(()=>n++);
            requestAnimationFrame(()=>{clearTimeout(t);ok(n)})})""",2)

    def test_07_same_canvas_width_write_resets_pixels(self):
        self.check("""() => {const c=document.createElement('canvas');c.width=2;c.height=2;
            const g=c.getContext('2d');g.fillRect(0,0,1,1);
            const before=g.getImageData(0,0,1,1).data[3];c.width=2;
            return [before,g.getImageData(0,0,1,1).data[3]]}""",[255,0])

    def test_08_guarded_canvas_resize_preserves_pixels(self):
        self.check("""() => {const c=document.createElement('canvas');c.width=2;c.height=2;
            const g=c.getContext('2d');g.fillRect(0,0,1,1);
            if(c.width!==2)c.width=2;return g.getImageData(0,0,1,1).data[3]}""",255)

    def test_09_legitimate_css_state_override(self):
        self.check("""() => {const s=document.createElement('style');
            s.textContent='.panel{color:rgb(255,0,0)}.panel.open{color:rgb(0,128,0)}';
            document.head.append(s);const e=document.createElement('div');
            e.className='panel';document.body.append(e);const a=getComputedStyle(e).color;
            e.classList.add('open');return [a,getComputedStyle(e).color]}""",
            ["rgb(255, 0, 0)","rgb(0, 128, 0)"])

    def test_10_css_order_changes_result(self):
        self.check("""() => {const s=document.createElement('style');
            s.textContent='.panel{color:red}.panel{color:blue}';document.head.append(s);
            const e=document.createElement('div');e.className='panel';document.body.append(e);
            const a=getComputedStyle(e).color;s.textContent='.panel{color:blue}.panel{color:red}';
            return [a,getComputedStyle(e).color]}""",["rgb(0, 0, 255)","rgb(255, 0, 0)"])

    def test_11_lifecycle_removes_panel(self):
        self.check("""() => {let e;for(let i=0;i<5;i++){e=document.createElement('div');
            e.className='panel';document.body.append(e);e.remove()}
            return document.querySelectorAll('.panel').length}""",0)

    def test_12_missing_cleanup_accumulates_panel(self):
        self.check("""() => {for(let i=0;i<5;i++){const e=document.createElement('div');
            e.className='panel';document.body.append(e)}return document.querySelectorAll('.panel').length}""",5)

    def test_13_timer_coalescing(self):
        self.check("""() => new Promise(ok=>{let id,n=0;for(let i=0;i<5;i++){
            clearTimeout(id);id=setTimeout(()=>n++,0)}setTimeout(()=>ok(n),60)})""",1)

    def test_14_timer_cleanup(self):
        self.check("""() => new Promise(ok=>{let n=0;const id=setTimeout(()=>n++,0);
            clearTimeout(id);setTimeout(()=>ok(n),60)})""",0)

    def test_15_untrusted_text_remains_text(self):
        self.check("""() => {const e=document.createElement('div');document.body.append(e);
            e.textContent='<b>fixture</b>';return [e.childElementCount,e.textContent]}""",
            [0,"<b>fixture</b>"])

    def test_16_constant_html_is_not_alone_a_security_defect(self):
        self.check("""() => {const e=document.createElement('div');document.body.append(e);
            e.innerHTML='<b>fixed fixture</b>';return [e.childElementCount,e.firstElementChild.tagName,e.textContent]}""",
            [1,"B","fixed fixture"])

    def test_17_idb_commit_survives_reload(self):
        self.check("""async () => {const db=await ("""+DB_HELPER+""")();
            const tx=db.transaction('ops','readwrite');
            await new Promise((ok,bad)=>{tx.oncomplete=ok;tx.onabort=()=>bad(tx.error);
                tx.objectStore('ops').put(42,'op')});db.close();return true}""",True)
        self.page.reload(wait_until="load",timeout=5000)
        self.check("""async () => {const db=await ("""+DB_HELPER+""")();
            const v=await new Promise((ok,bad)=>{const r=db.transaction('ops').objectStore('ops').get('op');
                r.onsuccess=()=>ok(r.result);r.onerror=()=>bad(r.error)});db.close();return v}""",42)

    def test_18_idb_request_success_can_abort(self):
        self.check("""async () => {const db=await ("""+DB_HELPER+""")();
            let success=false;const tx=db.transaction('ops','readwrite');
            await new Promise((ok,bad)=>{tx.onabort=ok;tx.oncomplete=()=>bad(Error('unexpected commit'));
                const r=tx.objectStore('ops').put(42,'op');r.onsuccess=()=>{success=true;tx.abort()}});
            const v=await new Promise((ok,bad)=>{const r=db.transaction('ops').objectStore('ops').get('op');
                r.onsuccess=()=>ok(r.result??null);r.onerror=()=>bad(r.error)});
            db.close();return [success,v]}""",[True,None])

    def test_19_idb_same_key_idempotent_record(self):
        self.check("""async () => {const db=await ("""+DB_HELPER+""")();
            const tx=db.transaction('ops','readwrite');
            await new Promise((ok,bad)=>{tx.oncomplete=ok;tx.onabort=()=>bad(tx.error);
                const s=tx.objectStore('ops');s.put({op:'reward',amount:5},'op');s.put({op:'reward',amount:5},'op')});
            const a=await new Promise((ok,bad)=>{const r=db.transaction('ops').objectStore('ops').getAll();
                r.onsuccess=()=>ok(r.result);r.onerror=()=>bad(r.error)});db.close();return a}""",
            [{"op":"reward","amount":5}])

    def test_20_idb_duplicate_operation_distinct_keys(self):
        self.check("""async () => {const db=await ("""+DB_HELPER+""")();
            const tx=db.transaction('ops','readwrite');
            await new Promise((ok,bad)=>{tx.oncomplete=ok;tx.onabort=()=>bad(tx.error);
                const s=tx.objectStore('ops');s.put({op:'reward',amount:5},'tx1');s.put({op:'reward',amount:5},'tx2')});
            const a=await new Promise((ok,bad)=>{const r=db.transaction('ops').objectStore('ops').getAll();
                r.onsuccess=()=>ok(r.result);r.onerror=()=>bad(r.error)});db.close();
            return [a.filter(v=>v.op==='reward').length,a.reduce((s,v)=>s+v.amount,0)]}""",[2,10])


    def test_21_once_listener(self):
        self.check("""()=>{let n=0;const t=new EventTarget();t.addEventListener('x',()=>n++,{once:true});t.dispatchEvent(new Event('x'));t.dispatchEvent(new Event('x'));return n}""", 1)

    def test_22_abort_signal_listener_cleanup(self):
        self.check("""()=>{let n=0;const t=new EventTarget(),c=new AbortController();t.addEventListener('x',()=>n++,{signal:c.signal});t.dispatchEvent(new Event('x'));c.abort();t.dispatchEvent(new Event('x'));return n}""", 1)

    def test_23_capture_flag_distinguishes_listener(self):
        self.check("""()=>{let n=0;const t=new EventTarget(),f=()=>n++;t.addEventListener('x',f,true);t.addEventListener('x',f,false);t.dispatchEvent(new Event('x'));return n}""", 2)

    def test_24_wrong_capture_flag_does_not_remove(self):
        self.check("""()=>{let n=0;const t=new EventTarget(),f=()=>n++;t.addEventListener('x',f,true);t.removeEventListener('x',f,false);t.dispatchEvent(new Event('x'));return n}""", 1)

    def test_25_mutation_observer_disconnect(self):
        self.check("""async ()=>{let n=0;const e=document.createElement('div');document.body.append(e);const o=new MutationObserver(rs=>n+=rs.length);o.observe(e,{attributes:true});e.setAttribute('data-x','1');await Promise.resolve();o.disconnect();e.setAttribute('data-x','2');await Promise.resolve();return n}""", 1)

    def test_26_mutation_observer_two_updates(self):
        self.check("""async ()=>{let n=0;const e=document.createElement('div');document.body.append(e);const o=new MutationObserver(rs=>n+=rs.length);o.observe(e,{attributes:true});e.setAttribute('data-x','1');await Promise.resolve();e.setAttribute('data-x','2');await Promise.resolve();o.disconnect();return n}""", 2)

    def test_27_resize_observer_disconnect(self):
        self.check("""async ()=>{return await new Promise((ok,bad)=>{const e=document.createElement('div');e.style.cssText='width:10px;height:10px';document.body.append(e);let n=0;const timer=setTimeout(()=>bad(Error('observer timeout')),2000);const o=new ResizeObserver(()=>{n++;o.disconnect();e.style.width='20px';requestAnimationFrame(()=>requestAnimationFrame(()=>{clearTimeout(timer);ok([n,e.getBoundingClientRect().width])}))});o.observe(e)})}""", [1, 20])

    def test_28_hidden_and_invisible_are_not_equivalent(self):
        self.check("""()=>{const e=document.createElement('div');e.style.cssText='width:40px;height:20px;visibility:hidden';document.body.append(e);const a=e.getBoundingClientRect().width;e.style.display='none';return [a,e.getBoundingClientRect().width]}""", [40, 0])

    def test_29_css_variable_inheritance(self):
        self.check("""()=>{const p=document.createElement('div'),e=document.createElement('span');p.style.setProperty('--tone','rgb(10,20,30)');e.style.color='var(--tone)';p.append(e);document.body.append(p);const a=getComputedStyle(e).color;p.style.setProperty('--tone','rgb(40,50,60)');return [a,getComputedStyle(e).color]}""", ["rgb(10, 20, 30)", "rgb(40, 50, 60)"])

    def test_30_specificity_overrides_later_rule(self):
        self.check("""()=>{const s=document.createElement('style');s.textContent='#panel{color:red}.panel{color:blue}';document.head.append(s);const e=document.createElement('div');e.id='panel';e.className='panel';document.body.append(e);return getComputedStyle(e).color}""", "rgb(255, 0, 0)")

    def test_33_removed_element_can_still_have_listener(self):
        self.check("""()=>{const e=document.createElement('button');let n=0;e.addEventListener('click',()=>n++);document.body.append(e);e.remove();e.click();return [e.isConnected,n]}""", [False, 1])

    def test_38_denied_network_with_positive_control(self):
        self.check("""async ()=>{const r=await fetch('/');let denied;try{await fetch('/not-allowed');denied='unexpected success'}catch(e){denied=e.name}return [r.status,denied]}""", [200, "TypeError"])

    def test_39_stale_async_result_rejected(self):
        self.check("""async ()=>{let generation=0,view='';let release;const slow=new Promise(ok=>release=ok);async function load(p){const g=++generation;const v=await p;if(g===generation)view=v}const pending=load(slow);await load(Promise.resolve('new'));release('old');await pending;return view}""", "new")

    def test_40_stale_async_result_overwrites_without_guard(self):
        self.check("""async ()=>{let view='';let release;const slow=new Promise(ok=>release=ok);async function load(p){view=await p}const pending=load(slow);await load(Promise.resolve('new'));release('old');await pending;return view}""", "old")

    def test_43_resize_observer_positive_control(self):
        self.check("""async ()=>{return await new Promise((ok,bad)=>{const e=document.createElement('div');e.style.cssText='width:10px;height:10px';document.body.append(e);const widths=[];const timer=setTimeout(()=>{o.disconnect();bad(Error('observer timeout'))},2000);const o=new ResizeObserver(rs=>{widths.push(rs[0].contentRect.width);if(widths.length===1)e.style.width='20px';else{o.disconnect();clearTimeout(timer);ok(widths)}});o.observe(e)})}""", [10, 20])

    def test_31_keyboard_focus_skips_disabled(self):
        self.page.set_content('<button id="a">A</button><button id="b" disabled>B</button><button id="c">C</button>')
        self.page.locator('#a').focus()
        self.page.keyboard.press('Tab')
        self.check('()=>document.activeElement.id', 'c')

    def test_32_keyboard_activation(self):
        self.page.set_content('<button id="a">A</button>')
        self.page.evaluate("()=>{window.count=0;document.querySelector('#a').addEventListener('click',()=>window.count++)}")
        self.page.locator('#a').focus()
        self.page.keyboard.press('Enter')
        self.check('()=>window.count', 1)

    def test_34_fresh_context_storage_isolation(self):
        self.page.evaluate("()=>localStorage.setItem('fixture','42')")
        other=self.browser.new_context(service_workers="block")
        self.addCleanup(other.close)
        other.route("**/*", lambda r: r.fulfill(status=200,content_type="text/html",body=HTML)
                    if r.request.url==ORIGIN else r.abort())
        page=other.new_page()
        page.goto(ORIGIN,wait_until="load",timeout=5000)
        value=page.evaluate("()=>localStorage.getItem('fixture')")
        print("CH-PILOT",self._testMethodName,json.dumps({"expected":None,"observed":value}),flush=True)
        self.assertIsNone(value)
        self.check("()=>localStorage.getItem('fixture')","42")

    def test_35_idb_atomic_rollback_two_writes(self):
        self.check("""async()=>{const db=await ("""+DB_HELPER+""")();
            const tx=db.transaction('ops','readwrite'),s=tx.objectStore('ops');let completed=0;
            await new Promise((ok,bad)=>{tx.onabort=ok;tx.oncomplete=()=>bad(Error('unexpected commit'));
            s.put(1,'a').onsuccess=()=>completed++;s.put(2,'b').onsuccess=()=>{completed++;tx.abort()}});
            const v=await new Promise((ok,bad)=>{const r=db.transaction('ops').objectStore('ops').getAll();r.onsuccess=()=>ok(r.result);r.onerror=()=>bad(r.error)});
            db.close();return [completed,v]}""", [2,[]])

    def test_36_idb_atomic_commit_two_writes(self):
        self.check("""async()=>{const db=await ("""+DB_HELPER+""")();
            const tx=db.transaction('ops','readwrite'),s=tx.objectStore('ops');
            await new Promise((ok,bad)=>{tx.oncomplete=ok;tx.onabort=()=>bad(tx.error);s.put(1,'a');s.put(2,'b')});
            const v=await new Promise((ok,bad)=>{const r=db.transaction('ops').objectStore('ops').getAll();r.onsuccess=()=>ok(r.result);r.onerror=()=>bad(r.error)});
            db.close();return v}""",[1,2])

    def test_37_idb_duplicate_add_specific_abort(self):
        self.check("""async()=>{const db=await ("""+DB_HELPER+""")();
            const tx=db.transaction('ops','readwrite'),s=tx.objectStore('ops');let first=false,reason='';
            await new Promise((ok,bad)=>{tx.onabort=ok;tx.oncomplete=()=>bad(Error('unexpected commit'));
            s.add(1,'a').onsuccess=()=>first=true;const r=s.add(2,'a');r.onerror=()=>reason=r.error.name});
            const v=await new Promise((ok,bad)=>{const r=db.transaction('ops').objectStore('ops').getAll();r.onsuccess=()=>ok(r.result);r.onerror=()=>bad(r.error)});
            db.close();return [first,reason,v]}""",[True,"ConstraintError",[]])

    def test_41_combined_panel_lifecycle_cleanup(self):
        self.check("""async()=>{const bus=new EventTarget();let hits=0,mutations=0,frames=0;
            for(let i=0;i<20;i++){const c=new AbortController(),e=document.createElement('div');
                e.className='panel';document.body.append(e);
                bus.addEventListener('probe',()=>hits++,{signal:c.signal});
                const o=new MutationObserver(rs=>mutations+=rs.length);o.observe(e,{attributes:true});
                e.setAttribute('data-open','1');await Promise.resolve();
                bus.dispatchEvent(new Event('probe'));
                const raf=requestAnimationFrame(()=>frames++);
                c.abort();o.disconnect();cancelAnimationFrame(raf);e.remove();
                e.setAttribute('data-open','0');await Promise.resolve()}
            bus.dispatchEvent(new Event('probe'));
            await new Promise(ok=>requestAnimationFrame(ok));
            return [hits,mutations,frames,document.querySelectorAll('.panel').length]}""",[20,20,0,0])

    def test_42_combined_panel_lifecycle_missing_cleanup(self):
        self.check("""async()=>{const bus=new EventTarget();let hits=0,mutations=0,frames=0;
            const observers=[];
            for(let i=0;i<20;i++){const e=document.createElement('div');
                e.className='panel';document.body.append(e);
                bus.addEventListener('probe',()=>hits++);
                const o=new MutationObserver(rs=>mutations+=rs.length);o.observe(e,{attributes:true});observers.push(o);
                e.setAttribute('data-open','1');await Promise.resolve();
                bus.dispatchEvent(new Event('probe'));
                requestAnimationFrame(()=>frames++);
                e.setAttribute('data-open','0');await Promise.resolve()}
            bus.dispatchEvent(new Event('probe'));
            await new Promise(ok=>requestAnimationFrame(ok));
            observers.forEach(o=>o.disconnect());
            return [hits,mutations,frames,document.querySelectorAll('.panel').length]}""",[230,40,20,20])

    def test_44_idb_serialized_read_modify_write(self):
        self.check("""async()=>{const db=await ("""+DB_HELPER+""")();
            function inc(){return new Promise((ok,bad)=>{const tx=db.transaction('ops','readwrite'),s=tx.objectStore('ops');
                tx.oncomplete=ok;tx.onabort=()=>bad(tx.error);
                const r=s.get('counter');r.onsuccess=()=>s.put((r.result??0)+1,'counter')})}
            await Promise.all([inc(),inc()]);
            const v=await new Promise((ok,bad)=>{const r=db.transaction('ops').objectStore('ops').get('counter');r.onsuccess=()=>ok(r.result);r.onerror=()=>bad(r.error)});
            db.close();return v}""",2)

    def test_45_css_size_is_not_drawing_buffer_size(self):
        self.check("""()=>{const c=document.createElement('canvas');c.width=40;c.height=20;c.style.cssText='width:20px;height:10px';document.body.append(c);const r=c.getBoundingClientRect();return [r.width,r.height,c.width,c.height]}""", [20, 10, 40, 20])

    def test_46_canvas_state_restore(self):
        self.check("""()=>{const c=document.createElement('canvas');const g=c.getContext('2d');g.save();g.translate(5,7);g.globalAlpha=.5;const a=g.getTransform();g.restore();const b=g.getTransform();return [a.e,a.f,b.e,b.f,g.globalAlpha]}""", [5, 7, 0, 0, 1])

    def test_47_canvas_alpha_not_opaque(self):
        self.check("""()=>{const c=document.createElement('canvas');c.width=2;c.height=1;const g=c.getContext('2d');g.fillStyle='red';g.fillRect(0,0,1,1);return Array.from(g.getImageData(0,0,2,1).data)}""", [255, 0, 0, 255, 0, 0, 0, 0])

    def test_48_png_decode_and_pixels(self):
        self.check("""async ()=>{const c=document.createElement('canvas');c.width=2;c.height=1;const g=c.getContext('2d');g.fillStyle='rgb(0,128,255)';g.fillRect(0,0,2,1);const img=new Image();img.src=c.toDataURL('image/png');await img.decode();g.clearRect(0,0,2,1);g.drawImage(img,0,0);return [img.naturalWidth,img.naturalHeight,...g.getImageData(0,0,1,1).data]}""", [2, 1, 0, 128, 255, 255])

    def test_49_invalid_png_decode_specific_failure(self):
        self.check("""async ()=>{const img=new Image();img.src='data:image/png;base64,AA==';try{await img.decode();return 'unexpected success'}catch(e){return [e.name,img.naturalWidth]}}""", ["EncodingError", 0])

    def test_50_image_bitmap_close_releases_handle(self):
        self.check("""async ()=>{const c=document.createElement('canvas');c.width=2;c.height=3;const b=await createImageBitmap(c);const a=[b.width,b.height];b.close();return [...a,b.width,b.height]}""", [2, 3, 0, 0])

    def test_51_object_url_revoke_with_positive_control(self):
        self.check("""async ()=>{const url=URL.createObjectURL(new Blob(['fixture'],{type:'text/plain'}));const text=await (await fetch(url)).text();URL.revokeObjectURL(url);let reason;try{await fetch(url);reason='unexpected success'}catch(e){reason=e.name}return [text,reason]}""", ["fixture", "TypeError"])

    def test_52_cache_namespace_and_missing_key(self):
        self.check("""async ()=>{const a=await caches.open('qa-a'),b=await caches.open('qa-b');await a.put('/asset',new Response('a'));await b.put('/asset',new Response('b'));const x=await (await a.match('/asset')).text(),y=await (await b.match('/asset')).text();return [x,y,(await a.match('/missing'))===undefined]}""", ["a", "b", True])

    def test_53_http_error_is_a_resolved_fetch(self):
        self.ctx.route("**/fixture-404", lambda r: r.fulfill(status=404, content_type="text/plain", body="fixture missing"))
        self.check("""async ()=>{const r=await fetch('/fixture-404');return [r.status,r.ok,await r.text()]}""", [404, False, "fixture missing"])

    def webgl_check(self, body, expected, extension=None):
        # Capability is checked in the same context as the assertion.
        # Missing WebGL/extension is a reported skip, never a passed GPU test.
        available=self.page.evaluate("""()=>{const c=document.createElement('canvas');
            c.width=4;c.height=4;document.body.append(c);window.qaGL=c.getContext('webgl',{preserveDrawingBuffer:true});
            return Boolean(window.qaGL)}""")
        if not available:
            self.skipTest("BLOCKED: WebGL unavailable on this CI runner")
        if extension and not self.page.evaluate("(name)=>Boolean(window.qaGL.getExtension(name))",extension):
            self.skipTest("BLOCKED: "+extension+" unavailable")
        self.check("async()=>{const gl=window.qaGL;"+body+"}", expected)

    def test_54_webgl_clear_readback(self):
        self.webgl_check("""gl.clearColor(1,0,0,1);gl.clear(gl.COLOR_BUFFER_BIT);
            const p=new Uint8Array(4);gl.readPixels(0,0,1,1,gl.RGBA,gl.UNSIGNED_BYTE,p);
            return [Array.from(p),gl.getError()]""",[[255,0,0,255],0])

    def test_55_webgl_resize_requires_explicit_viewport_update(self):
        self.webgl_check("""const c=gl.canvas;gl.viewport(0,0,4,4);c.width=8;c.height=6;
            const before=Array.from(gl.getParameter(gl.VIEWPORT));gl.viewport(0,0,gl.drawingBufferWidth,gl.drawingBufferHeight);
            return [before,Array.from(gl.getParameter(gl.VIEWPORT)),gl.drawingBufferWidth,gl.drawingBufferHeight]""",
            [[0,0,4,4],[0,0,8,6],8,6])

    def test_56_webgl_texture_lifecycle(self):
        self.webgl_check("""const t=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,t);
            gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,1,1,0,gl.RGBA,gl.UNSIGNED_BYTE,new Uint8Array([1,2,3,255]));
            const before=gl.isTexture(t);gl.bindTexture(gl.TEXTURE_2D,null);gl.deleteTexture(t);
            return [before,gl.isTexture(t),gl.getError()]""",[True,False,0])

    def test_57_webgl_buffer_lifecycle(self):
        self.webgl_check("""const b=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,b);
            gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([0,0,1,1]),gl.STATIC_DRAW);
            const size=gl.getBufferParameter(gl.ARRAY_BUFFER,gl.BUFFER_SIZE),before=gl.isBuffer(b);
            gl.bindBuffer(gl.ARRAY_BUFFER,null);gl.deleteBuffer(b);
            return [size,before,gl.isBuffer(b),gl.getError()]""",[16,True,False,0])

    def test_58_webgl_framebuffer_attachment_control(self):
        self.webgl_check("""const f=gl.createFramebuffer(),t=gl.createTexture();
            gl.bindFramebuffer(gl.FRAMEBUFFER,f);const empty=gl.checkFramebufferStatus(gl.FRAMEBUFFER);
            gl.bindTexture(gl.TEXTURE_2D,t);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,2,2,0,gl.RGBA,gl.UNSIGNED_BYTE,null);
            gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,t,0);
            const full=gl.checkFramebufferStatus(gl.FRAMEBUFFER);gl.bindFramebuffer(gl.FRAMEBUFFER,null);
            gl.deleteFramebuffer(f);gl.deleteTexture(t);
            return [empty===gl.FRAMEBUFFER_INCOMPLETE_MISSING_ATTACHMENT,full===gl.FRAMEBUFFER_COMPLETE,gl.getError()]""",
            [True,True,0])

    def test_59_webgl_shader_valid_and_invalid(self):
        self.webgl_check("""const a=gl.createShader(gl.VERTEX_SHADER),b=gl.createShader(gl.VERTEX_SHADER);
            gl.shaderSource(a,'void main(){gl_Position=vec4(0.0,0.0,0.0,1.0);}');gl.compileShader(a);
            gl.shaderSource(b,'not valid GLSL');gl.compileShader(b);
            const result=[gl.getShaderParameter(a,gl.COMPILE_STATUS),gl.getShaderParameter(b,gl.COMPILE_STATUS),
                Boolean(gl.getShaderInfoLog(b))];gl.deleteShader(a);gl.deleteShader(b);return result""",
            [True,False,True])

    def test_60_webgl_context_loss_event(self):
        self.webgl_check("""return await new Promise((ok,bad)=>{const timer=setTimeout(()=>bad(Error('loss event timeout')),2000);
            gl.canvas.addEventListener('webglcontextlost',e=>{e.preventDefault();clearTimeout(timer);ok(gl.isContextLost())},{once:true});
            gl.getExtension('WEBGL_lose_context').loseContext()})""", True, extension="WEBGL_lose_context")


    # Source-bound component tests: execute the existing renderer module without
    # changing its bytes; synthetic images, not full gameplay or physical GPU.
    def load_project_renderer(self):
        from pathlib import Path
        import hashlib
        source=Path(__file__).resolve().parents[2]/"src/js/block-21.js"
        data=source.read_bytes()
        code=data.decode("utf-8")
        start="modules.renderer=(()=>{"
        stop="modules.sceneManager=(()=>{"
        self.assertEqual(code.count(start),1)
        self.assertEqual(code.count(stop),1)
        a=code.index(start); b=code.index(stop,a)
        module=code[a:b]
        print("CH-SOURCE",self._testMethodName,json.dumps({
            "source_sha256":hashlib.sha256(data).hexdigest(),
            "module_sha256":hashlib.sha256(module.encode()).hexdigest()}),flush=True)
        result=self.page.evaluate("""(source)=>{
            const modules={frames:{frames:{island:{},race:{}}}};
            new Function('modules',source)(modules);
            const c=document.createElement('canvas');document.body.append(c);
            const r=new modules.renderer.Renderer(c);r.resize(8,8,1);window.projectRenderer=r;
            return {backend:r.backend,webgl:Boolean(r.gl)};
        }""",module)
        if not result["webgl"]:
            self.skipTest("BLOCKED: project renderer selected Canvas 2D")
        self.assertEqual(result["backend"],"WebGL 1")

    def test_61_project_renderer_protects_active_and_island_textures(self):
        self.load_project_renderer()
        self.check("""()=>{const r=window.projectRenderer,g=r.gl;
            const image=document.createElement('canvas');image.width=image.height=2;
            for(const k of ['island','active-race','retired-race'])r.upload(k,image);
            r.active='active-race';const t=r.textures.get('retired-race');
            const decisions=['island','active-race','retired-race'].map(k=>r.releaseTexture(k));
            return [decisions,[...r.textures.keys()].sort(),g.isTexture(t),g.getError()]}""",
            [[False,False,True],["active-race","island"],False,0])

    def test_62_project_renderer_sky_restored_after_context_loss(self):
        self.load_project_renderer()
        if not self.page.evaluate("()=>Boolean(window.projectRenderer.gl.getExtension('WEBGL_lose_context'))"):
            self.skipTest("BLOCKED: WEBGL_lose_context unavailable")
        self.check("""async()=>{const r=window.projectRenderer,g=r.gl;
            function art(color){const c=document.createElement('canvas');c.width=c.height=2;
                const x=c.getContext('2d');x.fillStyle=color;x.fillRect(0,0,2,2);return c}
            const island=art('#000000'),sky=art('#00ff00');
            r.images.set('island',island);r.sceneAtlas='island';r.upload('island',island);
            r.skyImages.day=sky;r.uploadSky('day',sky);
            function sample(){const begun=r.begin('island','#000000'),drawn=begun&&r.drawSky('day');
                const pixels=new Uint8Array(4);g.readPixels(4,4,1,1,g.RGBA,g.UNSIGNED_BYTE,pixels);
                return [Boolean(begun),Boolean(drawn),Array.from(pixels)]}
            const before=sample(),old=r.skyTextures.day,ext=g.getExtension('WEBGL_lose_context');
            let lostEvent=false;
            await new Promise((ok,bad)=>{
                const timer=setTimeout(()=>bad(Error('project renderer restore timeout')),5000);
                r.onLoss=()=>{lostEvent=r.lost===true&&g.isContextLost();setTimeout(()=>ext.restoreContext(),150)};
                r.onRestore=()=>{clearTimeout(timer);ok()};ext.loseContext();
            });
            const after=sample();
            return {before,after,lostEvent,restores:r.gpuResets,backend:r.backend,
                freshSky:Boolean(r.skyTextures.day&&r.skyTextures.day!==old&&g.isTexture(r.skyTextures.day)),
                program:g.isProgram(r.program),buffer:g.isBuffer(r.buffer),error:g.getError()};
        }""",{"before":[True,True,[0,255,0,255]],"after":[True,True,[0,255,0,255]],
              "lostEvent":True,"restores":1,"backend":"WebGL 1","freshSky":True,
              "program":True,"buffer":True,"error":0})

    def test_63_project_renderer_resize_guard_and_dpr(self):
        self.load_project_renderer()
        self.check("""()=>{const r=window.projectRenderer,c=r.canvas;
            let writes=0;const observer=new MutationObserver(()=>{});
            observer.observe(c,{attributes:true,attributeFilter:['width','height']});
            r.resize(8,8,1);writes=observer.takeRecords().length;
            r.resize(8,8,2);const changed=observer.takeRecords().length;observer.disconnect();
            return [writes,changed,c.width,c.height,r.width,r.height,r.dpr]}""",[0,2,16,16,8,8,2])

    def test_64_existing_purchase_oracle_rejects_changed_snail_species(self):
        # Actual existing oracle, synthetic committed records only.
        import copy
        from functional_contract import purchase
        a={"saveId":"fixture","revision":3,"level":1,"sliz":1000,"diamonds":10,"tokens":3,
           "eggs":[{"id":"a","kind":0}],"snails":[{"id":"s","species":0,"hp":10}],
           "built":[],"playerName":"QA"}
        b=copy.deepcopy(a);b.update(revision=4,sliz=900);b["eggs"].append({"id":"b","kind":0})
        purchase(a,b) # positive control
        b["snails"][0]["species"]=1
        try:
            purchase(a,b)
        except AssertionError as exc:
            print("CH-ORACLE test_64 rejected:",str(exc),flush=True)
        else:
            self.fail("ORACLE_FALSE_ACCEPT: purchase accepted mutation of existing snail species")

    def test_65_existing_durability_oracle_rejects_duplicate_snail_ids(self):
        import copy
        from functional_contract import durable
        a={"saveId":"fixture","revision":3,"level":1,"sliz":1000,"diamonds":10,"tokens":3,
           "eggs":[{"id":"a","kind":0}],"snails":[{"id":"s","species":0}],
           "built":[],"playerName":"QA"}
        b=copy.deepcopy(a);b["revision"]=4
        durable(a,b) # positive control
        a["snails"].append({"id":"s","species":1});b["snails"].append({"id":"s","species":1})
        try:
            durable(a,b)
        except AssertionError as exc:
            print("CH-ORACLE test_65 rejected:",str(exc),flush=True)
        else:
            self.fail("ORACLE_FALSE_ACCEPT: duplicate snail IDs in both committed snapshots")

if __name__ == "__main__":
    unittest.main(verbosity=2)
