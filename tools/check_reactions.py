"""用 Playwright 測試八位對手的情境配音。可指定遊戲網址與要測的角色。"""
import shutil
import sys

from playwright.sync_api import sync_playwright


def check_reactions(page, actor):
    page.evaluate("""k => {
        const t=__t
        window.newRound=()=>{
            t.go(k==='top2'?'top':k)
            if (k==='top2') t.form2()
            Object.assign(t.S,{t:12,ht:0,wait:9,at:9,bT:9,qT:9,pn:9,sT:9})
        }
        newRound()
    }""", actor)
    page.wait_for_function("__t.vOn() && __t.vRdy() && !!__t.VB[__t.cur]"
                           " && __t.VB[__t.cur].filter(Boolean).length===10")
    for kind in ["early", "late", "wrong", "fool", "push", "hurt", "last"]:
        # 沿用 swing 的結算，檢查扣碗、提示記錄和實際播放的錄音來自同一種失誤。
        page.evaluate("""kind => {
            newRound()
            Object.assign(__t.S,{bowl:kind==='last'?1:3,st:'swing',tm:.002,
                mk:'0',side:1,bt:[{s:1}],gl:1,wr:+(kind==='wrong'),ec:+(kind==='early'),
                lt:+(kind==='late'),lk:kind==='fool'?12:0,big:+(kind==='push')})
        }""", kind)
        page.wait_for_function("__t.S.st==='talk' && __t.S.bowl!==3")
        answer = page.evaluate("""() => {
            const t=__t, s=t.S, v=t.vo
            if (!v) throw Error('沒有配音')
            // 董事長變身前後共用輪替紀錄。一般扣碗也會輪到原有的多段回話。
            const original=t.VX[t.cur].hurt.includes(v.e)
            const text=v.e[0].split('|')[t.talk?.i]?.replace(/[，。]$/,'')
            const pack=original?Math.floor(v.e[1]/1000):9
            return [Object.keys(s.n.y)[0],s.bowl,original?'hurt':v.e.kind,v.e.k,
                v.s.buffer===t.VB[t.cur][pack],v===t.talk?.v && v.e===t.talk?.e && t.talk.t===text]
        }""")
        assert answer == [
            "none" if kind in ("hurt", "last") else kind, 0 if kind == "last" else 2,
            kind, actor.removesuffix("2"), True, True,
        ], (actor, kind, answer)

    # 閃躲後立即連拍，確認連拍不會換掉正在說話的 AudioBufferSourceNode。
    page.evaluate("""() => {
        newRound()
        const t=__t
        Object.assign(t.S,{st:'wind',tw:1,tm:.11,side:1,bt:[{s:1,d:1}]})
        if (!t.dodge()) throw Error('沒閃過')
    }""")
    page.wait_for_function("__t.S.st==='dizzy' && __t.S.mos.some(m=>m.bounty)")
    result = page.evaluate("""() => {
        const t=__t,v=t.vo,c=t.HC()
        const ms=t.S.mos.filter(m=>m.free)
        for (const m of ms) t.doSlap([m.id],1,0,c.x,c.y,1)
        return [v?.e.c,v?.e.k,t.S.n.ok===ms.length,ms.length>1,t.S.bowl,v===t.vo]
    }""")
    assert result == ["diz", actor.removesuffix("2"), True, True, 3, True], (actor, result)
    page.wait_for_function("__t.talk?.c==='retort' && !!__t.vo", timeout=10000)
    assert page.evaluate("""() => {
        const t=__t, v=t.vo, c=t.HC(), old=t.S.n.ok
        const m=t.spawn('n',{sp:2,x:{st:'suck',fat:.15}})
        t.doSlap([m.id],1,0,c.x,c.y,1)
        return t.S.n.ok===old+1 && t.vo===v && t.talk.v===v && t.S.bowl===3
    }"""), actor
    # 重開後沒有未播完的回嘴，第二次痛呼也不能把上一次喊到一半的聲音切掉。
    assert page.evaluate("""() => {
        newRound()
        const t=__t, a=t.cry(.8), v=t.vo
        return a?.c==='cry' && a.k===t.cur && v?.s.buffer===t.VB[t.cur][a[1]/1000|0]
            && !t.cry(.7) && v===t.vo
    }"""), actor
    print(actor, "痛呼、暈眩、連打和七種扣碗反應通過", flush=True)


def main():
    url = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8000/"
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=shutil.which("chromium"),
                                     args=["--enable-unsafe-swiftshader"])
        page = browser.new_page(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto(url, wait_until="domcontentloaded")
        page.locator("#gr").tap()
        page.locator("#s [data-a=ok]").tap()
        for actor in sys.argv[2:] or "boss zz bus loud uncle aunt sing top top2".split():
            check_reactions(page, actor)
            assert not errors, errors
        browser.close()


if __name__ == "__main__":
    main()
