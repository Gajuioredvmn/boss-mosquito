"""假裝成新舊 iPhone 和 Android，量喇叭那端真的有沒有訊號。執行 python tools/check_iphone.py [網址] [three.min.js]。"""
import functools,time,sys
from playwright.sync_api import sync_playwright
print=functools.partial(print,flush=True)
URL=sys.argv[1] if len(sys.argv)>1 else 'http://127.0.0.1:8000/'
T3=open(sys.argv[2],'rb').read() if len(sys.argv)>2 else None
UA='Mozilla/5.0 (iPhone; CPU iPhone OS 18_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.5 Mobile/15E148 Safari/604.1'
AND='Mozilla/5.0 (Linux; Android 15; ASUSAI2501) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0 Mobile Safari/537.36'
INIT="""(sess)=>{localStorage.slapPro=JSON.stringify({boss:1,zz:1,loud:1,uncle:1,bus:1,sing:1,aunt:1});window.__log=[];window.__ctx=[];window.__aud=[];
if(sess){let v='auto';Object.defineProperty(navigator,'audioSession',{value:{get type(){return v},set type(x){v=x;window.__log.push('session '+x)}}})}
const C=window.AudioContext;window.AudioContext=class extends C{constructor(...a){super(...a);window.__log.push('new');window.__ctx.push(this);const an=this.__an=this.createAnalyser();an.fftSize=2048;an.__m=1;this.__c=1;co.call(an,this.destination)}get state(){return this.__fs||super.state}get currentTime(){return this.__ft??super.currentTime}resume(){window.__log.push('resume');return this.__fs?new Promise(()=>{}):super.resume()}};
const co=AudioNode.prototype.connect;AudioNode.prototype.connect=function(d,...a){const c=this.context;return co.call(this,c.__an&&d===c.destination&&!this.__m?c.__an:d,...a)};
const O=window.Audio;window.Audio=function(...a){const o=new O(...a);window.__aud.push(o);return o};
let hid=false;Object.defineProperty(document,'hidden',{get:()=>hid});window.__hide=x=>{hid=x;document.dispatchEvent(new Event('visibilitychange'))};
window.__rms=()=>{const c=window.__ctx.at(-1);if(!c||c.state!=='running')return 0;const b=new Float32Array(2048);c.__an.getFloatTimeDomainData(b);return Math.sqrt(b.reduce((s,x)=>s+x*x,0)/2048)}}"""
bad=0
def chk(n,c,x=''):
    global bad; bad+=not c; print('OK ' if c else 'NG ',n,x)
