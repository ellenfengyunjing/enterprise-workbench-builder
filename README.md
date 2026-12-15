# 企业工作台速造 · Enterprise Workbench Builder

> 用最少的问题启动，用看得见的 DEMO 对齐，用反馈驱动迭代，用 Git + 云同步收口。

把「企业老板脑子里模糊的业务自动化想法」变成「一套真能跑、能上线、能迭代的前后端工作台」的 AI Agent Skill。业务模块**不预设**——跨境（选品 / Listing / 广告 / 订单 / 物流 / 客服）、人事、财务、仓储、审批……客户说什么就支持什么。

一个 Skill = 一整套从需求到上线的标准化开发流程。它不替你写代码库，而是**引导客户把需求说清楚、把界面先看到、把迭代管起来**，再由 Agent 按确认过的前后端逻辑落地。

---

## 目录

- [效果展示](#效果展示)
- [核心理念](#核心理念)
- [安装](#安装)
- [使用教程（完整一轮流程）](#使用教程完整一轮流程)
- [命令参考](#命令参考)
- [目录结构](#目录结构)
- [技术栈与部署](#技术栈与部署)
- [Harness 规范](#harness-规范)
- [许可](#许可)

---

## 效果展示

### 1. 立项五问后，立刻出部署决策 + 采购清单

客户只回答五个是/否或一句话的必备问题（国内/海外用？想做成网页/飞书自动化/两者结合？哪些模块？有无参考链接或截图？有无资料文件夹？），Skill 当场给出实现形态决策 + 带价格锚点、备案提醒、版本管理方案的部署看板。价格锚点会在输出前联网核实官方文档。

### 2. 先出方案 + 可点击的 HTML 交互 DEMO（前端先行）

写任何后端代码之前，先生成一个**单文件 HTML DEMO**：双击即开、无需部署、全假数据。客户在 DEMO 上直接确认「模块齐不齐、字段够不够、审批流转对不对」，而不是对着文字空想。

DEMO 具备这些可交互能力：

| 交互 | 说明 |
|---|---|
| 左侧模块导航 | 点击切换各业务模块 |
| 字段「来源」标注 | 每个字段标明是手工录入 / Excel 导入 / 接口同步 / Skill 生成 |
| 按钮「触发」标注 | 每个按钮标明点击后会调用什么 Skill / 接口、产出什么 |
| 审批状态切换 | 草稿 → 待审 → 通过 → 驳回，可现场演示流转 |
| 角色视角切换 | 管理员 / 普通成员 / 运营 / 老板，验证权限设计 |
| MOCK=L0 角标 | 强制声明是假数据，绝不冒充真实跑通 |

**虚构示例产物预览**（均由 `gen_demo.py` 自动生成，点开即可在浏览器交互）：

- [`examples/generic/demo_preview.html`](examples/generic/demo_preview.html) — golden example：客户管理 / 订单管理 / 财务对账 3 模块
- [`examples/generic/demo_simulated.html`](examples/generic/demo_simulated.html) — 演示样例：项目管理 / 任务协作 / 审批中心 / 报表看板 4 模块（含审批流）

> 示例业务场景、字段、数据全部虚构，仅供参考，不对应任何真实客户，也不取自任何真实项目的代码或界面。界面为交互确认用途，不追求美术；客户只确认信息完整性与逻辑准确性。

### 3. 客户提反馈 → 每轮改 DEMO + 自动 Git 打标签

客户说「加个客户管理模块」「订单提交要主管审批」，Skill 改方案 + DEMO，自动 `git commit` 并打标签（`demo-v2` / `demo-v3`…），每轮都有客户看得见的产物，绝不空转。

### 4. 开发前强制准入 Gate —— 想清楚才动手

客户说"可以了"后不急着写代码，而是按五大域 25 项逐条核对：功能范围、前端交互、后端数据流、账号权限、部署与密钥。**全部确认、形成完整认知才开发**；有缺口就只问几项、补齐再放行。从根上避免"带着空洞开工、做到一半返工"。

### 5. 云服务器配置详细教程 —— 客户自配也能照着做

需要客户自己买服务器/配域名/备案时，输出逐屏照做的 step-by-step 教程，并明确「该发给我什么」（公网 IP、环境版本、库名、域名…）与「不要发给我」（密码、密钥、token…）两份清单——客户在后台自己填密钥，只把非敏感信息交给我。

### 6. 确认后按规范开发 → 上线 → 自动同步 + 自然语言回退

Gate 通过后按统一前后端开发规范与框架落地（逐模块开发卡、分层结构、按钮↔逻辑解耦、权限 denyAll、MOCK 分级），不确定就提问、确认后再写；上线 push 触发 Webhook 自动部署，客户说「回退到上一版」即回滚并同步。

---

## 核心理念

这套 Skill 融合了两条线的精华：

- **引导骨架**（参考 `a7s-builder`）：愿望 → 计划 → 预览 → 定制 → 上线；7 条铁律、立项对齐、`--plan` 先预览后落盘、增量 `--add`、强制定制（不许停在 sample 屏）。
- **Harness 基因**（来自真实企业工作台交付）：数据基线锁定、逐模块授权、先定输入输出与验收点再实现、按钮 ↔ Skill 解耦、MOCK/真实严格分级、权限 denyAll、决策日志。

**最关键的设计**：Harness 不是一份静态规范，而是**生成项目自带的活文档 `AGENTS.md`**——每完成一次客户确认就追加一条约束，Agent 每次会话先读它，规范「长在客户项目里」，跨会话不丢上下文。

---

## 安装

本仓库就是一个标准 Skill 目录。放到你所用 Agent 的 skills 目录即可被识别：

**WorkBuddy**
```bash
# 克隆到你的 skills 目录（路径按实际调整）
git clone https://github.com/ellenfengyunjing/enterprise-workbench-builder.git \
  "你的 skills 目录/enterprise-workbench-builder"
```
重启 / 刷新后，在对话里提到「帮我做个 XX 工作台」「业务自动化系统」「把需求做成可交互 DEMO」即会自动触发。

**Claude Code / Codex**
将仓库放到对应的 skills 目录（如 `~/.claude/skills/` 或项目级 `.workbuddy/skills/`），按各平台的 Skill 加载规范注册 `SKILL.md`。

**依赖**：Python 3.9+（四个脚本均为标准库，无需 `pip install`）。Node 仅在运行生成的前端项目时需要。

---

## 使用教程（完整一轮流程）

### Round 0 · 立项五问

直接对 Agent 说：

> 帮我给客户做一个 XX 工作台

Skill 只问五个必备问题：

1. **给谁用？** 国内 / 海外
2. **想做成什么形式？** 网页工作台 / 飞书+Codex/WorkBuddy 自动化 / 两者结合 / 不确定
3. **做哪些模块？** 说名字即可，如"客户管理、订单、对账、审批"
4. **有参考的网页链接或截图吗？** 有 → 发链接或放进文件夹；没有 → 回复"没有"（只借鉴信息组织，不会抄真实项目代码/界面）
5. **有现成资料吗？** 有 → 放进一个文件夹告诉我路径；没有 → 回复"没有"

回答后 Skill 立刻输出：实现形态决策 + 部署决策 + 云服务器采购配置清单 + 模块清单草案。**不会**在此时追问字段细节或索要账号密码。

> 若有资料文件夹，Skill 会执行 `python scripts/read_intake.py <文件夹路径>`，自动读完所有文档，输出「理解摘要 + 待确认缺口清单（≤5 项）」，只追问缺口，不让你重复填表。

### Round 1 · 看方案 + DEMO

Skill 用 PLAN 模式给出文字方案（模块划分、数据流转、审批、权限、外部依赖），并生成一个可点击的 HTML DEMO。

打开 DEMO，按你（或客户）的真实想法提反馈，例如：

- 「加一个客户管理模块」
- 「订单提交要能多人审批」
- 「物流状态不用审批，但要能导出 Excel」
- 「财务对账还要加上平台手续费字段」

### Round 2..N · 反馈迭代

每轮 Skill 会：

1. 按反馈改方案 + 改 DEMO
2. 自动 `git commit` 并打标签（`demo-v2`…）
3. 用固定格式收尾：

```
改动已完成 ✓（改了：…）
当前版本：demo-vN（已自动保存）
还需要你确认：{≤3 个问题，或"暂时没有，可以继续"}
下一步：{确认后进入 XX / 我继续完善 YY}
```

循环直到客户确认「前端和方案 OK」。

### 开发前 · 后端准入 Gate（强制）

客户说"可以了/开始做"后，**不会立刻写代码**。Skill 先按 `prompts/backend-gate.md` 逐项核对五大域 25 项必备信息：

| 域 | 核对什么 |
|---|---|
| A 功能范围 | 模块冻结、使用者、输入输出、主链路、验收点 |
| B 前端交互 | DEMO 已确认、字段、按钮动作、审批状态机、参考处理 |
| C 后端数据流 | 字段来源、模块流转、存储迁移、外部依赖、数据口径 |
| D 账号权限 | 角色、模块级+对象级权限、审批权限、denyAll |
| E 部署与密钥 | 形态/技术栈锁定、部署责任、密钥方案、预算护栏 |

- **全绿** → 输出《准入判定表》+ 逐模块授权，进入开发
- **有缺项** → 不开发，只问 ≤3 个缺口，补齐后重跑 Gate
- 目的：确保对业务功能、前端交互、后端数据流、账号权限有**完整、无歧义的认知**后才动手，避免返工

### Round N+1 · 前后端开发（按规范框架）

Gate 通过后，按 `prompts/dev-spec.md` 的统一框架开发：逐模块建「模块开发卡」→ 统一前后端分层结构 → 遵守编码/接口/权限/MOCK 规范 → 先打通 1 条 P0 主链路 MVP → 逐模块解锁。此阶段可选用仓库内的底座模板：

- `templates/web-vue-springboot/` — 国内私有部署底座（Vue3 + Spring Boot + MySQL）
- `templates/web-cloudflare/` — 海外边缘部署底座（Cloudflare / Railway / Vercel）
- `templates/workflow-feishu/` — 无网页的飞书 + Codex/WorkBuddy 自动化体系形态

开发中遇到任何不确定（字段来源、枚举、审批人、权限边界…）都会**主动提问**，一次 ≤3 个、带默认建议，确认后才落地，每轮都给你看得见的进展。

### 上线 · 客户自配云服务器详细教程

若服务器/域名/备案需客户本人操作，`prompts/server-setup-guide.md` 会输出**逐屏照做教程**（腾讯云轻量 / Railway / Cloudflare / 飞书形态四选一），并明确两份清单：

- ✅ **该发给我什么**：公网 IP、OS/环境版本、库名与库用户名、桶名/地域/域名、仓库地址、环境变量名清单
- ❌ **不要发给我**：服务器/数据库密码、SecretKey、token、验证码、`.env` 内容——你在后台自己填，我只给变量名与填写说明

### 上线与运维

- 部署：`python scripts/sync_deploy.py config --target domestic|overseas` 生成采购与配置清单，`webhook` 子命令给出自动部署脚本。
- 回退：直接说「回退到上一版」，Skill 执行 `python scripts/git_auto.py rollback --last`，再同步云端。
- 密钥：只填在云厂商后台的 Variables / 机密文件里，**绝不进代码、不发给我**。

---

## 命令参考

四个脚本均为 Python 标准库实现，`python <script>.py --help` 查看完整参数。

| 脚本 | 作用 | 典型用法 |
|---|---|---|
| `scripts/read_intake.py` | 读客户资料文件夹 → 理解摘要 + 待确认缺口（≤5 项） | `python scripts/read_intake.py ./客户资料 -o intake.md` |
| `scripts/gen_demo.py` | 模块卡 JSON → 单文件可点击 HTML DEMO | `python scripts/gen_demo.py module-cards.json -o demo.html` |
| `scripts/git_auto.py` | commit / 打标签 / 日志 / 回退 + 敏感文件拦截 | `python scripts/git_auto.py commit -m "加客户模块" --tag demo-v2` |
| `scripts/sync_deploy.py` | 部署配置 / Webhook 脚本 / push 同步 | `python scripts/sync_deploy.py config --target domestic` |

**模块卡契约**（`registry/module-card.schema.json`）：每个模块统一抽象成「使用者 / 输入 / 输出 / 流转 / 审批 / 权限 / 外部依赖 / 字段 / 按钮」，与具体业务无关。这是驱动 DEMO 生成与后续开发的中间产物。参考 [`examples/generic/module-cards.sample.json`](examples/generic/module-cards.sample.json)。

---

## 目录结构

```
enterprise-workbench-builder/
├── SKILL.md                      # 入口：铁律、轮次路由、核心机制（Agent 必读）
├── START.md                      # 自包含百科：部署矩阵 / 规范全文 / FAQ（按需 grep）
├── AGENTS.md                     # 生成项目自带的「活文档宪法」模板
├── README.md                     # 本文件
├── prompts/                      # 各轮次引导话术（按需加载）
│   ├── q1-kickoff.md             #   立项五问
│   ├── q2-incremental.md         #   渐进追问（只追缺口）
│   ├── plan-mode.md              #   PLAN 模式出方案
│   ├── demo-feedback.md          #   DEMO 反馈迭代
│   ├── backend-gate.md           #   ★ 后端开发准入 Gate（五大域25项，全绿才开工）
│   ├── dev-spec.md               #   ★ 前后端开发规范与框架（Gate 后执行）
│   ├── server-setup-guide.md     #   ★ 云服务器配置 step-by-step 教程（客户自配时）
│   └── deploy-guide.md           #   部署选型与报价
├── registry/                     # 决策数据与契约（程序读取，不进上下文）
│   ├── deploy-presets.json       #   国内/海外部署预设与价格锚点
│   ├── module-card.schema.json   #   模块卡契约
│   └── mock-levels.json          #   MOCK 四级定义
├── scripts/                      # 可执行脚本（标准库，实测通过）
│   ├── read_intake.py
│   ├── gen_demo.py
│   ├── git_auto.py
│   └── sync_deploy.py
├── templates/                    # 开发轮底座索引
│   ├── html-demo/                #   HTML DEMO 说明
│   ├── web-vue-springboot/       #   国内栈底座
│   ├── web-cloudflare/           #   海外栈底座
│   └── workflow-feishu/          #   飞书自动化体系形态
└── examples/generic/             # 虚构通用示例（仅供参考，非真实项目）
    ├── README.md
    ├── module-cards.sample.json
    ├── module-cards.simulated.json
    ├── demo_preview.html
    └── demo_simulated.html
```

**渐进式上下文加载**：Agent 每次只读 `SKILL.md`，再按轮次按需加载 `prompts/` 与 `START.md` 相关段落，绝不一次性把全部知识塞进上下文。

---

## 技术栈与部署

| 场景 | 前端 | 后端 | 数据库 | 承载 |
|---|---|---|---|---|
| 国内（默认） | Vue3 + Vite + Element Plus | Spring Boot 3.5（单体） | MySQL 8.4 | 腾讯云 / 阿里云轻量 2核4G + 宝塔面板 + 私有 Git 仓 + Webhook |
| 海外（推荐） | Next.js / Vue3 | Node/Python 服务 或 Cloudflare Workers | Postgres / D1 | Railway（含数据库）/ Cloudflare / Vercel，push 自动部署 |

- 国内：对象存储用 COS / OSS 私有桶；内地服务器需 ICP 备案（实名 1–3 天 + 备案约 3 工作日），备案期间不能正式上线。
- 海外：域名可选、绑定即时生效、无需备案。
- 价格均为**锚点**，`registry/deploy-presets.json` 标注了刷新方式；输出采购指引前 Skill 会联网核实官方最新价。

---

## Harness 规范

生成项目根目录的 `AGENTS.md` 是「宪法」，核心约束：

- **8 条铁律**：客户语言优先 / 首轮只定位 / 查实时不背旧数据 / 技术栈确认即锁定 / 先 PLAN 后落盘 / 密钥 hygiene / 预算护栏 / 逐模块授权。
- **数据基线**：基础表（用户 / 配置 / 文件 / 任务）+ 业务表按需新增，迁移只增不改。
- **权限**：对象级 denyAll，按角色显式授权可见 / 可编辑。
- **MOCK 四级**：L0 假数据 → L1 只读真实 → L2 受限写 → L3 全自动；所有产物强制带 `mockLevel` 标记。
- **决策日志**：每次客户确认追加一条约束到 AGENTS.md，每改必记录，跨会话不丢。

---

## 许可

Proprietary — 内部交付资产。商用需授权，禁止转售 Skill 包本身。示例数据与界面均为脱敏 / 模拟内容。
