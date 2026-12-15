# Golden Example · 跨境运营工作台（脱敏）

> 本目录是 Skill 的"标准答案样例"：展示从立项三问 → 模块卡 → HTML DEMO 的完整产物长什么样。
> 客户来了新需求，Agent 照这个格式套即可。

## 文件

| 文件 | 用途 |
|---|---|
| `module-cards.sample.json` | 模块卡契约的标准写法（3个模块：竞品集合/选品调研/Listing生成）；真实客户按此格式替换 |
| `demo_preview.html` | 由 `gen_demo.py` 生成的单文件交互 DEMO（MOCK=L0 假数据，双击即开） |

## 演示的流水线（完整走一遍）

1. **立项三问**：国内/海外？→ 选跨境（海外买家+国内团队，本例按海外栈）｜哪些模块？→ 竞品集合、选品调研、Listing生成｜资料文件夹？→ 有小清工作台脱敏资料
2. **部署决策**：海外栈 → Railway（含 DB）→ 采购清单（见 `prompts/deploy-guide.md`）
3. **模块卡**：从资料提炼 3 张卡，字段/按钮/审批/权限/外部依赖齐全（见 json）
4. **生成 DEMO**：
   ```bash
   python scripts/gen_demo.py examples/xiaoqing/module-cards.sample.json \
     -o examples/xiaoqing/demo_preview.html --name "小清跨境运营工作台"
   ```
5. **客户看 DEMO 反馈**：例如"选品调研加个'目标市场'字段"→ 改 json → 重跑 → `git_auto.py commit --tag demo-v2`
6. **确认后开发**：复制生成项目 AGENTS.md 宪法 → 逐模块授权 → 先 P0 主链路（竞品→调研→Listing）MVP

## 关键映射（体现"通用抽象"）

- 模块卡里的 `external_deps`（卖家精灵MCP / 选品Skill）→ 开发时映射到具体 Skill/API
- `buttons[].key`（如 research.run）→ 前端只发 buttonKey，后端映射表处理（按钮↔Skill 解耦）
- `approval.required` → 状态机（草稿→待审→通过/驳回）与审批权限
- `permissions` → 角色可见/可编辑，后端默认 denyAll

## 复用提示

换任何客户/行业——只改 `module-cards.json` 的模块名、字段、按钮、审批、依赖，`gen_demo.py` 不变，整套流程通用。这就是 v0.2 "模块跟随客户、业务无关"的落点。
