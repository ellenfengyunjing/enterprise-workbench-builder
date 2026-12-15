#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
git_auto.py — 项目版本管理：自动 commit + 打标签 + 回退 + 日志

用法（在项目根目录下运行，或用 --repo 指定）：
  python git_auto.py commit -m "demo: 增加对账模块" --tag demo-v2
  python git_auto.py tag demo-v2
  python git_auto.py log 10
  python git_auto.py status
  python git_auto.py rollback --to HEAD~1        # 回退到上一版
  python git_auto.py rollback --to demo-v2       # 回退到某标签
  python git_auto.py rollback --last             # 撤销最近一次改动

设计：
- 每改必提交；commit message 说明改了哪个模块
- 里程碑打标签：demo-vN / backend-vN / live-vN
- 回退用 revert（不改写历史，安全）；--to <tag> 用 revert 到该版本之后的所有改动
- 密钥/.env/work/构建产物不入库（检查常见敏感名并告警）
- 所有操作写 version-log.md（追加），可追溯

注意：本脚本只做本地 Git 操作，不 push（push/云同步由 sync_deploy.py 负责，避免误推）。
"""
import argparse
import os
import re
import subprocess
import sys
from datetime import datetime

SENSITIVE_PAT = re.compile(
    r"(\.env|access[\s_-]?key|api[\s_-]?key|apikey|secret|password|passwd|token|报关|薪酬|credentials?|id_rsa|\.pem$)", re.I
)


def run(args, cwd):
    p = subprocess.run(args, cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    return p.returncode, (p.stdout or "").strip(), (p.stderr or "").strip()


def check_repo(repo):
    rc, _, _ = run(["git", "rev-parse", "--is-inside-work-tree"], repo)
    if rc != 0:
        print(f"❌ 不是 Git 仓库：{repo}", file=sys.stderr)
        sys.exit(1)


def log_append(repo, action, detail):
    log = os.path.join(repo, "version-log.md")
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    line = f"- `{ts}` **{action}** — {detail}\n"
    header = ""
    if not os.path.exists(log):
        header = "# 版本操作日志\n\n> 由 git_auto.py 自动追加。\n\n"
    with open(log, "a", encoding="utf-8") as f:
        f.write(header + line)


def check_sensitive(repo):
    rc, out, _ = run(["git", "diff", "--cached", "--name-only"], repo)
    if rc != 0 or not out:
        return []
    return [ln for ln in out.splitlines() if SENSITIVE_PAT.search(ln)]


def ensure_gitignore(repo):
    """确保操作日志/密钥/构建产物被忽略——避免 version-log.md 造成工作区脏导致 revert 失败"""
    gi = os.path.join(repo, ".gitignore")
    required = ["version-log.md", ".env", ".env.*", "work/", "node_modules/", "dist/", "build/"]
    existing = ""
    if os.path.exists(gi):
        with open(gi, "r", encoding="utf-8") as f:
            existing = f.read()
    missing = [r for r in required if r not in existing]
    if missing:
        with open(gi, "a", encoding="utf-8") as f:
            if existing and not existing.endswith("\n"):
                f.write("\n")
            f.write("\n# git_auto.py 自动追加：审计日志与敏感/构建产物\n")
            f.write("\n".join(missing) + "\n")


def do_commit(repo, msg, tag=None):
    ensure_gitignore(repo)
    run(["git", "add", "-A"], repo)
    risky = check_sensitive(repo)
    if risky:
        print("⚠️ 检测到疑似敏感文件被暂存，已中止提交：", file=sys.stderr)
        for r in risky:
            print(f"   - {r}", file=sys.stderr)
        print("   请确认后移除或修改 .gitignore，再重试。", file=sys.stderr)
        sys.exit(3)
    rc, out, err = run(["git", "commit", "-m", msg], repo)
    if rc != 0:
        if "nothing to commit" in (out + err):
            print("ℹ️ 没有待提交改动，跳过 commit。")
        else:
            print(f"❌ commit 失败：{err or out}", file=sys.stderr)
            sys.exit(2)
    else:
        short = out.splitlines()[0] if out else msg
        print(f"✅ 已提交：{short}")
        log_append(repo, "commit", msg)
    if tag:
        do_tag(repo, tag)
    return True


def do_tag(repo, tag):
    rc, out, err = run(["git", "tag", "-l", tag], repo)
    if rc == 0 and out:
        print(f"ℹ️ 标签 {tag} 已存在，跳过。")
        return
    rc, out, err = run(["git", "tag", tag], repo)
    if rc == 0:
        print(f"🏷️ 已打标签：{tag}")
        log_append(repo, "tag", tag)
    else:
        print(f"❌ 打标签失败：{err}", file=sys.stderr)


def do_log(repo, n=10):
    rc, out, err = run(["git", "log", f"-{n}", "--pretty=format:%h %ad %s", "--date=short"], repo)
    print(out or err or "（无提交记录）")


def do_status(repo):
    rc, out, err = run(["git", "status", "--short", "-b"], repo)
    print(out or err or "工作区干净")


def do_rollback(repo, to=None, last=False):
    if last:
        target = "HEAD"
        msg = "撤销最近一次改动"
    elif to:
        target = to
        msg = f"回退到 {to}"
    else:
        print("❌ 请指定 --to <版本/标签> 或 --last", file=sys.stderr)
        sys.exit(1)

    # 清理会阻碍 revert 的本地状态：
    # 1) version-log.md 若被跟踪且有未提交改动，丢弃它（审计日志可重建，且已加入 gitignore）
    rc, tracked, _ = run(["git", "ls-files", "--error-unmatch", "version-log.md"], repo)
    if rc == 0:
        run(["git", "checkout", "--", "version-log.md"], repo)
    # 2) 若有其他未提交改动，自动 stash，revert 后再恢复
    rc, dirty, _ = run(["git", "status", "--porcelain"], repo)
    stashed = False
    if rc == 0 and dirty.strip():
        run(["git", "stash", "push", "-u", "-m", "git_auto rollback auto-stash"], repo)
        stashed = True

    # 记录当前 HEAD 便于说明
    rc, head, _ = run(["git", "rev-parse", "--short", "HEAD"], repo)

    if last:
        rc, out, err = run(["git", "revert", "--no-edit", "HEAD"], repo)
    else:
        # 回退到某标签/版本：revert 该版本之后的所有提交（不改写历史）
        rc, out, err = run(["git", "revert", "--no-edit", f"{target}..HEAD"], repo)

    if rc != 0:
        if stashed:
            run(["git", "stash", "pop"], repo)
        print(f"❌ 回退失败：{err or out}", file=sys.stderr)
        print("   提示：本地改动已自动恢复，请检查后重试。", file=sys.stderr)
        sys.exit(2)
    print(f"✅ 已回退（原 HEAD={head}）：{msg}")
    print("   本地已生成一个新的 revert 提交；下一步用 sync_deploy.py push 同步到云端。")
    if stashed:
        print("   ℹ️ 回退前的未提交改动已暂存到 git stash（用 git stash list 查看）。")
    log_append(repo, "rollback", f"{msg}（原 HEAD={head}）")


def main():
    ap = argparse.ArgumentParser(description="项目版本管理：commit/tag/log/status/rollback")
    ap.add_argument("action", choices=["commit", "tag", "log", "status", "rollback"])
    ap.add_argument("--repo", default=".", help="Git 仓库路径（默认当前目录）")
    ap.add_argument("-m", "--message", help="commit 说明（如 demo: 增加对账模块）")
    ap.add_argument("--tag", help="提交后打的标签（如 demo-v2）")
    ap.add_argument("--to", help="rollback 目标：HEAD~1 / demo-v2 等")
    ap.add_argument("--last", action="store_true", help="rollback：撤销最近一次改动")
    ap.add_argument("-n", type=int, default=None, help="log 显示条数")
    ap.add_argument("count", nargs="?", type=int, help="log 显示条数（位置参数，等价 -n）")
    args = ap.parse_args()

    repo = os.path.abspath(args.repo)
    check_repo(repo)
    n = args.n or args.count or 10

    if args.action == "commit":
        if not args.message:
            print("❌ commit 需要 -m 说明改了什么", file=sys.stderr)
            sys.exit(1)
        do_commit(repo, args.message, args.tag)
    elif args.action == "tag":
        if not args.tag:
            print("❌ tag 需要 --tag 名称", file=sys.stderr)
            sys.exit(1)
        do_tag(repo, args.tag)
    elif args.action == "log":
        do_log(repo, n)
    elif args.action == "status":
        do_status(repo)
    elif args.action == "rollback":
        do_rollback(repo, args.to, args.last)


if __name__ == "__main__":
    main()
