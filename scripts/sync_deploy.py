#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
sync_deploy.py — 部署配置生成 + Webhook 指引 + push 同步

用法：
  python sync_deploy.py --refresh                  # 打印"需联网核实"的官方入口清单（价格锚点刷新提示）
  python sync_deploy.py config --target domestic   # 生成国内栈部署配置与照做清单
  python sync_deploy.py config --target overseas   # 生成海外栈（默认 Railway）
  python sync_deploy.py webhook --target domestic  # 生成服务器 Webhook 自动拉取脚本+配置指引
  python sync_deploy.py webhook --target overseas  # 生成 GitHub Actions 自动部署模板
  python sync_deploy.py push -m "live: 更新订单模块" --tag live-v2   # 提交+打标签+推送（触发自动部署）

设计：
- 不索要/不写明文密钥：只生成环境变量占位与"在哪里填"的指引
- push 后由平台/服务器 Webhook 自动部署；本脚本输出"已更新，可自测"的通知话术
- 涉及付费前强制走预算护栏提示
"""
import argparse
import json
import os
import subprocess
import sys
from datetime import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
PRESETS = os.path.join(HERE, "..", "registry", "deploy-presets.json")

OFFICIAL_LINKS = {
    "domestic": [
        "腾讯云轻量应用服务器 https://cloud.tencent.com/product/lighthouse",
        "腾讯云 COS https://cloud.tencent.com/product/cos",
        "阿里云轻量应用服务器 https://www.aliyun.com/product/swas",
        "阿里云 OSS https://www.aliyun.com/product/oss",
        "ICP 备案（工信部/云厂商备案入口）https://beian.miit.gov.cn",
    ],
    "overseas": [
        "Railway 定价 https://railway.com/pricing",
        "Cloudflare Workers 定价 https://developers.cloudflare.com/workers/platform/pricing",
        "Vercel 定价 https://vercel.com/pricing",
        "Supabase 定价 https://supabase.com/pricing",
        "Neon 定价 https://neon.tech/pricing",
    ],
}


def load_presets():
    try:
        with open(PRESETS, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        print(f"⚠️ 读取部署预设失败：{e}", file=sys.stderr)
        return {}


def cmd_refresh():
    print("=" * 60)
    print("部署价格/步骤会变——输出采购指引前，请用联网工具核实以下官方页：")
    print("（本脚本不联网；请把下面链接交给 Agent 用 WebFetch/WebSearch 核实后，再替换 deploy-presets.json 的锚点）")
    for target, links in OFFICIAL_LINKS.items():
        print(f"\n【{target}】")
        for l in links:
            print("  -", l)
    print("\n核实要点：当前价、免费额度、地域/备案要求、是否含数据库。")
    print("=" * 60)


def cmd_config(target):
    p = load_presets()
    block = p.get(target, {})
    ts = datetime.now().strftime("%Y-%m-%d %H:%M")
    lines = [f"# 部署配置与照做清单 · {block.get('label', target)}", f"> 生成 {ts} ｜ ⚠️ 价格是锚点，输出给客户前须联网核实", ""]
    lines.append(f"**适用场景**：{block.get('when', '')}")
    lines.append("")

    if target == "domestic":
        c = block.get("compute", {})
        lines += [
            "## 云服务器",
            f"- 主选：{c.get('provider_primary')}｜备选：{c.get('provider_alt')}",
            f"- 配置：{c.get('spec')}｜镜像：{c.get('image')}",
            f"- 价格锚点：{c.get('price_anchor_cny_per_year')}｜地域：{c.get('region_tip')}",
            "",
            "## 照做清单（客户执行）",
            "1. 买服务器（选宝塔镜像），记公网 IP",
            "2. 防火墙放行 80/443/22；面板端口别对全网开",
            f"3. 对象存储：{block.get('object_storage', {}).get('tencent')} 建私有桶，密钥设到服务器环境变量（不进代码）",
            f"4. 域名：{block.get('domain', {}).get('icp_filing', '内地需备案')}",
            "5. 宝塔一键装 Nginx + MySQL 8.4 + JDK17",
            "6. 连 Git（deploy key 只读 + Webhook），见 `sync_deploy.py webhook --target domestic`",
            "",
            "## 预算护栏",
            "服务器 + 存储 + 域名（如需备案约数工作日）——先报当前核实价，等客户确认再买。",
        ]
    else:
        lines += ["## 路线选择（默认推荐第一条）", ""]
        for i, r in enumerate(block.get("routes", []), 1):
            lines += [
                f"### {i}. {r.get('name')}",
                f"- 计算：{r.get('compute')}｜价格锚点：{r.get('price_anchor_usd_per_month') or r.get('price_anchor_usd')}",
                f"- 数据库：{r.get('database')}" + (f"｜存储：{r.get('storage')}" if r.get("storage") else ""),
                f"- 部署：{r.get('deploy')}",
                f"- 域名：{r.get('domain')}",
                "",
            ]
        lines += [
            "## 照做清单（默认 Railway）",
            "1. 注册 Railway → New Project → 连 GitHub 私有仓",
            "2. Add PostgreSQL（生成 DATABASE_URL）",
            "3. 环境变量填平台 Variables（密钥不发给我）",
            "4. push 即自动部署，临时域名立即可测",
            "5. 绑自有域名（可选，即时生效，无需备案）",
            "",
            "## 预算护栏",
            "Railway 按用量计费——先说明当前价与免费额度，等客户确认。",
        ]

    lines += [
        "",
        "## 密钥放置（重要）",
        "所有 API Key / 数据库密码：只在云厂商控制台或平台 Variables 后台填，",
        "本项目里只放 `.env.example` 占位（如 `DATABASE_URL=...`），真实 `.env` 已被 gitignore。",
        "",
        "## 官方核实入口",
    ]
    lines += [f"- {l}" for l in OFFICIAL_LINKS.get(target, [])]
    print("\n".join(lines))


def cmd_webhook(target):
    print(f"# Webhook 自动部署配置 · {target}")
    print("> 目标：push 代码 → 自动拉取/构建/部署 → 客户可自测\n")
    if target == "overseas":
        print(r"""海外栈推荐 GitHub Actions（复制为 .github/workflows/deploy.yml）：

