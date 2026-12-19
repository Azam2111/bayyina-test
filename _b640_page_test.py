import json, sys, threading, http.server, functools, os
from playwright.sync_api import sync_playwright
ROOT = sys.argv[1]
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 8765), functools.partial(Q, directory=ROOT))
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = "http://127.0.0.1:8765/placement_FULL_v3.html"
TG = """window.Telegram={WebApp:{initData:'user=x&hash=abc',initDataUnsafe:{user:{id:%d,first_name:'Test',username:'tst'}},
 platform:'android',expand(){},ready(){},close(){window.__closed=1},setHeaderColor(){},setBackgroundColor(){},
 HapticFeedback:{impactOccurred(){},notificationOccurred(){},selectionChanged(){}},
 enableClosingConfirmation(){window.__cc=1},disableClosingConfirmation(){window.__cc=0},sendData(d){window.__sd=d}}};"""
FAILS = []
def check(name, cond, extra=""):
    print(("OK  " if cond else "FAIL") + " " + name + (" :: " + str(extra)[:200] if extra and not cond else ""))
    if not cond: FAILS.append(name)

def mk(pw, uid, mode="ok", start_status="ok"):
    b = pw.chromium.launch()
    ctx = b.new_context(viewport={"width": 390, "height": 844})
    ctx.add_init_script(TG % uid)
    st = {"mode": mode, "posts": [], "start_status": start_status, "errs": []}
    def api(route):
        d = json.loads(route.request.post_data or "{}")
        st["posts"].append(d)
        if st["mode"] == "fail" and d.get("type") in ("placement", "placement_fail"):
            return route.abort()
        s = st["start_status"] if d.get("type") == "placement_start" else "ok"
        route.fulfill(status=200, content_type="application/json", body=json.dumps({"ok": True, "status": s}),
                      headers={"Access-Control-Allow-Origin": "*"})
    ctx.route("**/api/placement", api)
    ctx.route("**/telegram-web-app.js*", lambda r: r.fulfill(status=200, content_type="text/javascript", body=""))
    ctx.route("**/*.mp3", lambda r: r.abort())
    ctx.route("**/hook.us2.make.com/**", lambda r: r.fulfill(status=200, body="ok"))
    ctx.route("**/fonts.g*/**", lambda r: r.abort())
    pg = ctx.new_page()
    pg.on("pageerror", lambda e: st["errs"].append(str(e)))
    return b, ctx, pg, st

def enter(pg, url):
    pg.goto(url); pg.wait_for_timeout(500)
    if pg.locator("#agreeOverlay").is_visible():
        pg.click("#agreeOverlay .ag-btn"); pg.wait_for_timeout(600)

def answer(pg, correct=True):
    pg.wait_for_selector("#questionBody .opt", state="visible")
    pg.wait_for_function("!document.querySelector('#questionBody .opts.locked, #questionBody .locked')")
    if correct:
        pg.locator('#questionBody .opt[data-correct="true"]').first.click()
        pg.wait_for_timeout(1000)
    else:
        pg.locator('#questionBody .opt:not([data-correct="true"])').first.click()
        pg.wait_for_selector(".next-btn.dock"); pg.click(".next-btn.dock"); pg.wait_for_timeout(400)

def types(st): return [p.get("type") for p in st["posts"]]

