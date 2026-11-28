# WB-SOP-RUN 交互说明 · 新会员入驻 SOP 执行页原型

> 全部企业、人员、卡号均为虚构数据，仅用于原型演示。

## 1. 页面结构

- **顶栏**：模块名 WB-SOP-RUN、面包屑（知识库与 SOP 工作台 / 新会员入驻 SOP / 执行单 SOP-RUN-2026-0091）、已用时 / 总用时、整体状态徽标（进行中 / 已完成）。
- **左侧步骤清单**：6 步，每步显示序号、名称、状态徽标、负责人、截止时间；被退回 / 已跳过步骤附一行原因摘要。顶部含「五种步骤状态」图例用于 AC1 标注。
- **右侧当前步骤详情**：操作说明文本、检查项勾选列表（须全部勾选）、必填表单（门禁卡号 *、开通日期 *、工位编号选填）、附件上传区（图片 / PDF，单个 ≤10MB）、备注。
- **底部操作栏**：完成本步、保存草稿、转交、跳过本步、退回上一步。

## 2. 五种步骤状态（AC1）

| 状态 | 视觉 | 原型中的出现位置 |
| --- | --- | --- |
| 未开始 | 灰点 / 灰徽标 | 第 3 步「欢迎礼包发放」、第 6 步「首月回访」 |
| 进行中 | 蓝点 / 蓝徽标 + 当前步高亮边框 | 第 2 步「门禁与工位开通」 |
| 已完成 | 绿点 / 绿徽标 | 第 1 步「签约确认」 |
| 已跳过 | 橙点 / 橙徽标 + 跳过原因摘要 | 第 5 步「小程序认证引导」 |
| 被退回 | 红点 / 红徽标 + 退回原因摘要 | 第 4 步「入驻欢迎会」 |

五种状态在同一屏（`?v=main`）各出现至少一次，图例标注；`docs/screenshots/ac1-main-overview.png` 与 `ac1-state-*.png` 为证据。

## 3. 校验规则

### 3.1 必填未填时「完成本步」置灰 + 悬浮提示（AC2）
- 必填项：门禁卡号、开通日期、检查项（3 项须全部勾选）。
- 任一必填未完成时，「完成本步」按钮 `disabled`；按钮上方悬浮提示一次性列出**全部**缺项（不是逐条），本原型为 3 项：门禁卡号、开通日期、检查项（未勾选项点名）。
- 全部补齐后按钮解除置灰。
- 证据：`ac2-missing-required.png`，`ac-states.log` 中 AC2 两行（按钮 disabled=True、提示含 3 项）。

### 3.2 跳过 / 退回须填原因（AC3）
- 「跳过本步」「退回上一步」点击后弹出原因输入弹层。
- 原因为空时「确认跳过 / 确认退回」按钮 `disabled`，并提示「原因不能为空，未填写原因无法提交」。
- 输入非空原因后确认按钮解除置灰（可提交）。
- 证据：`ac3-skip-reason.png`、`ac3-return-reason.png`（空原因置灰），`ac3-skip-reason-filled.png`（填后解除），`ac-states.log` 中 AC3 三行。

### 3.3 附件上传（单文件 ≤10MB，图片 / PDF）
- 白名单：图片（png/jpg）+ PDF；单文件上限 10MB（按单文件计，非总量）。
- 超限时上传失败：红色错误条 + 失败文件行标注实际大小与上限。
- 证据：`ac4-upload-fail.png`。

### 3.4 六步全完成
- 6 步全部完成后整体状态变为「已完成」，顶栏显示总用时。
- 证据：`extra-complete-overall.png`（`?v=complete`），`ac-states.log` 附加行记录 overall=已完成、time=总用时 3 天 5 小时。

## 4. 异常 / 补充状态（AC4）

| 状态 | 说明 | 截图 |
| --- | --- | --- |
| 附件上传失败 | 单文件超过 10MB 被拒，红色提示条 | ac4-upload-fail.png |
| 他人已完成冲突 | 提交时执行单已被他人完成，模态提示「已由 X 于 时间 完成，本次编辑未保存」并给刷新出口 | ac4-conflict.png |
| 报错 | 加载执行单失败，含错误码 SOP-RUN-5001 与重试按钮 | ac4-error.png |
| 加载中 | 骨架屏 + 加载动画 | extra-loading.png |
| 保存草稿成功 | 绿色 Toast「草稿已保存」 | extra-toast.png |

## 5. 接口对接点（正式接入时）

| 操作 | 建议接口 | 说明 |
| --- | --- | --- |
| 完成本步 | `POST /sop/runs/{id}/steps/{stepId}/complete` | 校验必填，缺项返回 422 + 缺项列表 |
| 保存草稿 | `POST /sop/runs/{id}/steps/{stepId}/draft` | 成功后 Toast |
| 跳过本步 | `POST /sop/runs/{id}/steps/{stepId}/skip` | body 必含 reason，空则 422 |
| 退回上一步 | `POST /sop/runs/{id}/steps/{stepId}/return` | body 必含 reason；上一步置为「被退回」 |
| 转交 | `POST /sop/runs/{id}/steps/{stepId}/transfer` | 指定新负责人 |
| 附件上传 | `POST /sop/runs/{id}/attachments` | image/* 与 application/pdf，单文件 ≤10MB |

业务表统一字段建议：id(UUID)、org_id、site_id、created_at、created_by、updated_at、deleted_at（软删除）；金额一律以「分」存整数；配置与密钥只从环境变量读取。

## 6. AC × 产物 × 证据对照

| AC | 产物 | 截图 | 机器可读证据（docs/checks/ac-states.log） |
| --- | --- | --- | --- |
| AC1 五态各≥1次并标注 | index.html 左侧清单 + 图例 | ac1-main-overview.png / ac1-state-*.png | AC1 共 6 行 |
| AC2 必填未填置灰+悬浮提示 | index.html? v=invalid | ac2-missing-required.png | AC2 共 2 行 |
| AC3 跳过/退回须填原因 | index.html?v=skipreason / returnreason | ac3-skip-reason.png / ac3-return-reason.png / ac3-skip-reason-filled.png | AC3 共 3 行 |
| AC4 上传失败/冲突/报错三帧 | index.html?v=uploadfail / conflict / error | ac4-upload-fail.png / ac4-conflict.png / ac4-error.png | AC4 共 3 行 |