with sync_playwright() as p:
    b=p.chromium.launch(args=["--use-angle=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"])   # 不開自動播放，跟手機一樣要手指碰
    def op(ua,sess):
        c=b.new_context(viewport={'width':300,'height':585},device_scale_factor=.4,has_touch=True,is_mobile=True,user_agent=ua,service_workers='block'); pg=c.new_page(); pg.errs=[]
        pg.add_init_script(f"({INIT})({'true' if sess else 'false'})")
        pg.route('**/*',lambda r:(r.fulfill(status=200,content_type='application/javascript',body=T3) if T3 else r.continue_()) if 'three.min.js' in r.request.url else r.continue_() if r.request.url.startswith((URL,'blob:','data:')) else r.abort())
        pg.on('pageerror',lambda e:pg.errs.append(str(e)[:300])); pg.goto(URL); pg.wait_for_function('()=>window.__t',timeout=40000); pg.wait_for_timeout(1500); return pg
    def loud(pg,t=5):   # 這段時間裡最大聲
        m=0; t0=time.time()
        while time.time()-t0<t: m=max(m,pg.evaluate('()=>window.__rms()')); pg.wait_for_timeout(40)
        return round(m,4)
    def start(pg):
        pg.touchscreen.tap(150,200); t0=time.time()
        while time.time()-t0<25:
            if pg.evaluate("()=>window.__t.mode")=='play': pg.evaluate("()=>{setInterval(()=>{const S=window.__t.S;S.bowl=3;S.hp=Math.min(S.hp,50)},100)}"); return True
            if pg.evaluate("()=>window.__t.mode")=='pro': pg.evaluate("()=>window.__t.skip()")
            pg.wait_for_timeout(200)
    def voice(pg,t=14):   # 等他開口
        t0=time.time()
        while time.time()-t0<t:
            if pg.evaluate("()=>!!window.__t.vo"): return round(time.time()-t0,1)
            pg.wait_for_timeout(60)
    st="()=>({n:window.__ctx.length,s:window.__ctx.map(c=>c.state),mode:window.__t.mode,pau:window.__t.pau,ses:navigator.audioSession&&navigator.audioSession.type,aud:window.__aud.map(a=>!a.paused)})"
    print('— 新 iPhone（有 audioSession）'); pg=op(UA,True)
    chk('還沒碰之前：不搶別的 App 的聲音',pg.evaluate("()=>window.__log.length")==0,pg.evaluate("()=>window.__log")); ok=start(pg)
    L=pg.evaluate("()=>window.__log"); chk('手指一碰：先改成跟影片同一類，才開聲音',L[:2]==['session playback','new'],L[:4]); chk('開打，喇叭有聲音',ok and loud(pg)>.005,pg.evaluate(st)); chk('他有開口',voice(pg) is not None)
    pg.evaluate("()=>window.__hide(true)"); pg.wait_for_timeout(500); s=pg.evaluate(st); chk('切出去：停住、遊戲暫停',s['s'][-1]=='suspended' and s['pau'],s)
    pg.wait_for_timeout(600); pg.evaluate("()=>window.__hide(false)"); pg.wait_for_timeout(300); pg.tap('#s [data-a=ok]'); pg.wait_for_timeout(2200); s=pg.evaluate(st); chk('回來按「繼續打」：整組重開，舊的關掉',s['n']==2 and s['s']==['closed','running'] and not s['pau'],s); chk('　　喇叭有聲音',loud(pg)>.005); chk('　　他有開口',voice(pg) is not None)
    pg.evaluate("()=>{const c=window.__ctx.at(-1);c.__ft=c.currentTime}"); pg.wait_for_timeout(2600); pg.touchscreen.tap(20,560); pg.wait_for_timeout(900); s=pg.evaluate(st); chk('卡死（寫著 running 但時間不走）：手指一碰就重開',s['n']==3 and s['s'][-1]=='running',s); chk('　　喇叭有聲音',loud(pg)>.005); chk('　　他有開口',voice(pg) is not None)
    pg.evaluate("()=>{const c=window.__ctx.at(-1);c.__fs='interrupted'}"); pg.wait_for_timeout(300); pg.touchscreen.tap(20,560); pg.wait_for_timeout(1000); pg.touchscreen.tap(20,560); pg.wait_for_timeout(900); s=pg.evaluate(st); chk('卡在 interrupted 叫不醒：再碰一下就重開',s['n']==4 and s['s'][-1]=='running',s); chk('　　喇叭有聲音',loud(pg)>.005)
    pg.evaluate("()=>window.__t.pauOn()"); pg.wait_for_timeout(300); t=pg.evaluate("()=>document.querySelector('#s').innerText"); chk('音量那一頁有 iPhone 的提醒','側邊的音量鍵' in t); pg.tap('#s [data-a=mute]'); pg.wait_for_timeout(200); chk('按「全部靜音」：讓出來，不佔別的 App 的音樂',pg.evaluate(st)['ses']=='ambient'); pg.tap('#s [data-a=mute]'); pg.wait_for_timeout(200); chk('　　再按一次：拿回來',pg.evaluate(st)['ses']=='playback'); chk('　　程式沒出錯',not pg.errs,pg.errs[:3]); pg.context.close()
    print('— 舊 iPhone（沒有 audioSession）'); pg=op(UA,False); ok=start(pg); s=pg.evaluate(st); chk('改放一段沒聲音的音檔來避開靜音鍵',s['aud']==[True],s); chk('　　喇叭有聲音',loud(pg)>.005); pg.evaluate("()=>window.__hide(true)"); pg.wait_for_timeout(300); chk('切出去：那段音檔也停',pg.evaluate(st)['aud']==[False]); pg.evaluate("()=>window.__hide(false)"); pg.wait_for_timeout(200); pg.tap('#s [data-a=ok]'); pg.wait_for_timeout(2200); s=pg.evaluate(st); chk('回來：兩個都重新開',s['aud']==[True] and s['s'][-1]=='running' and loud(pg)>.005,s); chk('　　程式沒出錯',not pg.errs,pg.errs[:3]); pg.context.close()
    print('— Android'); pg=op(AND,False); ok=start(pg); chk('喇叭有聲音',loud(pg)>.005); pg.evaluate("()=>window.__hide(true)"); pg.wait_for_timeout(400); a=pg.evaluate(st); pg.evaluate("()=>window.__hide(false)"); pg.wait_for_timeout(500); pg.tap('#s [data-a=ok]'); pg.wait_for_timeout(2200); s=pg.evaluate(st); chk('切出去停住，回來沿用同一組、不重開',a['s']==['suspended'] and s['s']==['running'] and s['aud']==[],[a,s]); chk('　　喇叭有聲音、他有開口',loud(pg)>.005 and voice(pg) is not None); pg.evaluate("()=>window.__t.pauOn()"); pg.wait_for_timeout(200); chk('沒有 iPhone 的提醒','側邊的音量鍵' not in pg.evaluate("()=>document.querySelector('#s').innerText")); chk('　　程式沒出錯',not pg.errs,pg.errs[:3])
    b.close()
print('有',bad,'項不對' if bad else '全部正確')
