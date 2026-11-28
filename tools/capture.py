import json, os, pathlib
from playwright.sync_api import sync_playwright

NL = chr(10)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INDEX = pathlib.Path(ROOT, "index.html").as_uri()
SHOTS = os.path.join(ROOT, "docs", "screenshots")
os.makedirs(SHOTS, exist_ok=True)
rows = []

def rec(ac, item, expected, actual, ev):
    rows.append((ac, item, expected, actual, ev))

def shot(page, name):
    page.screenshot(path=os.path.join(SHOTS, name), full_page=True)
    return "docs/screenshots/" + name

def statuses(page):
    return page.eval_on_selector_all("[data-testid=step-item]", "els=>els.map(e=>e.getAttribute('data-step-status'))")

with sync_playwright() as pw:
    browser = pw.chromium.launch()
    page = browser.new_page(viewport={"width":1440,"height":900}, device_scale_factor=1)

    page.goto(INDEX + "?v=main"); page.wait_for_selector("[data-testid=step-item]")
    st = statuses(page)
    labels = {"todo":"未开始","doing":"进行中","done":"已完成","skipped":"已跳过","returned":"被退回"}
    for s in ["todo","doing","done","skipped","returned"]:
        cnt = st.count(s)
        ev = shot(page, "ac1-state-" + s + ".png")
        rec("AC1", "步骤状态-" + labels[s], "清单出现>=1次并标注", str(cnt) + " 次", ev)
    ev = shot(page, "ac1-main-overview.png")
    rec("AC1", "五态同屏总览", "5种状态各>=1次", "命中 " + ",".join(sorted(set(st))), ev)

    # ---- interactive nav: click a step switches detail panel ----
    page.goto(INDEX + "?v=main"); page.wait_for_selector("[data-testid=step-item]")
    page.click("[data-step='3']")
    page.wait_for_function("()=>document.querySelector('[data-testid=detail-status]')")
    t3 = page.inner_text(".detail-title")
    ev = shot(page, "nav-click-step3.png")
    rec("交互", "点击第3步切换详情", "详情标题变为第3步", "title=" + t3, ev)
    page.click("[data-step='5']")
    page.wait_for_timeout(150)
    t5 = page.inner_text(".detail-title")
    ev = shot(page, "nav-click-step5.png")
    rec("交互", "点击第5步切换详情", "详情标题变为第5步", "title=" + t5, ev)

    page.goto(INDEX + "?v=invalid"); page.wait_for_selector("[data-testid=complete-btn]")
    dis = page.get_attribute("[data-testid=complete-btn]", "disabled")
    tip = page.is_visible("[data-testid=missing-tooltip]")
    tip_txt = page.inner_text("[data-testid=missing-tooltip]")
    ev = shot(page, "ac2-missing-required.png")
    rec("AC2", "完成本步按钮置灰", "disabled", "disabled" if dis is not None else "enabled", ev)
    rec("AC2", "悬浮提示列出缺项", "可见且列出>=3项", "visible=" + str(tip) + "; " + tip_txt, ev)

    for v, name, label in [("skipreason","ac3-skip-reason.png","跳过"),("returnreason","ac3-return-reason.png","退回")]:
        page.goto(INDEX + "?v=" + v); page.wait_for_selector("[data-testid=reason-modal]")
        vis = page.is_visible("[data-testid=reason-modal]")
        cdis = page.get_attribute("[data-testid=reason-confirm]", "disabled")
        empty = page.input_value("[data-testid=reason-input]") == ""
        ev = shot(page, name)
        rec("AC3", label + "弹层要求填原因", "弹层可见且原因为空时确认置灰", "visible=" + str(vis) + "; confirmDisabled=" + str(cdis is not None) + "; inputEmpty=" + str(empty), ev)
    page.goto(INDEX + "?v=skipreason"); page.wait_for_selector("[data-testid=reason-input]")
    page.fill("[data-testid=reason-input]", "会员临时调整入驻时间")
    page.wait_for_function("()=>!document.querySelector('[data-testid=reason-confirm]').disabled")
    cdis2 = page.get_attribute("[data-testid=reason-confirm]", "disabled")
    ev = shot(page, "ac3-skip-reason-filled.png")
    rec("AC3", "填入原因后确认可点", "填写原因后 disabled 解除", "confirmDisabled=" + str(cdis2 is not None), ev)

    page.goto(INDEX + "?v=uploadfail"); page.wait_for_selector("[data-testid=upload-error]")
    ue = page.inner_text("[data-testid=upload-error]")
    ev = shot(page, "ac4-upload-fail.png")
    rec("AC4", "附件上传失败画板", "可见且说明超10MB", "visible=True; 含10MB=" + str("10MB" in ue), ev)
    page.goto(INDEX + "?v=conflict"); page.wait_for_selector("[data-testid=conflict-modal]")
    cf = page.inner_text("[data-testid=conflict-modal]")
    ev = shot(page, "ac4-conflict.png")
    rec("AC4", "他人已完成冲突提示画板", "可见且提示已被他人完成", "visible=True; 含他人完成=" + str("他人完成" in cf), ev)
    page.goto(INDEX + "?v=error"); page.wait_for_selector("[data-testid=error-frame]")
    er = page.inner_text("[data-testid=error-frame]")
    ev = shot(page, "ac4-error.png")
    rec("AC4", "报错状态画板", "可见且含错误码", "visible=True; 含错误码=" + str("错误码" in er), ev)

    page.goto(INDEX + "?v=complete"); page.wait_for_selector("[data-testid=overall-status]")
    ov = page.inner_text("[data-testid=overall-status]"); tt = page.inner_text("[data-testid=total-time]")
    ev = shot(page, "extra-complete-overall.png")
    rec("附加", "6步全完成整体状态", "整体状态=已完成且显示总用时", "overall=" + ov + "; time=" + tt, ev)
    page.goto(INDEX + "?v=loading"); page.wait_for_selector("[data-testid=loading-frame]")
    ev = shot(page, "extra-loading.png")
    rec("附加", "加载状态画板", "可见加载骨架", "visible=" + str(page.is_visible("[data-testid=loading-frame]")), ev)
    page.goto(INDEX + "?v=toast"); page.wait_for_selector("[data-testid=toast]")
    ev = shot(page, "extra-toast.png")
    rec("附加", "保存草稿成功Toast", "可见Toast", "visible=" + str(page.is_visible("[data-testid=toast]")), ev)

    browser.close()

checks = os.path.join(ROOT, "docs", "checks", "ac-states.log")
with open(checks, "w", encoding="utf-8") as f:
    f.write("# AC 机器可读证据  (字段: AC编号|状态项|期望值|实测值|证据文件)" + NL)
    for r in rows:
        f.write("|".join(str(x) for x in r) + NL)
for r in rows:
    print("|".join(str(x) for x in r))
print("ROWS", len(rows))
print("WROTE", os.path.relpath(checks, ROOT).replace(chr(92), "/"))
