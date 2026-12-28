"""先在專案根目錄啟動 python -m http.server 8000，再執行 python tools/check_loss.py。
需要 Playwright 和 Chromium。也可將已部署的遊戲網址當作第一個參數。
"""
import shutil
import sys

from playwright.sync_api import sync_playwright


def check_loss(page, actor, wide):
    page.set_viewport_size(dict(width=844, height=390) if wide else dict(width=390, height=844))
    page.evaluate("k => __t.go(k)", "top" if actor == "top2" else actor)
    page.wait_for_function("__t.vOn() && __t.vRdy()")
    # 讓遊戲自己結算最後一次挨打，連同切換鏡頭和結算卡一起測。
    page.evaluate("""second => {
        __t.reset()
        if (second) __t.form2()
        Object.assign(__t.S, {bowl:1, st:'swing', tm:.002, mk:'0', side:1,
                             bt:[{s:1}], bi:0, dg:0, gl:1})
    }""", actor == "top2")
    card = page.locator("#e.taunt .lost")
    card.wait_for()
    start = page.evaluate("__t.T")
    page.wait_for_function("t => __t.T > t + .65", arg=start)
    score = "() => {const s=__t.S;return [s.over,s.bowl,s.hp,s.ht,s.st,s.n,localStorage.bmReplies]}"
    before = page.evaluate(score)
    assert before[:2] == ["fired", 0], actor
    card.locator("header").tap()
    assert page.evaluate("__t.talk?.c !== 'parry'"), actor
    x, y, r = page.evaluate("""() => {
        const {x,y,r} = __t.HC()
        if (document.elementFromPoint(x,y).id !== 'c') throw Error('結算卡擋住了臉')
        return [x,y,r]
    }""")
    if wide:
        page.mouse.move(x + r * 1.14, y)
        page.mouse.down()
        page.mouse.move(x - r * .25, y)
        page.mouse.up()
    else:
        page.touchscreen.tap(x, y)
    # 要有這位對手本人的原音，而且畫布上的對話框真的畫出來了。
    page.wait_for_function("""() => {
        const t=__t, v=t.vo, h=document.querySelector('#h')
        if (t.talk?.c!=='parry' || !v || v!==t.talk.v || !t.VX[t.cur].none.includes(v.e)
            || v.s.buffer!==t.VB[t.cur][Math.floor(v.e[1]/1000)] || t.talk.a<.38) return false
        const pixels=h.getContext('2d').getImageData(0,0,h.width,h.height*.32).data
        return pixels.some((n,i)=>i%4===3 && n>220)
    }""", timeout=12000)
    assert before == page.evaluate(score), actor
    first = page.evaluate("__t.talk?.e[0]")
    # 第二掌會接本人錄好的情境回嘴。連揮時不能截斷第一句，更不能改寫戰績。
    page.wait_for_function("__t.VB[__t.cur]?.filter(Boolean).length === __t.VX.N[__t.cur]")
    page.touchscreen.tap(x - r * .26, y)
    page.wait_for_function("""() => {
        const t=__t, v=t.vo
        return t.talk?.c==='parry' && v && v===t.talk.v && v.e?.c==='reply'
            && v.e.k===t.cur && v.s.buffer===t.VB[t.cur][Math.floor(v.e[1]/1000)]
    }""", timeout=12000)
    assert before == page.evaluate(score), actor
    print(actor, first, page.evaluate("__t.talk.e[0]"), flush=True)
    card.locator("[data-t]" if wide else "button:first-child").tap()
    assert page.evaluate("document.getElementById('e').hidden && __t.talk?.c!=='parry'"), actor
    assert page.evaluate("__t.mode==='title'" if wide else
                         "__t.mode==='play' && !__t.S.over && __t.S.bowl===3"), actor


def main():
    url = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8000/"
    actors = sys.argv[2:] or "boss zz bus loud uncle aunt sing top top2".split()
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=shutil.which("chromium"),
                                     args=["--enable-unsafe-swiftshader"])
        page = browser.new_page(is_mobile=True, has_touch=True)
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto(url, wait_until="domcontentloaded")
        page.locator("#gr").tap()
        page.locator("#s [data-a=ok]").tap()
        for i, actor in enumerate(actors):
            check_loss(page, actor, i % 2)
            assert not errors, errors
        browser.close()


if __name__ == "__main__":
    main()
