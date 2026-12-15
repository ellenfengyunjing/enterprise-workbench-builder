# 模板：单文件 HTML 交互 DEMO

## 用途
前端先行的核心产物。**任何后端代码之前**先给客户一个能点的假数据页面，确认交互逻辑。

## 生成方式（优先）
```bash
python <skill>/scripts/gen_demo.py <module-cards.json> -o demo.html --name "客户项目名"
python <skill>/scripts/gen_demo.py --sample -o demo.html    # 没模块卡时先看样例效果
```

输入契约见 `<skill>/registry/module-card.schema.json`。脚本已实现：
- 左侧模块导航（客户所有模块）
- 每模块字段（标注来源）、按钮（标注触发什么）
- 审批状态可切换、角色视角可切换
- 顶部显著标注 MOCK=L0 假数据

## 何时手写而非脚本生成
客户模块 >8 个、或需要特殊交互（甘特图/地图/拖拽）时，以脚本产物为骨架手工扩展，保持：
- 单 HTML 文件、内联 CSS/JS、零依赖、双击即开
- 全部假数据，不接真实接口、不收密钥
- 界面标注字段来源 / 按钮触发 / 审批人

## DEMO 红线
- 只确认逻辑，不问美术（样式 Skill 自行设计）
- 明确说"这是 DEMO 假数据"，绝不暗示真实跑通
- 客户确认后才进入正式界面设计与后端开发
