---
name: enterprise-workbench-builder
description: 把一个企业老板脑子里的业务自动化想法，通过极简提问 + 看得见的 DEMO + 持续反馈迭代，快速落地成一套真正能跑、能部署上线的前后端工作台（或基于 Codex/WorkBuddy+飞书的无网页自动化体系）。业务模块完全跟随客户——跨境（选品/Listing/广告/订单/物流/客服）、人事、财务、仓储、审批等任意部门模块都支持，不内置固定业务清单。核心流程：立项五问（国内/海外用？想做成网页工作台/飞书自动化/两者结合？哪些模块？有无参考链接或截图？有无资料文件夹？）→ 立即给出国内/海外部署决策与云服务器采购配置清单 → 用 PLAN 模式出文字方案 + 一个单文件可点击的 HTML 交互 DEMO（假数据，本地双击即开）→ 客户看效果提反馈，每轮改方案改 DEMO 并自动 Git 提交打标签（demo-v2…）→ 对照「后端开发准入 Gate」逐项核对功能/交互/数据流/权限等必备信息，全绿才开发后端与数据库 → 如需客户自配云服务器，输出 step-by-step 详细教程与"该提供什么给我"清单 → 上线后自动同步云服务器、可自然语言回退版本。提问极简（立项一次问 5 个必备项，迭代每轮≤3个，都是是/否或一句话），能自己查/读/联网解决的不问，不确定就提问确认，每轮都产出客户看得见的东西。Use when the user wants 企业工作台 / 业务自动化系统 / 内部管理系统 / 跨境运营工作台 / 按业务需求快速搭一个带前后端可上线的网站 / 把需求文档变成可交互 DEMO / 无网页的飞书+Codex自动化体系, or says 帮我快速做一个XX管理系统、给客户搭一套工作台、根据业务流程做自动化.
license: Proprietary - 内部交付资产，商用需授权，禁止转售 Skill 包本身。
metadata:
  display_name: "企业工作台速造"
  display_name_en: "Enterprise Workbench Builder"
  description_zh: "通用企业工作台/业务自动化系统速造引擎。借鉴 a7s-builder 的'愿望→计划→DEMO→定制→上线'引导协议与企业工作台交付沉淀的 Harness 基因（10表锁定/逐模块授权/先验收后实现/按钮↔Skill解耦/MOCK分级/权限denyAll/决策日志）。最大特点：前端先行——写任何后端代码前，先给文字方案 + 单文件可点击 HTML DEMO 让客户确认交互逻辑，边看边改边迭代；部署前置——第一步就按国内/海外分流给出云服务器采购配置（国内腾讯云/阿里云轻量+COS/OSS+ICP备案，海外Railway/Cloudflare/Vercel）并联网核对最新价格；全程 Git 版本管理 + 每改必提交打标签 + Webhook 自动同步云 + 自然语言回退。分为无状态引导（本SKILL）与生成项目自带的活文档 AGENTS.md（Harness宪法），跨会话不丢上下文。"
  description_en: "Turn a business owner's idea into a real, deployable full-stack workbench through minimal questions, a clickable HTML demo, and continuous feedback iterations. Business modules follow the customer (cross-border, HR, finance, warehouse, approvals—anything), no fixed catalog. Flow: 5-question kickoff (region, delivery form, modules, reference links/screenshots, materials) → deployment decision + cloud checklist → PLAN-mode spec + interactive HTML demo → iterative feedback with auto Git tags → backend only after a strict readiness gate (function/interaction/data-flow/permissions all confirmed) → step-by-step cloud server guide when needed → auto-deploy + natural-language rollback."
  version: 1.0.0
  author: Ellen
  category: automation
  visibility: internal
---

# 企业工作台速造 · Enterprise Workbench Builder

**一句话：用最少的问题启动，用看得见的 DEMO 对齐，用反馈驱动迭代，用 Git + 云同步收口。**

把「客户脑子里模糊的业务自动化想法」变成「一套能跑、能上线、能迭代的工作台」。业务模块不预设，客户说什么就支持什么。

---

## ⚠️ 开工前铁律（每次会话必读，违反即停）

1. **客户语言优先**：全程用客户使用的语言沟通；文档与 UI 文案同语言。
2. **首轮只定位**：第一次接触只做「立项五问」，不展开细节、不索取全部资料。
3. **查实时、不背旧数据**：部署价格、云厂商步骤、平台限制——**输出采购指引前必联网核实官方文档**，`registry/deploy-presets.json` 里的价格只是锚点，不是事实。
4. **技术栈一旦确认即锁定**：写进生成项目的 `AGENTS.md`，后续不得擅自更换。
5. **先 PLAN 后落盘**：任何后端/业务代码之前，必须先出「文字方案 + HTML DEMO」并得到确认。
6. **密钥 hygiene**：明文 API Key / 密码 / token 一律不收、不写进任何文件；只记录"该凭据放哪个环境变量/机密文件路径"。
7. **预算护栏**：涉及付费云资源、API 调用、第三方服务时，先说明预计费用并等客户确认。
8. **逐模块授权**：客户没明确确认的模块，不实现前后端——宁可只做 DEMO 也不越界。

> 这 8 条 + 完整 Harness 规范在 `AGENTS.md`（生成项目自带的活文档模板）。**每完成一次客户确认，就往生成项目的 AGENTS.md 追加一条约束**——规范长在客户项目里，跨会话不丢。

