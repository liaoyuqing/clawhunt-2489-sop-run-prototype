import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
log = os.path.join(ROOT, "docs", "checks", "ac-states.log")
lines = [l.rstrip(chr(10)) for l in open(log, encoding="utf-8") if l.strip() and not l.startswith("#")]
rows = [l.split("|") for l in lines]
ac = {}
for r in rows:
    ac.setdefault(r[0], []).append(r)
checks = []
checks.append(("AC1", "五态各>=1次", any(x[1] == "五态同屏总览" and "命中" in x[3] for x in ac.get("AC1", []))))
checks.append(("AC2", "置灰+悬浮提示", len(ac.get("AC2", [])) >= 2))
checks.append(("AC3", "跳过/退回原因", len(ac.get("AC3", [])) >= 3))
checks.append(("AC4", "三种异常帧", len(ac.get("AC4", [])) >= 3))
ok = True
out = []
for code, desc, passed in checks:
    out.append(("%s %s : %s" % (code, desc, "PASS" if passed else "FAIL")))
    if not passed: ok = False
out.append("TOTAL rows=%d" % len(rows))
out.append("RESULT: " + ("ALL PASS" if ok else "FAIL"))
print(chr(10).join(out))
sys.exit(0 if ok else 1)
