# 模板：海外栈底座（Cloudflare / Railway / Vercel）

> 用于海外部署形态。三选一，默认推荐 Railway（含数据库最省心）；追求边缘低成本用 Cloudflare，Next.js 全栈用 Vercel。

## 路线对比

| 路线 | 计算 | 数据库 | 对象存储 | 部署 | 适用 |
|---|---|---|---|---|---|
| **Railway**（默认） | Railway 服务（Node/Python） | 内置 PostgreSQL | Railway Volume / 外接 R2 | 连 GitHub push 自动部署 | 最省心，含 DB |
| Cloudflare | Workers / Pages | D1（SQLite） | R2 | wrangler / GitHub Actions | 边缘、便宜、全球快 |
| Vercel | Next.js 全栈 | 外接 Supabase/Neon | Supabase Storage | Import 仓库自动部署 | Next.js 最快 |

价格锚点见 `registry/deploy-presets.json`（输出前联网核实）。

## 技术栈（确认后锁定，写入项目 AGENTS.md §0）
- 前端：Next.js 或 Vue3
- 后端：Node/Python 服务，或 Cloudflare Workers
- 数据库：Postgres（Railway/Supabase/Neon）或 D1
- 鉴权：JWT / 平台自带认证，默认 denyAll

## 复用基因（与国内栈一致，不因技术栈不同而丢）
1. 数据基线：基础表 + 业务表按需；迁移只增不改；UTC 存储
2. 权限：默认 denyAll，对象级校验在后端
3. 按钮↔Skill 解耦：buttonKey 映射
4. MOCK 分级 L0→L3，产物带 mockLevel
5. 决策日志 decision-log.md

## 开发顺序
1. 建 GitHub 私有仓 → 连平台（Railway/CF/Vercel）
2. 环境变量填平台 Variables（密钥不进代码、不发给我）
3. 先 1 个 P0 模块 MVP（L1 只读真实）上线，客户自测
4. 逐模块解锁 L2/L3，每次 push 自动部署
5. 绑自有域名（可选，即时生效，无需备案）

## 部署
见 `scripts/sync_deploy.py config --target overseas` 与 `webhook --target overseas`。
