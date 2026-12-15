#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
read_intake.py — 读客户资料文件夹 → 理解摘要 + 待确认清单（≤5项）

用法：
  python read_intake.py <文件夹路径> [-o intake-summary.md]
  python read_intake.py <文件夹路径> --json -o intake-summary.json

行为：
1. 递归扫描文件夹内文本类资料（md/txt/docx/pdf/xlsx/csv/json/yaml）
2. 抽取：疑似模块名、字段名/表头、角色词、审批/权限/流程线索、外部系统名
3. 检测明文密钥/隐私 → 告警但不写入内容
4. 输出：① 文件清单 ② 理解摘要（读到了什么）③ 待确认清单（≤5，只列影响开发的关键缺口）

注意：这是"机械预读"辅助 Agent，真正的语义理解由 Agent 读文件后完成。
本脚本产出的摘要供 Agent 快速定位，缺口清单供 Agent 生成 ≤5 个追问。
"""
import argparse
import json
import os
import re
import sys
from datetime import datetime

TEXT_EXT = {".md", ".txt", ".docx", ".pdf", ".xlsx", ".xls", ".csv", ".json", ".yaml", ".yml"}
SKIP_DIRS = {"node_modules", ".git", "__pycache__", ".workbuddy", "venv", ".venv", "dist", "build"}

# 业务线索关键词（中英）
MODULE_KW = ["客户", "订单", "对账", "审批", "报表", "库存", "仓储", "物流", "财务", "人事", "员工",
             "采购", "供应商", "产品", "商品", "结算", "发票", "客服", "工单", "选品", "listing",
             "广告", "竞品", "入库", "出库", "客户管理", "crm", "order", "invoice", "report", "approval"]
ROLE_KW = ["管理员", "运营", "客服", "财务", "老板", "主管", "仓管", "采购", "销售", "经理", "员工"]
APPROVAL_KW = ["审批", "审核", "批准", "驳回", "待审", "复核", "签字", "approve", "reject"]
FLOW_KW = ["流转", "触发", "自动", "定时", "同步", "推送", "通知", "导入", "导出", "webhook", "cron"]
DATA_KW = ["飞书", "多维表格", "excel", "数据库", "mysql", "api", "系统", "gsql", "erp", "金蝶", "用友"]
SECRET_PAT = re.compile(r"(api[_-]?key|access[_-]?key|secret|password|passwd|token|密钥|密码)\s*[:=]\s*['\"]?[\w\-]{8,}", re.I)

MAX_FILE_BYTES = 2 * 1024 * 1024  # 单文件最多读 2MB
MAX_TOTAL_FILES = 300


def walk_files(root):
    out = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS and not d.startswith(".")]
        for fn in filenames:
            ext = os.path.splitext(fn)[1].lower()
            if ext in TEXT_EXT:
                p = os.path.join(dirpath, fn)
                try:
                    sz = os.path.getsize(p)
                    if sz <= MAX_FILE_BYTES:
                        out.append((p, sz))
                except OSError:
                    pass
    return out[:MAX_TOTAL_FILES]


def read_text(path):
    ext = os.path.splitext(path)[1].lower()
    try:
        if ext == ".docx":
            import zipfile
            with zipfile.ZipFile(path) as z:
                xml = z.read("word/document.xml").decode("utf-8", "ignore")
            return re.sub(r"<[^>]+>", " ", xml)
        if ext == ".pdf":
            try:
                from pypdf import PdfReader
                return "\n".join((pg.extract_text() or "") for pg in PdfReader(path).pages[:20])
            except Exception:
                return "[PDF 未解析：需 Agent 人工阅读]"
        if ext in (".xlsx", ".xls"):
            try:
                import openpyxl
                wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
                parts = []
                for ws in wb.worksheets[:8]:
                    parts.append(f"[Sheet:{ws.title}]")
                    for row in ws.iter_rows(max_row=15, values_only=True):
                        parts.append(" | ".join(str(c) for c in row if c is not None))
                return "\n".join(parts)
            except Exception:
                return "[表格未解析：需 Agent 人工阅读]"
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            return f.read(MAX_FILE_BYTES)
    except Exception as e:
        return f"[读取失败: {e}]"


def scan(root):
    files = walk_files(root)
    hits = {k: set() for k in ["module", "role", "approval", "flow", "data", "secret"]}
    file_list = []
    total_chars = 0
    for p, sz in files:
        rel = os.path.relpath(p, root)
        file_list.append({"path": rel, "size": sz})
        text = read_text(p)
        total_chars += len(text)
        low = text.lower()
        for kw in MODULE_KW:
            if kw.lower() in low:
                hits["module"].add(kw)
        for kw in ROLE_KW:
            if kw in text:
                hits["role"].add(kw)
        for kw in APPROVAL_KW:
            if kw.lower() in low:
                hits["approval"].add(kw)
        for kw in FLOW_KW:
            if kw.lower() in low:
                hits["flow"].add(kw)
        for kw in DATA_KW:
            if kw.lower() in low:
                hits["data"].add(kw)
        for m in SECRET_PAT.finditer(text):
            hits["secret"].add(rel)

    # 待确认清单：按线索缺失生成（≤5）
    gaps = []
    if not hits["module"]:
        gaps.append({"q": "资料里没识别出明确的业务模块，请直接说要做哪几个模块？（一句话列名字）", "why": "模块是方案与DEMO的基础"})
    if not hits["role"]:
        gaps.append({"q": "这些模块主要给谁用？（如 运营/客服/财务；一句话）", "why": "决定权限矩阵与DEMO角色切换"})
    if not hits["approval"]:
        gaps.append({"q": "哪些环节需要审批，哪些直接生效？（可答'都不需要'）", "why": "审批流影响状态机与按钮设计"})
    if not hits["flow"]:
        gaps.append({"q": "数据怎么流转、有没有自动/定时触发？（可答'都手工'）", "why": "决定模块间连接与触发方式"})
    if not hits["data"]:
        gaps.append({"q": "数据现在放在哪？（Excel/飞书表/现有系统，还是从头录入）", "why": "决定输入输出与导入方案"})
    if hits["secret"]:
        gaps.append({"q": "资料里疑似有明文密钥/密码：" + "、".join(list(hits["secret"])[:3]) + "，请移除并改用环境变量——需要我告诉你怎么设吗？", "why": "安全红线，密钥不进任何产物"})
    gaps = gaps[:5]

    return {
        "scanned_at": datetime.now().isoformat(timespec="seconds"),
        "root": os.path.abspath(root),
        "stats": {"text_files": len(files), "total_chars": total_chars},
        "files": file_list,
        "detected": {k: sorted(v) for k, v in hits.items()},
        "gaps": gaps,
    }


def to_markdown(d):
    det = d["detected"]
    lines = [
        "# 资料理解摘要（机械预读）",
        "",
        f"> 扫描时间：{d['scanned_at']} ｜ 文本资料 {d['stats']['text_files']} 份 ｜ 约 {d['stats']['total_chars']:,} 字符",
        f"> 路径：`{d['root']}`",
        "",
        "## ① 文件清单",
        "",
    ]
    lines += [f"- `{f['path']}` ({f['size']:,} B)" for f in d["files"]] or ["- （未在文本类文件中发现资料；可能是纯图片，需 Agent 人工看或请客户描述）"]
    lines += ["", "## ② 读到了什么（关键词命中）", ""]
    label = {
        "module": "业务模块线索", "role": "角色线索", "approval": "审批线索",
        "flow": "数据流/触发线索", "data": "数据来源线索",
    }
    for k, lb in label.items():
        vals = det.get(k, [])
        lines.append(f"- **{lb}**：{'、'.join(vals[:20]) if vals else '（未发现）'}")
    if det.get("secret"):
        lines += ["", "> ⚠️ **安全告警**：以下文件疑似含明文密钥/密码，已不读取其内容——" + "、".join(det["secret"][:5])]
    lines += ["", "## ③ 待确认清单（≤5，只问这些）", ""]
    if d["gaps"]:
        for i, g in enumerate(d["gaps"], 1):
            lines.append(f"{i}. **{g['q']}**  \n   _为什么：{g['why']}_")
    else:
        lines.append("- 暂无关键缺口，可直接进入方案 + DEMO。")
    lines += ["", "> 说明：本摘要为机械预读，供 Agent 快速定位。**语义理解以 Agent 实际阅读原文件为准**；不要向客户复述关键词，要问人话。"]
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser(description="读客户资料文件夹→理解摘要+待确认清单")
    ap.add_argument("folder", help="客户资料文件夹路径")
    ap.add_argument("-o", "--output", help="输出文件；不填则打印到终端")
    ap.add_argument("--json", action="store_true", help="输出 JSON 而非 Markdown")
    args = ap.parse_args()

    if not os.path.isdir(args.folder):
        print(f"❌ 不是有效文件夹：{args.folder}", file=sys.stderr)
        sys.exit(1)

    result = scan(args.folder)
    content = json.dumps(result, ensure_ascii=False, indent=2) if args.json else to_markdown(result)

    if args.output:
        d = os.path.dirname(os.path.abspath(args.output))
        if d and not os.path.isdir(d):
            os.makedirs(d, exist_ok=True)
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(content)
        print(f"✅ 摘要已写入：{args.output}")
        print(f"   文本资料 {result['stats']['text_files']} 份 ｜ 待确认 {len(result['gaps'])} 项")
    else:
        print(content)


if __name__ == "__main__":
    main()
