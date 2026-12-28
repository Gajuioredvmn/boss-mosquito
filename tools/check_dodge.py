"""用 Playwright 和 Chromium 測試閃躲後的額頭蚊。

先在根目錄執行 python -m http.server 8000，再執行 python tools/check_dodge.py。
第一個參數也可指定部署網址，之後可列要測的角色，例如 URL boss zz。
"""
import shutil
import sys

from playwright.sync_api import sync_playwright


def check_dodge(page, actor, wide):
    page.set_viewport_size(dict(width=568, height=320) if wide else dict(width=390, height=844))
    # 略過等對手出招的時間。兩掌必須都閃掉，只在第二掌後才會出現獎勵。
    page.evaluate("""k => {
        const t=__t
        t.go(k==='top2'?'top':k)
        if (k==='top2') t.form2()
        Object.assign(t.S, {hp:32,ph:1,at:10,wait:10,qT:10,ht:1,nw:0,
            st:'wind',mk:'0',tw:1,tm:.12,side:1,bt:[{s:1,d:1},{s:-1,d:1}],bi:0,pf:0})
        if (!t.dodge()) throw Error('第一掌沒有閃過')
    }""", actor)
    page.wait_for_function("__t.S.st==='wind' && __t.S.bi===1")
    assert page.evaluate("""() => {
        const s=__t.S
        if (s.n.dodge!==1 || s.mos.some(m=>m.bounty)) return false
        s.tm=.12
        return __t.dodge()
    }"""), actor
    page.wait_for_function("__t.S.st==='dizzy' && __t.S.mos.some(m=>m.bounty && m.st==='suck')")
    early = page.evaluate("""() => {
        const s=__t.S, a=s.mos.filter(m=>m.bounty)
        return [s.n.dodge,s.bowl,s.mos.length,a.length,a[0].fat,s.hp]
    }""")
    assert early[:4] == [2, 3, 2, 1] and 0.25 <= early[4] < 1 and early[5] == 32, (actor, early)
    page.wait_for_function("__t.S.mos.some(m=>m.bounty && m.free && m.st==='full')")
    pos = page.evaluate("""() => {
        const t=__t, m=t.S.mos.find(m=>m.bounty)
        const {x,y}=t.sc2(m)
        if (document.elementFromPoint(x,y)?.id!=='c') throw Error('無法拍到額頭')
        return [x,y,m.id]
    }""")
    page.touchscreen.tap(pos[0], pos[1])
    result = page.evaluate("""id => {
        const s=__t.S
        return [s.n.ok,s.n.bad,s.bowl,s.n.fat,s.mos.some(m=>m.id===id && !m.dead),s.hp]
    }""", pos[2])
    assert result[:5] == [1, 0, 3, 1, False] and result[5] > early[5], (actor, result)
    print(actor, "閃躲兩掌，額頭蚊吸飽後拍中", flush=True)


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
        page.wait_for_function("!!window.__t")
        for i, actor in enumerate(actors):
            check_dodge(page, actor, i % 2)
            assert not errors, errors
        browser.close()


if __name__ == "__main__":
    main()
