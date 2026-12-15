# Golden Example · 通用业务工作台（虚构示例）

> 本目录是 Skill 的"标准答案样例"：展示从立项五问 → 模块卡 → HTML DEMO 的完整产物长什么样。
> 客户来了新需求，Agent 照这个格式套即可。
> **免责声明**：本目录所有业务场景、模块名、字段、数据均为**虚构示例，仅供参考**，不对应任何真实客户，也不取自任何真实项目的代码或界面。

## 文件

| 文件 | 用途 |
|---|---|
| `module-cards.sample.json` | 模块卡契约的标准写法（3 个通用模块：客户管理/订单管理/财务对账）；真实客户按此格式替换 |
| `module-cards.simulated.json` | 多模块 + 审批流演示（4 个通用模块：项目管理/任务协作/审批中心/报表看板） |
| `demo_preview.html` | 由 `gen_demo.py` 生成的单文件交互 DEMO（MOCK=L0 假数据，双击即开） |
| `demo_simulated.html` | 4 模块 + 2 级审批流的交互 DEMO |

## 演示的流水线（完整走一遍）

1. **立项五问**：给谁用？→ 本例按国内栈｜实现形式？→ 网页工作台｜做哪些模块？→ 客户管理、订单管理、财务对账｜参考链接/截图？→ 无｜资料文件夹？→ 无
2. **部署决策**：国内栈 → 腾讯云轻量 + 宝塔（含 DB）→ 采购清单（见 `prompts/deploy-guide.md`）
3. **模块卡**：按通用场景写 3 张卡，字段/按钮/审批/权限齐全（见 json）
4. **生成 DEMO**：
   ```bash
   python scripts/gen_demo.py examples/generic/module-cards.sample.json \
     -o examples/generic/demo_preview.html --name "通用业务工作台"
   ```
5. **客户看 DEMO 反馈**：例如"订单管理加个'预计交付日'字段"→ 改 json → 重跑 → `git_auto.py commit --tag demo-v2`
6. **过准入 Gate**：DEMO 确认后，按 `prompts/backend-gate.md` 逐项核对必备信息，全绿才进入后端开发
7. **确认后开发**：复制生成项目 AGENTS.md 宪法 → 逐模块授权 → 先 P0 主链路（客户→订单→对账）MVP

## 关键映射（体现"通用抽象"）

- `buttons[].key`（如 `order.submit`）→ 前端只发 buttonKey，后端映射表处理（按钮↔Skill 解耦）
- `approval` → 状态机（草稿→待审→通过/驳回）与审批权限
- `permissions` → 角色可见/可编辑，后端默认 denyAll
- `external_deps` → 开发时映射到具体 Skill/API/数据源

## 复用提示

换任何客户/行业——只改 `module-cards.json` 的模块名、字段、按钮、审批、依赖，`gen_demo.py` 不变，整套流程通用。这体现了"模块跟随客户、业务无关"的设计。
