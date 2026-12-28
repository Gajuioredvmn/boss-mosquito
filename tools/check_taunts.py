"""測試三組配對、跨場輪替、部位結算及輸掉後的架擋。執行 python tools/check_taunts.py。"""
import shutil
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
ORIGIN = "http://localhost/"


def serve(route):
    # 在測試頁停住主迴圈，逐步推進演出，正式版不用公開內部狀態。
    path = route.request.url.removeprefix(ORIGIN)
    if not path:
        html = (ROOT / "index.html").read_text(encoding="utf-8")
        html = html.replace("requestAnimationFrame(loop)", "void 0")
        html = html.replace("window.__t={sel", "window.__t={check:()=>{"+CHECK+"},sel")
        route.fulfill(body=html, content_type="text/html")
    elif path.startswith("v/"):
        route.fulfill(path=ROOT / path)
    elif path.endswith("/three.min.js"):
        route.continue_()
    else:
        route.abort()


CHECK = """
const verify=(yes,msg)=>{if(!yes)throw Error(CH.k+' '+msg)};
const again=()=>{
 const form=CH.k==='top2';
 __t.reset();
 if(form)__t.form2();
 Object.assign(S,{ht:0,at:12,bT:12,qT:12,wait:12,pn:12,sn:12});
 beatNo=42;
};
const hit=(zone,f=.4)=>{
 const p={zone};comeback.total++;stageHit(p,f);return p;
};
const lines=taunts[cur],pack=VB[cur][11],heard=new Set();
verify(vAll().includes(tauntURL)&&vAll().includes('v/'+VV+'/'+cur+'11.mp3'),'offline');
for(const e of Object.values(lines).flat().flatMap(e=>e.short?[e,e.short]:[e])){
 speak(e);
 verify(vo.s.buffer===pack&&vo.e===e&&vo===talk.v&&vo.o+e[2]<pack.duration,'audio');
 verify(mOf(e).length===e[0].replace(/[^一-鿿]/g,'').length&&exOf(e).length,'face');
}
for(let i=0;i<3;i++){
 again();
 const e=boastLine();
 verify(e&&!heard.has(e.take),'boast rotation');
 heard.add(e.take);
 speak(e,.3,0,{c:'s'});
 const voice=vo;
 for(let n=0;n<2;n++){
  const c=HC(),m=__t.spawn('n',{sp:2,x:{st:'suck',fat:.15}});
  doSlap([m.id],1,0,c.x,c.y,1);
 }
 const p=comeback.queue;
 verify(vo===voice&&p.flip===e.take&&S.n.ok===2,'flurry');
 verify(!stageReply(p,.1),'short gap');
 const short=lines.flip[e.take].short;
 if(short)verify(stageReply(p,short[2]+.01)===short,'punchline');
 vStop();talk=null;p.due=0;replyTick();
 verify(vo?.e===lines.flip[e.take]&&vo.s.buffer===pack&&!comeback.queue,'answer');
 verify(hit('low').flip==null,'one reply only');
}
again();
const acts=[];
for(let i=0;i<3;i++){
 castHit({show:true,hp:10},.2,0);
 acts.push(recovery.twitch);
 again();
}
verify(new Set(acts).size===3,'expression rotation');
verify(!stageResult(),'no successful hit');
hit('left',.7);hit('right',.7);
verify(stageResult().kind==='right','tie');
hit('left');hit('low',1);
const line=stageResult();
verify(line.kind==='left','weighted zone');
again();
hit('left');
verify(stageResult()!==line,'result rotation');
again();
const first=boastLine();
S.bt=[{s:1}];
verify(first&&hit('high').flip==null,'expired');
delete VB[cur][11];
verify(!stageResult()&&!stageReply({show:true},10),'loading');
VB[cur][11]=pack;
again();
hit('high');
S.over='fired';S.bowl=0;fin();
T+=.25;catchHands();
verify(vo?.e.kind==='high'&&vo.s.buffer===pack&&$('e').querySelector('.quip').textContent===vo.e[0],'loss');
const old=vo,stats=JSON.stringify(S.n),h=HC();
doSlap([],1,0,h.x,h.y,1);
verify(vo!==old&&talk.c==='parry'&&parry&&S.bowl===0&&JSON.stringify(S.n)===stats,'block');
again();
verify(!talk&&!vo&&!parry&&!victor&&!stageResult(),'restart');
hit('low');S.over='win';mode='fin';photo='';fin();
verify(lines.low.some(e=>e[0]===$('e').querySelector('.quip')?.textContent),'win');
again();
verify(quips[cur].acts.length<=4,'history');
"""


def main():
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=shutil.which("chromium"),
                                     args=["--enable-unsafe-swiftshader"])
        page = browser.new_page(viewport={"width": 390, "height": 844}, has_touch=True)
        page.route("**/*", serve)
        page.goto(ORIGIN)
        page.locator("#gr").tap()
        page.locator("#s [data-a=ok]").tap()
        for k in "boss zz bus sing loud uncle aunt top top2".split():
            page.evaluate("""k=>{__t.go(k==='top2'?'top':k);if(k==='top2')__t.form2()}""", k)
            page.wait_for_function("__t.vOn() && __t.vRdy() && __t.VB[__t.cur]?.filter(Boolean).length===12")
            page.evaluate("__t.check()")
            print(k, "配音配對、輪替、結算、架擋通過", flush=True)
        page.unroute_all(behavior="wait")
        browser.close()


if __name__ == "__main__":
    main()
