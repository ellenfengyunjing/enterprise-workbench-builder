# 模板：国内栈底座（Vue3 + Spring Boot + MySQL）

> 用于国内部署形态。此处只做技术栈索引与复用指引，**不内置、不复制任何真实项目的代码或界面**；底座由 Agent 按客户确认的规范现场生成。

## 技术栈（确认后锁定，写入项目 AGENTS.md §0）
- 前端：Vue3 + Vite + Element Plus
- 后端：Spring Boot 3.5 + MyBatis（单体）
- 数据库：MySQL 8.4（utf8mb4，UTC 存储）
- 鉴权：JWT（管理员/普通成员两类角色）
- 文件：腾讯云 COS / 阿里云 OSS（私有桶）

## 底座生成约定（由 Agent 现场产出，不随 Skill 分发）
- 本模板只约定技术栈与规范，不含任何真实项目源码
- 开发轮由 Agent 按客户确认的模块卡与 AGENTS.md 宪法现场生成骨架与文档
- 关键产物：docs/database-design.md（基线表设计）、docs/module-roadmap.md、docs/skill-button-mapping.md、AGENTS.md

## 复用基因（必须继承）
1. **10 表基线**：基础表（用户/配置/文件/任务）+ 业务表按需新增；迁移只增不改
2. **JWT + 角色**：默认 denyAll，新接口显式声明权限
3. **按钮↔Skill 解耦**：前端只发 buttonKey（如 order.submit），后端映射表处理
4. **MOCK 分级**：L0→L3 逐级解锁，产物带 mockLevel
5. **决策日志**：每轮写 decision-log.md

## 开发顺序（逐模块授权后）
1. 复制底座骨架 → 改 pom.xml / package.json 项目名
2. 配数据库迁移（Flyway/Liquibase，只增）
3. 按模块卡实现：先 1 个 P0 模块打通主链路（MVP / L1）
4. 客户确认基础交互 → 再解锁其余模块与 L2/L3
5. 本地可跑 → 推 GitHub/Gitee 私有仓 → 服务器 Webhook 自动部署

## 部署
见 `scripts/sync_deploy.py config --target domestic` 与 `webhook --target domestic`。