```yaml
name: deploy
on:
  push:
    branches: [main]
jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - name: Deploy to Railway
        uses: railwayapp/railway-deploy@v1
        with:
          railway-token: ${{ secrets.RAILWAY_TOKEN }}
          service: ${{ secrets.RAILWAY_SERVICE }}
```

配置要点：
1. 在 GitHub 仓库 Settings → Secrets 填 RAILWAY_TOKEN / SERVICE（Railway 后台生成）
2. 密钥只放 GitHub Secrets，不进代码
3. Railway 里连好同一仓库，push 后自动部署
4. 客户测试地址：Railway 给的临时域名 / 绑定的自有域名
""")
    else:
        print("""国内栈（服务器 Webhook 自动拉取），在服务器执行一次：

```bash
# 1. 生成 deploy key（服务器只读拉取私有仓）
ssh-keygen -t ed25519 -C "deploy@workbench" -f ~/.ssh/deploy_key
cat ~/.ssh/deploy_key.pub   # 复制公钥到仓库 Settings→Deploy Keys（勾选只读）

# 2. 克隆仓库（首次）
git clone <你的私有仓地址> /var/www/workbench
cd /var/www/workbench && git remote set-url origin <ssh地址>

# 3. 建 Webhook 接收脚本 /var/www/webhook.sh
#!/bin/bash
cd /var/www/workbench
git pull origin main
npm run build 2>/dev/null || true       # 前端有构建才需要
# 后端 Spring Boot：mvn package && systemctl restart workbench
echo "$(date) deployed $(git rev-parse --short HEAD)" >> /var/www/deploy.log

# 4. 用宝塔/GitHub Webhook 触发该脚本（push 到 main 时）
# GitHub 仓库 Settings→Webhooks→Add：URL=http://你的IP:端口/hook，secret 自设
```

配置要点：
1. 密钥/数据库密码放服务器 `.env` 或环境变量，不进 Git
2. 面板端口与 Webhook 端口别对全网开，用防火墙限制
3. 备案通过后申请免费 SSL，强制 HTTPS
4. 客户测试地址：公网 IP（备案后可用域名）
""")
    print("---")
    print("同步话术：代码已 push，Webhook 正在自动部署；完成后我会告诉你'已更新，可自测'。")


def cmd_push(repo, msg, tag=None):
    check = os.path.join(repo, ".git")
    if not os.path.isdir(check):
        print(f"❌ 不是 Git 仓库：{repo}", file=sys.stderr)
        sys.exit(1)
    # 复用 git_auto 的提交逻辑（含敏感检查）
    ga = os.path.join(HERE, "git_auto.py")
    commit_cmd = [sys.executable, ga, "commit", "-m", msg, "--repo", repo]
    rc = subprocess.call(commit_cmd)
    if rc != 0:
        sys.exit(rc)
    if tag:
        subprocess.call([sys.executable, ga, "tag", "--tag", tag, "--repo", repo])
    rc, out, err = _run(["git", "push"], repo)
    if rc != 0:
        print(f"⚠️ push 失败（可能是未配置远端/未登录）：{err or out}", file=sys.stderr)
        print("   本地提交与标签已保存；配好远端后重跑 `git push` 或 `python sync_deploy.py push ...`。", file=sys.stderr)
        sys.exit(4)
    print("✅ 已 push，Webhook 将自动部署。")
    print("📣 通知客户：'已按你的要求更新并上线，现在可以自测了；版本 " + (tag or "latest") + "'。")


def _run(args, cwd):
    p = subprocess.run(args, cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    return p.returncode, (p.stdout or "").strip(), (p.stderr or "").strip()


def main():
    ap = argparse.ArgumentParser(description="部署配置生成 + Webhook 指引 + push 同步")
    ap.add_argument("action", nargs="?", choices=["config", "webhook", "push"], help="动作")
    ap.add_argument("--refresh", action="store_true", help="打印需联网核实的官方入口清单")
    ap.add_argument("--target", choices=["domestic", "overseas"], help="国内/海外栈")
    ap.add_argument("--repo", default=".", help="项目路径（push 用）")
    ap.add_argument("-m", "--message", help="push 的 commit 说明")
    ap.add_argument("--tag", help="push 后打的标签（如 live-v2）")
    a = ap.parse_args()

    if a.refresh:
        cmd_refresh()
        return
    if not a.action:
        ap.error("请指定 action（config/webhook/push）或 --refresh")
    if a.action in ("config", "webhook") and not a.target:
        ap.error(f"{a.action} 需要 --target domestic|overseas")
    if a.action == "config":
        cmd_config(a.target)
    elif a.action == "webhook":
        cmd_webhook(a.target)
    elif a.action == "push":
        if not a.message:
            ap.error("push 需要 -m 说明改了什么")
        cmd_push(os.path.abspath(a.repo), a.message, a.tag)


if __name__ == "__main__":
    main()