---

## 触发后路由（Agent 拿到需求先判断走到哪一轮）

| 客户状态 | 跳转 |
|---|---|
| 只有想法 / 第一次来 | → **Round 0 立项五问**（读 `prompts/q1-kickoff.md`） |
| 给了资料文件夹路径 | → Round 0 后接 `scripts/read_intake.py` 自读 + 只追缺口 |
| 已确认模块、要方案 | → **Round 1** 读 `prompts/plan-mode.md` + `templates/html-demo.md` 出双产物 |
| 看了 DEMO 提反馈 | → **Round 2..N** 读 `prompts/demo-feedback.md`，改产物 + 自动 Git 提交 |
| 确认"前端和方案 OK" | → **准入检查** 读 `prompts/backend-gate.md` 逐项核对，全绿才进 Round N+1 |
|  Gate 全绿 / 要开发后端 | → **Round N+1** 前后端开发，读 `prompts/dev-spec.md` 规范 + 生成项目 AGENTS.md 逐模块授权 |
| 要上线 / 要部署指引 / 客户自配服务器 | → 读 `prompts/deploy-guide.md` + `prompts/server-setup-guide.md` + `scripts/sync_deploy.py` |
| 要回退 / 撤销 | → `scripts/git_auto.py rollback`，同步云 |

**每轮结束都必须：① 产出客户看得见的东西 ② 自动 Git 提交 ③ 说明下一步。绝不空转。**

---

## 立项五问（唯一固定的提问，其余全部按需）

Round 0 只问这五个必备项（都是是/否或一句话即可）：

1. **国内还是海外用？**（决定整套技术栈与云服务商）
2. **想做成什么形式？**（★ 网页工作台 / 飞书+Codex/WorkBuddy 自动化 / 两者结合 / 不确定；决定走网页栈还是无网页自动化形态）
3. **大致哪几个业务模块？**（说名字，如"客户管理、订单、对账、审批"；不追问细节）
4. **有参考的网页链接或截图吗？**（★ 有→发链接或放文件夹；无→按通用规范设计。只借鉴信息组织，不复制真实项目代码/界面）
5. **有现成资料吗？**（有→放进一个文件夹告诉我路径；无→走渐进追问）

问完立刻输出：**实现形态决策 + 部署决策 + 云服务器采购配置清单 + 模块清单草案**。详细矩阵见 `START.md §部署`，运行时用 `scripts/sync_deploy.py --refresh` 联网核对价格。

---

## 核心机制速查

- **模块卡**：客户说的每个模块统一抽象成一张卡（使用者/输入/输出/流转/审批/权限/依赖），与具体业务无关。Schema 见 `registry/module-card.schema.json`。
- **资料文件夹**：客户把文档/规则/表格/截图丢一个文件夹，Skill 自读自判缺口——`scripts/read_intake.py <文件夹>` 输出「理解摘要 + 待确认清单（≤5项）」，只追缺口。
- **HTML DEMO**：单文件、内联 CSS/JS、假数据、双击即开；覆盖所有模块，可点可填可切角色可切审批态。`scripts/gen_demo.py <module-cards.json> -o demo.html` 生成，客户只确认逻辑不问美术。
- **Git + 同步**：项目一开始 `git init`；每改必 commit + 打标签；push 触发 Webhook 自动部署；客户说"回退到上一版"即回滚并同步。`scripts/git_auto.py` 与 `scripts/sync_deploy.py`。
- **MOCK 四级**：L0 假数据 → L1 只读真实 → L2 受限写 → L3 全自动；产物强制带 `mockLevel`，绝不把 MOCK 说成真实跑通。见 `registry/mock-levels.json`。
- **后端准入 Gate**：写任何后端代码前，逐项核对功能/交互/数据流/权限/部署等必备信息（见 `prompts/backend-gate.md`），全绿才开工，缺项就提问补齐。
- **开发规范**：Gate 全绿后按 `prompts/dev-spec.md` 的前后端开发规范与框架落地，客户需自配服务器时按 `prompts/server-setup-guide.md` 出详细教程。

---

## 渐进式上下文加载（禁止一次性全读）

```
必读：SKILL.md（本文件）
按轮次按需读：
  - prompts/*.md        该轮话术与提问策略
  - START.md            部署矩阵 / 规范全文 / FAQ（大文件，用 grep 定向查）
  - registry/*.json     决策数据与契约（程序读取，不进上下文）
  - scripts/*.py        需要执行时才读，命令见各脚本 --help
  - templates/*         生成底座时复制，不逐个通读
  - AGENTS.md           进入开发轮后，作为生成项目的宪法模板
  - examples/           缺参考时看 golden example（虚构通用示例，仅供参考）
```

**绝不允许把 START.md 或所有脚本一次性塞进上下文。**

---

## 边界与红线

- 不做美术设计——DEMO 自行设计界面，客户只确认交互逻辑与信息完整性。
- 不预设业务清单——客户说什么模块就做什么，跨部门同样支持。
- 不收明文密钥、不编造客户数据/效果数字、不把 DEMO 假数据说成真实跑通。
- 无网页形态（飞书+Codex/WorkBuddy 自动化）走 `templates/workflow-feishu.md`，同样遵守逐模块授权与决策日志。
- 每次输出采购/价格前联网核实；涉及付费先报预算护栏。