with sync_playwright() as pw:
    # ---------- S1: to'liq oqim ----------
    b, ctx, pg, st = mk(pw, 111)
    U = BASE + "?v=1&mode=diag&od=1&r=1766150000&b=640"
    enter(pg, U)
    check("S1 kirish matni od", "Grammatika o‘qimagan" in pg.inner_text("#landing .lede"))
    pg.click("#landing .cta"); pg.wait_for_timeout(300)
    check("S1 o'zini baholash oynasi", pg.locator("#odOv .od-opt").count() == 6)
    check("S1 test hali boshlanmagan", not pg.locator("#testWrap").is_visible())
    pg.screenshot(path="shot_self.png")
    pg.click('#odOv .od-opt[data-v="A2"]'); pg.wait_for_timeout(500)
    check("S1 test boshlandi", pg.locator("#testWrap").is_visible())
    check("S1 start beacon", types(st) == ["placement_start"] and st["posts"][0].get("self") == "A2" and st["posts"][0].get("od") == 1 and st["posts"][0].get("r") == "1766150000" and bool(st["posts"][0].get("init")), st["posts"])
    check("S1 yopishdan ogohlantirish", pg.evaluate("window.__cc") == 1)
    check("S1 yakunlash tugmasi", pg.locator("#odFin").count() == 1)
    pg.screenshot(path="shot_test.png", full_page=True)
    for i in range(46): answer(pg, True)
    pg.wait_for_timeout(800)
    check("S1 o'tish ekrani", pg.locator("#levelTransition").is_visible())
    check("S1 o'tish matni", "Test hali tugamadi" in pg.inner_text("#ltSub") and "«A0+»" in pg.inner_text("#ltSub") and "A1" in pg.inner_text(".lt-next-btn"), pg.inner_text("#ltSub"))
    ck = [p for p in st["posts"] if p.get("type") == "placement_ckpt"]
    check("S1 oraliq nuqta", len(ck) == 1 and ck[0]["level"] == "A0+" and ck[0]["next"] == "A1" and ck[0]["pct"] == 100 and "A0" in ck[0]["lv"], ck)
    pg.screenshot(path="shot_trans.png")
    # chiqib ketdi -> qayta kirdi
    enter(pg, U)
    check("S1 qayta: davom tugmasi", "davom ettirish" in pg.inner_text("#landing .cta").lower())
    pg.click("#landing .cta"); pg.wait_for_timeout(500)
    check("S1 qayta: savol so'ralmadi", pg.locator("#odOv").count() == 0)
    check("S1 qayta: A1 dan", pg.inner_text("#lvlPill") == "A1" and pg.inner_text("#gbarTxt").startswith("0/"), pg.inner_text("#gbarTxt"))
    for c in (True, False, True, False, True): answer(pg, c)
    tl1 = pg.evaluate("timeLeft")
    enter(pg, U); pg.click("#landing .cta"); pg.wait_for_timeout(500)
    check("S1 savoldan davom", pg.inner_text("#gbarTxt").startswith("5/") and pg.inner_text("#lvlPill") == "A1", pg.inner_text("#gbarTxt"))
    check("S1 ball tiklandi", pg.evaluate("levelScore.M+levelScore.Q+levelScore.R+levelScore.I") == 3)
    check("S1 vaqt tiklandi", abs(pg.evaluate("timeLeft") - tl1) <= 3, (tl1, pg.evaluate("timeLeft")))
    check("S1 start qayta yuborilmadi", types(st).count("placement_start") == 1, types(st))
    check("S1 log tiklandi", pg.evaluate("PL_LOG.a.length") == 51 and pg.evaluate("!!PL_LOG.lv.A0"))
    answer(pg, False)
    pg.click("#odFin"); pg.wait_for_timeout(200)
    pg.screenshot(path="shot_fin.png")
    pg.click("#odNo"); pg.wait_for_timeout(100)
    check("S1 'davom etaman' test qoladi", pg.locator("#testWrap").is_visible() and pg.locator("#odOv").count() == 0)
    pg.click("#odFin"); pg.click("#odYes"); pg.wait_for_timeout(1500)
    check("S1 natija ekrani", pg.locator("#resultScreen").is_visible())
    fin = [p for p in st["posts"] if p.get("type") == "placement"]
    check("S1 yakuniy natija", len(fin) == 1 and fin[0]["od"] == 1 and fin[0]["self"] == "A2" and fin[0]["early"] == 1 and fin[0]["reached_level"] == "A1" and fin[0]["correct"] == 3 and bool(fin[0]["init"]) and "A1" in fin[0]["lv"], {k: fin[0].get(k) for k in ("od","self","early","reached_level","recommended_level","correct","total")} if fin else None)
    print("   daraja:", fin[0]["recommended_level"], fin[0]["total_score_pct"])
    check("S1 saqlandi xabari", "saqlandi" in pg.inner_text("#whStatus"), pg.inner_text("#whStatus"))
    check("S1 yopish ogohlantirishi o'chdi", pg.evaluate("window.__cc") == 0)
    pg.screenshot(path="shot_res.png", full_page=True)
    n = len(st["posts"])
    enter(pg, U); pg.wait_for_timeout(500)
    check("S1 qayta kirish: topshirilgan", pg.locator("#resultScreen").is_visible() and "topshirgansiz" in pg.inner_text("#resCard") and not pg.locator("#landing").is_visible())
    check("S1 qayta yuborilmadi", len(st["posts"]) == n)
    check("S1 JS xato yo'q", not st["errs"], st["errs"])
    b.close()

    # ---------- S2: internet uzildi -> natija yo'qolmaydi ----------
    b, ctx, pg, st = mk(pw, 222, mode="fail")
    enter(pg, U); pg.click("#landing .cta"); pg.click('#odOv .od-opt[data-v="N"]'); pg.wait_for_timeout(400)
    answer(pg, True); answer(pg, False)
    pg.click("#odFin"); pg.click("#odYes"); pg.wait_for_timeout(2500)
    check("S2 yuborish urinishi", types(st).count("placement") >= 1)
    check("S2 telefonda saqlangan", pg.evaluate("JSON.parse(localStorage.getItem(OD_KEY)).fin.sent") == 0)
    enter(pg, U); pg.wait_for_timeout(1500)       # hali internet yo'q
    check("S2 kutish xabari", "yuborilmadi" in pg.inner_text("#whStatus"), pg.inner_text("#whStatus"))
    st["mode"] = "ok"
    enter(pg, U); pg.wait_for_timeout(1500)       # internet keldi, qayta ochdi
    fin = [p for p in st["posts"] if p.get("type") == "placement"]
    check("S2 qayta ochilganda o'zi ketdi", "saqlandi" in pg.inner_text("#whStatus") and fin[-1]["self"] == "N" and fin[-1]["recommended_level"] == "A0" and bool(fin[-1]["init"]), pg.inner_text("#whStatus"))
    check("S2 sent=1", pg.evaluate("JSON.parse(localStorage.getItem(OD_KEY)).fin.sent") == 1)
    check("S2 JS xato yo'q", not st["errs"], st["errs"])
    b.close()

    # ---------- S2b: oyna ochiq, zaxira hisobot + qayta urinish (soat tezlashtirilgan) ----------
    b, ctx, pg, st = mk(pw, 223, mode="fail")
    pg.clock.install()
    enter_url = U
    pg.goto(enter_url); pg.clock.run_for(600)
    pg.click("#agreeOverlay .ag-btn"); pg.clock.run_for(700)
    pg.click("#landing .cta"); pg.click('#odOv .od-opt[data-v="X"]'); pg.clock.run_for(500)
    pg.locator('#questionBody .opt[data-correct="true"]').first.click(); pg.clock.run_for(1200)
    pg.click("#odFin"); pg.click("#odYes"); pg.clock.run_for(1000)
    for _ in range(14): pg.clock.run_for(5000); pg.wait_for_timeout(60)
    check("S2b 6 urinish", types(st).count("placement") == 6, types(st))
    pf = [p for p in st["posts"] if p.get("type") == "placement_fail"]
    check("S2b imzoli zaxira hisobot", len(pf) == 1 and pf[0]["od"] == 1 and bool(pf[0]["init"]) and pf[0]["self"] == "X", pf[:1] and {k: pf[0].get(k) for k in ("od","self","reason")})
    check("S2b kutish xabari", "telefoningizda saqlandi" in pg.inner_text("#whStatus"), pg.inner_text("#whStatus"))
    st["mode"] = "ok"
    for _ in range(5): pg.clock.run_for(5000); pg.wait_for_timeout(60)
    check("S2b oyna ochiq turganda o'zi ketdi", "Natijangiz saqlandi" in pg.inner_text("#whStatus"), pg.inner_text("#whStatus"))
    b.close()

    # ---------- S3: boshqa qurilmada topshirgan ----------
    b, ctx, pg, st = mk(pw, 333, start_status="done")
    enter(pg, U); pg.click("#landing .cta"); pg.click('#odOv .od-opt[data-v="A1"]'); pg.wait_for_timeout(800)
    check("S3 server 'topshirgan' dedi", pg.locator("#resultScreen").is_visible() and "allaqachon" in pg.inner_text("#resCard") and not pg.locator("#testWrap").is_visible())
    b.close()

    # ---------- S4: eski rejim o'zgarmagan (mode=diag, od yo'q) ----------
    b, ctx, pg, st = mk(pw, 444)
    enter(pg, BASE + "?v=1&mode=diag"); pg.click("#landing .cta"); pg.wait_for_timeout(400)
    check("S4 savolsiz boshlandi", pg.locator("#testWrap").is_visible() and pg.locator("#odOv").count() == 0 and pg.locator("#odFin").count() == 0)
    check("S4 beacon yo'q", st["posts"] == [])
    for i in range(46): answer(pg, True)
    pg.wait_for_timeout(800)
    check("S4 eski o'tish matni", "Test hali tugamadi" not in pg.inner_text("#ltSub") and st["posts"] == [])
    pg.click(".lt-next-btn"); pg.wait_for_timeout(400)
    pg.evaluate("timeLeft=1; window.__qzDeadline=Date.now()+900"); pg.wait_for_timeout(5000)
    fin = [p for p in st["posts"] if p.get("type") == "placement"]
    check("S4 eski yakun", len(fin) == 1 and "od" not in fin[0] and fin[0]["mode"] == "diag" and "ustozga yetib bordi" in pg.inner_text("#whStatus"), pg.inner_text("#whStatus"))
    check("S4 localStorage toza", pg.evaluate("Object.keys(localStorage).filter(k=>k.startsWith('byn_od')).length") == 0)
    check("S4 JS xato yo'q", not st["errs"], st["errs"])
    b.close()
print("XATOLAR: %d" % len(FAILS) if FAILS else "HAMMASI O'TDI")
