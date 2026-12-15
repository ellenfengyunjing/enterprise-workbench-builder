#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
gen_demo.py — 模块卡 JSON → 单文件可点击 HTML 交互 DEMO

用法：
  python gen_demo.py <module-cards.json> -o demo.html
  python gen_demo.py --sample -o demo.html        # 用内置样例生成，先看效果

输入契约：registry/module-card.schema.json（module_id/name/fields/buttons/approval/permissions…）
输出：一个内联 CSS/JS 的 HTML 文件，双击即开，零依赖零后端，全假数据（MOCK=L0）。

DEMO 用于"确认交互逻辑与信息完整性"，不是最终 UI。
"""
import argparse
import json
import os
import sys
import html
from datetime import datetime

SAMPLE = [
    {
        "module_id": "customer", "name": "客户管理", "priority": "P0",
        "owner_roles": ["运营", "客服"],
        "inputs": ["手工录入", "Excel 导入"],
        "outputs": ["客户列表", "详情表单"],
        "fields": [
            {"key": "name", "label": "客户名称", "type": "text", "required": True, "source": "手工录入"},
            {"key": "country", "label": "国家/地区", "type": "select", "options": ["美国", "德国", "中国"], "source": "手工录入"},
            {"key": "owner", "label": "负责人", "type": "text", "source": "手工录入"},
            {"key": "status", "label": "状态", "type": "status", "source": "系统自动"},
        ],
        "buttons": [
            {"key": "customer.add", "label": "新增客户", "triggers": "打开新增表单"},
            {"key": "customer.import", "label": "导入 Excel", "triggers": "上传文件→批量写入"},
        ],
        "approval": {"required": False},
        "permissions": {"view": ["管理员", "普通成员"], "edit": ["管理员"]},
        "mock_level": "L0",
    },
    {
        "module_id": "order", "name": "订单管理", "priority": "P0",
        "owner_roles": ["运营"],
        "inputs": ["客户管理", "手工录入"],
        "outputs": ["订单列表", "对账报表"],
        "flow": {"from": ["客户管理"], "to": ["对账"], "trigger": "manual"},
        "fields": [
            {"key": "order_no", "label": "订单号", "type": "text", "required": True, "source": "系统自动生成"},
            {"key": "customer", "label": "客户", "type": "select", "options": ["Acme Inc", "Globex"], "source": "来自客户管理"},
            {"key": "amount", "label": "金额", "type": "money", "source": "手工录入"},
            {"key": "status", "label": "审批状态", "type": "status", "source": "审批流"},
        ],
        "buttons": [
            {"key": "order.submit", "label": "提交审批", "triggers": "状态→待审, 通知审批人"},
            {"key": "order.export", "label": "导出对账", "triggers": "生成 Excel 报表"},
        ],
        "approval": {"required": True, "levels": 1, "approver": "主管", "statuses": ["草稿", "待审", "通过", "驳回"]},
        "permissions": {"view": ["管理员", "普通成员"], "edit": ["管理员", "普通成员"]},
        "mock_level": "L0",
    },
    {
        "module_id": "reconcile", "name": "对账", "priority": "P1",
        "owner_roles": ["财务"],
        "inputs": ["订单管理"], "outputs": ["对账报表"],
        "fields": [
            {"key": "period", "label": "对账周期", "type": "text", "source": "手工选择"},
            {"key": "total", "label": "应收合计", "type": "money", "source": "来自订单管理"},
            {"key": "status", "label": "状态", "type": "status", "source": "系统自动"},
        ],
        "buttons": [{"key": "reconcile.run", "label": "生成对账单", "triggers": "汇总订单→出报表"}],
        "approval": {"required": False},
        "permissions": {"view": ["管理员"], "edit": ["管理员"]},
        "mock_level": "L0",
    },
]

def esc(s):
    return html.escape(str(s if s is not None else ""))


def field_input(f):
    """生成一个字段的可视化控件（只读展示 + 标注来源）"""
    t = f.get("type", "text")
    label = esc(f.get("label", f.get("key", "字段")))
    req = ' <span class="req">*</span>' if f.get("required") else ""
    src = esc(f.get("source", ""))
    hint = f'<span class="src">来源:{src}</span>' if src else ""
    if t == "select":
        opts = "".join(f'<option>{esc(o)}</option>' for o in f.get("options", []) or ["选项A", "选项B"])
        ctrl = f'<select><option>请选择</option>{opts}</select>'
    elif t == "status":
        ctrl = '<span class="badge badge-warn" data-status>草稿</span>'
    elif t in ("textarea",):
        ctrl = '<textarea rows="2" placeholder="假数据演示"></textarea>'
    else:
        ph = "0.00" if t == "money" else ("2026-01-01" if t == "date" else ("123" if t == "number" else "假数据演示"))
        ctrl = f'<input type="text" placeholder="{ph}">'
    return f'''<div class="field"><div class="flabel">{label}{req}{hint}</div>{ctrl}</div>'''


def render_module(m, roles):
    mid = m.get("module_id", "module")
    name = esc(m.get("name", mid))
    priority = esc(m.get("priority", "P1"))
    owner = "、".join(esc(r) for r in m.get("owner_roles", [])) or "未确认"
    mock = esc(m.get("mock_level", "L0"))

    fields = "".join(field_input(f) for f in m.get("fields", [])) or '<p class="muted">（此模块字段待确认，请反馈）</p>'

    buttons = []
    for b in m.get("buttons", []) or []:
        key = esc(b.get("key", ""))
        label = esc(b.get("label", key))
        trig = esc(b.get("triggers", ""))
        buttons.append(
            f'<button class="act" data-btn="{key}" data-trig="{trig}">{label}'
            + (f'<span class="trig">↳ {trig}</span>' if trig else '')
            + '</button>'
        )
    if not buttons:
        buttons.append('<button class="act" data-btn="noop">保存<span class="trig">↳ 演示动作</span></button>')

    approval = m.get("approval", {}) or {}
    if approval.get("required"):
        approver = esc(approval.get("approver", "审批人"))
        statuses = approval.get("statuses") or ["草稿", "待审", "通过", "驳回"]
        flow = '<span class="flow-node"> → </span>'.join(f'<span class="flow-node">{esc(s)}</span>' for s in statuses)
        approval_html = f'''<div class="approve"><b>⚑ 需要审批</b>（{approval.get('levels', 1)} 级 · {approver}）
            <div class="flow">{flow} <button class="tiny" data-approve>切换状态</button></div></div>'''
    else:
        approval_html = '<div class="approve muted">✓ 无需审批，提交即生效</div>'

    perms = m.get("permissions", {}) or {}
    view = "、".join(esc(r) for r in perms.get("view", ["管理员", "普通成员"]))
    edit = "、".join(esc(r) for r in perms.get("edit", ["管理员"]))
    deps = "、".join(esc(d) for d in m.get("external_deps", [])) or "无"
    flow = m.get("flow", {}) or {}
    frm = "、".join(esc(x) for x in flow.get("from", [])) or "—"
    to = "、".join(esc(x) for x in flow.get("to", [])) or "—"

    return f'''<section class="module" id="mod-{esc(mid)}" data-module>
      <div class="mhead">
        <h2>{name}</h2>
        <div class="meta">
          <span class="pill">{priority}</span>
          <span class="pill gray">使用者:{owner}</span>
          <span class="pill gray">MOCK:{mock}</span>
        </div>
      </div>
      <div class="mbanner">
        <span>使用者：{owner}</span>
        <span>数据流转：{frm} → 本模块 → {to}</span>
        <span>可见角色：{view} ｜ 可编辑：{edit}</span>
        <span>外部依赖：{deps}</span>
      </div>
      <div class="fields">{fields}</div>
      <div class="actions">{approval_html}<div class="btnrow">{''.join(buttons)}</div></div>
    </section>'''


def build_html(modules, project_name="我的工作台"):
    roles = []
    for m in modules:
        for r in (m.get("permissions", {}) or {}).get("view", []):
            if r not in roles:
                roles.append(r)
        for r in (m.get("owner_roles", []) or []):
            if r not in roles:
                roles.append(r)
    if not roles:
        roles = ["管理员", "普通成员"]

    nav = "".join(
        f'<a href="#mod-{esc(m.get("module_id", "m"))}" class="navitem">{esc(m.get("name", m.get("module_id")))}'
        + (' <span class="p0">核心</span>' if m.get("priority") == "P0" else '')
        + '</a>'
        for m in modules
    )
    sections = "".join(render_module(m, roles) for m in modules)
    role_opts = "".join(f'<option value="{esc(r)}">{esc(r)}</option>' for r in roles)
    ts = datetime.now().strftime("%Y-%m-%d %H:%M")

    return f'''<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(project_name)} · 交互 DEMO（MOCK=L0）</title>
<style>
:root{{--bg:#f5f6f8;--card:#fff;--ink:#1f2329;--sub:#646a73;--line:#e5e6eb;--brand:#3370ff;--warn:#ff7d00;--ok:#00b42a}}
*{{box-sizing:border-box}}body{{margin:0;font:14px/1.6 -apple-system,"Segoe UI","Microsoft YaHei",sans-serif;background:var(--bg);color:var(--ink)}}
header{{background:#1f2329;color:#fff;padding:14px 22px;display:flex;align-items:center;gap:16px;flex-wrap:wrap}}
header h1{{font-size:17px;margin:0;font-weight:600}}
.tag{{background:#ff7d00;color:#fff;font-size:11px;padding:2px 8px;border-radius:10px}}
.hdr-right{{margin-left:auto;display:flex;align-items:center;gap:10px;font-size:12px;color:#c9cdd4}}
.hdr-right select{{padding:4px 8px;border-radius:6px;border:1px solid #4e5359;background:#2a2e33;color:#fff}}
.wrap{{display:flex;min-height:calc(100vh - 52px)}}
nav{{width:210px;background:#fff;border-right:1px solid var(--line);padding:16px 0;flex-shrink:0}}
nav .navtitle{{font-size:11px;color:var(--sub);padding:0 18px 8px;letter-spacing:1px}}
.navitem{{display:block;padding:10px 18px;color:var(--ink);text-decoration:none;border-left:3px solid transparent}}
.navitem:hover{{background:#f2f5ff;border-left-color:var(--brand);color:var(--brand)}}
.p0{{font-size:10px;background:#e8f3ff;color:var(--brand);padding:1px 5px;border-radius:6px;margin-left:4px}}
main{{flex:1;padding:22px 28px;max-width:1100px}}
.tip{{background:#fff8e6;border:1px solid #ffe0a3;color:#8a5a00;padding:10px 14px;border-radius:8px;margin-bottom:18px;font-size:13px}}
.module{{background:var(--card);border:1px solid var(--line);border-radius:10px;margin-bottom:20px;overflow:hidden}}
.mhead{{padding:14px 18px;border-bottom:1px solid var(--line);display:flex;align-items:center;gap:12px}}
.mhead h2{{font-size:16px;margin:0}}.meta{{margin-left:auto;display:flex;gap:6px;flex-wrap:wrap}}
.pill{{font-size:11px;background:#e8f3ff;color:var(--brand);padding:2px 8px;border-radius:10px}}
.pill.gray{{background:#f2f3f5;color:var(--sub)}}
.mbanner{{background:#fafbfc;border-bottom:1px solid var(--line);padding:9px 18px;display:flex;gap:20px;flex-wrap:wrap;font-size:12px;color:var(--sub)}}
.fields{{padding:16px 18px;display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:12px 18px}}
.field input,.field select,.field textarea{{width:100%;padding:7px 9px;border:1px solid var(--line);border-radius:6px;background:#fff;color:var(--ink);font-size:13px}}
.flabel{{font-size:12px;color:var(--sub);margin-bottom:5px;display:flex;gap:6px;align-items:center;flex-wrap:wrap}}
.req{{color:red}}.src{{font-size:10px;color:#86909c;background:#f2f3f5;padding:1px 5px;border-radius:4px}}
.badge{{font-size:11px;padding:3px 9px;border-radius:10px;display:inline-block}}
.badge-warn{{background:#fff3e8;color:var(--warn)}}.badge-ok{{background:#e8ffea;color:var(--ok)}}
.actions{{padding:12px 18px 18px;border-top:1px dashed var(--line)}}
.approve{{font-size:12px;color:var(--sub);margin-bottom:10px}}
.flow{{margin-top:6px;display:flex;align-items:center;gap:4px;flex-wrap:wrap}}
.flow-node{{background:#f2f3f5;padding:3px 9px;border-radius:5px}}
.tiny{{font-size:11px;padding:3px 8px;border:1px solid var(--line);background:#fff;border-radius:5px;cursor:pointer}}
.btnrow{{display:flex;gap:10px;flex-wrap:wrap}}
.act{{background:var(--brand);color:#fff;border:0;padding:8px 14px;border-radius:6px;cursor:pointer;font-size:13px;text-align:left}}
.trig{{display:block;font-size:10px;opacity:.85;font-weight:400}}
.muted{{color:var(--sub)}}
#toast{{position:fixed;bottom:24px;left:50%;transform:translateX(-50%);background:#1f2329;color:#fff;padding:10px 18px;border-radius:8px;opacity:0;transition:.25s;pointer-events:none;font-size:13px;z-index:99}}
footer{{text-align:center;color:var(--sub);font-size:11px;padding:18px}}
</style></head><body>
<header>
  <h1>{esc(project_name)} <span class="tag">交互 DEMO · MOCK=L0 · 假数据</span></h1>
  <div class="hdr-right">
    <label>切换角色视角：</label>
    <select id="roleSel">{role_opts}</select>
  </div>
</header>
<div class="wrap">
  <nav><div class="navtitle">业务模块</nav>{nav}</nav>
  <main>
    <div class="tip">👀 这是<strong>交互确认用的 DEMO</strong>：点导航看各模块、填字段、点按钮、切审批状态、切角色视角。全部是假数据，只确认「模块齐不齐 / 字段够不够 / 审批权限流转对不对」，不用管样式。哪里不对直接反馈，我会出新版本。</div>
    {sections}
  </div>
  <footer>生成时间 {ts} ｜ MOCK=L0 ｜ 由 enterprise-workbench-builder 生成 ｜ 非最终界面</footer>
</div>
<div id="toast"></div>
<script>
function toast(msg){{var t=document.getElementById('toast');t.textContent=msg;t.style.opacity=1;clearTimeout(window._tt);window._tt=setTimeout(()=>t.style.opacity=0,1800)}}
document.querySelectorAll('[data-btn]').forEach(b=>b.addEventListener('click',()=>{{
  var t=b.getAttribute('data-trig');toast('【演示】'+b.childNodes[0].textContent.trim()+(t?' → '+t:'（演示动作，未接后端）'));
}}));
document.querySelectorAll('[data-approve]').forEach(b=>b.addEventListener('click',()=>{{
  var s=b.closest('.approve').querySelector('[data-status]');
  var arr=['草稿','待审','通过','驳回'];var i=arr.indexOf(s.textContent);s.textContent=arr[(i+1)%arr.length];
  s.className=(['通过'].includes(s.textContent)?'badge badge-ok':'badge badge-warn');
  toast('审批状态切换为：'+s.textContent+'（演示）');
}}));
document.getElementById('roleSel').addEventListener('change',e=>{{
  toast('已切换到「'+e.target.value+'」视角（演示：实际权限以方案确认为准）');
}});
</script></body></html>'''


def main():
    ap = argparse.ArgumentParser(description="模块卡 JSON → 单文件 HTML 交互 DEMO")
    ap.add_argument("input", nargs="?", help="module-cards.json 路径")
    ap.add_argument("-o", "--output", default="demo.html", help="输出 HTML 路径")
    ap.add_argument("--sample", action="store_true", help="用内置样例生成，先看效果")
    ap.add_argument("--name", default="我的工作台", help="项目名（显示在标题）")
    a = ap.parse_args()

    if a.sample:
        modules = SAMPLE
    elif a.input:
        try:
            data = json.load(open(a.input, encoding="utf-8"))
        except FileNotFoundError:
            print(f"❌ 找不到文件: {a.input}", file=sys.stderr); sys.exit(2)
        except json.JSONDecodeError as e:
            print(f"❌ JSON 解析失败: {e}", file=sys.stderr); sys.exit(2)
        modules = data.get("modules", data) if isinstance(data, dict) else data
    else:
        print("用法: gen_demo.py <module-cards.json> -o demo.html  |  gen_demo.py --sample -o demo.html", file=sys.stderr)
        sys.exit(1)

    if not isinstance(modules, list) or not modules:
        print("❌ 模块卡为空或格式错误（需为模块数组）", file=sys.stderr)
        sys.exit(2)

    out = os.path.abspath(a.output)
    d = os.path.dirname(out)
    if d and not os.path.isdir(d):
        os.makedirs(d, exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        f.write(build_html(modules, a.name))
    names = "、".join(m.get("name", "?") for m in modules)
    print(f"✅ DEMO 已生成：{out}")
    print(f"   模块数：{len(modules)}（{names}）")
    print(f"   MOCK=L0 假数据 · 双击即可打开 · 非最终界面")


if __name__ == "__main__":
    main()
