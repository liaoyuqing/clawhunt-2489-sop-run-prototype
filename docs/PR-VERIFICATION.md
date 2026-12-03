# PR 验证记录（delivery-2489）

本 PR 在 `main` 基础上追加本文件，用于记录本交付的复跑验证方式。

## 复跑命令

```
python -m pip install playwright && python -m playwright install chromium
python tools/capture.py   # 重生成 docs/screenshots 与 docs/checks/ac-states.log
python tools/verify.py    # 逐条校验 AC1-AC4，期望 RESULT: ALL PASS
```

## 证据

- `docs/checks/ac-states.log`：字段 `AC编号|状态项|期望值|实测值|证据文件`
- `docs/screenshots/`：16 张截图
