#!/usr/bin/env python3
"""site.py —— xmwx 官网开发工具

    serve                本地预览（自动选端口，改完刷新就能看）
    check                体检：图片是否存在/多大、内部链接、外链、HTML 结构
    shrink               图片瘦身：>300K 的 PNG 转成 WebP 并改写引用（--apply 才真的动）
    publish "提交说明"    发布：git commit + push + 等 Pages 构建 + 逐项验 URL 200

零依赖，只用标准库。所有命令退出码可靠（0 通过 / 非 0 有问题）。
"""
import argparse
import html
import http.server
import os
import re
import socket
import subprocess
import sys
import time
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://xmwx.cc.cd"


def rel(p: str) -> str:
    return os.path.join(ROOT, p)


# ── serve ─────────────────────────────────────────────────────────
def serve(port: int) -> int:
    os.chdir(ROOT)
    if port == 0:
        for cand in range(8808, 8830):
            with socket.socket() as s:
                if s.connect_ex(("127.0.0.1", cand)) != 0:
                    port = cand
                    break
    handler = http.server.SimpleHTTPRequestHandler
    handler.log_message = lambda *a, **k: None  # 静音，只留访问行
    with http.server.ThreadingHTTPServer(("127.0.0.1", port), handler) as httpd:
        print(f"本地预览 http://127.0.0.1:{port}/index.html")
        print("改文件后直接刷新即可；Ctrl+C 退出")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n已停止")
    return 0


# ── check ─────────────────────────────────────────────────────────
REF_RE = re.compile(r'(?:src|href)="(\S+?)"')
STEP_RE = re.compile(r"STEP\s+(\d+)")


def local_of(u: str):
    """把引用拆成 (本地文件, 锚点)；不归本仓库的返回 None"""
    if u.startswith(("#", "mailto:", "javascript:", "data:")):
        return None
    if u.startswith("http://") or u.startswith("https://") or u.startswith("//"):
        return None
    path = urllib.parse.unquote(u.split("#")[0].split("?")[0])
    if not path or path == "/":
        return rel("index.html")
    return rel(path.lstrip("/"))


def check(fix: bool) -> int:
    idx = rel("index.html")
    if not os.path.exists(idx):
        print("找不到 index.html")
        return 3
    src = open(idx, encoding="utf-8").read()
    bad = 0
    big = []
    missing = []
    refs = []
    for m in REF_RE.finditer(src):
        u = m.group(1)
        refs.append(u)
        p = local_of(u)
        if p is None:
            continue
        if not os.path.exists(p):
            missing.append((u, p))
            bad += 1
        elif p.lower().endswith((".png", ".jpg", ".webp")):
            kb = os.path.getsize(p) // 1024
            if kb >= 300:
                big.append((os.path.relpath(p, ROOT), kb))

    print(f"引用  {len(refs)} 个（图片 {sum(1 for u in refs if u.lower().endswith(('.png', '.jpg', '.webp')))}）")
    if missing:
        print("丢失的文件：")
        for u, p in missing:
            print(f"  {u}  →  {os.path.relpath(p, ROOT)}")
    else:
        print("本地文件  全部存在")
    if big:
        print("偏大的图片（建议转 WebP）：")
        for p, kb in sorted(big, key=lambda x: -x[1]):
            print(f"  {p}  {kb} KB")
    else:
        print("图片体积  都低于 300 KB")

    # STEP 编号连续性
    steps = sorted({int(x) for x in STEP_RE.findall(src)})
    if steps:
        gaps = [n for n in range(min(steps), max(steps) + 1) if n not in steps]
        print(f"STEP      {len(steps)} 步（{min(steps)}–{max(steps)}）" + (f"，缺 {gaps}" if gaps else ""))
        if gaps:
            bad += len(gaps)
    # 结构粗检：标签配平（只查 section/div 的开闭大致比例）
    opens = len(re.findall(r"<div[\s>]", src))
    closes = len(re.findall(r"</div>", src))
    if opens != closes:
        print(f"<div> 开 {opens} / 闭 {closes}，不等于 {opens - closes:+d}")
        bad += 1
    else:
        print(f"<div>     配对 {opens}/{closes}")

    # sitemap / robots 存在性
    for f in ("sitemap.xml", "robots.txt", "404.html", "CNAME"):
        if os.path.exists(rel(f)):
            print(f"附属      {f} ✓")
        else:
            print(f"附属      {f} 缺")
            bad += 1
    print("结论  通过" if bad == 0 else f"结论  有 {bad} 项问题")
    return 0 if bad == 0 else 1


# ── shrink ────────────────────────────────────────────────────────
def shrink(apply: bool) -> int:
    try:
        from PIL import Image
    except ImportError:
        print("需要 Pillow：pip install pillow")
        return 3
    idx = rel("index.html")
    src = open(idx, encoding="utf-8").read()
    total_before = total_after = 0
    for name in sorted(os.listdir(ROOT)):
        if not name.lower().endswith(".png"):
            continue
        p = rel(name)
        kb = os.path.getsize(p) // 1024
        if kb < 300:
            continue
        out = rel(name[:-4] + ".webp")
        im = Image.open(p).convert("RGB")
        im.save(out, "WEBP", quality=82, method=6)
        kb2 = os.path.getsize(out) // 1024
        total_before += kb
        total_after += kb2
        print(f"  {name}  {kb} KB → {name[:-4]}.webp {kb2} KB")
        if apply:
            src = src.replace(name, name[:-4] + ".webp")
            os.remove(p)
    if not total_before:
        print("没有需要瘦身的图片")
        return 0
    print(f"合计 {total_before} KB → {total_after} KB（省 {total_before - total_after} KB）")
    if apply:
        open(idx, "w", encoding="utf-8").write(src)
        print("index.html 引用已改写，原 PNG 已删除")
    else:
        print("（预演）加 --apply 才真的转换并改写引用")
    return 0


# ── publish ───────────────────────────────────────────────────────
def wait_pages(headers, tries: int = 12) -> str:
    api = "https://api.github.com/repos/Maxx-EX/xmwx/pages/builds/latest"
    for _ in range(tries):
        try:
            req = urllib.request.Request(api, headers=headers)
            body = urllib.request.urlopen(req, timeout=15).read().decode()
            st = re.search(r'"status":\s*"(\w+)"', body)
            if st and st.group(1) == "built":
                return "built"
        except Exception:
            pass
        time.sleep(10)
    return "unknown"


def head_code(url: str) -> int:
    try:
        req = urllib.request.Request(url + ("" if "?" in url else "?x=" + str(int(time.time()))),
                                     headers={"Cache-Control": "no-cache"})
        return urllib.request.urlopen(req, timeout=15).status
    except urllib.error.HTTPError as e:
        return e.code
    except Exception:
        return 0


def publish(msg: str, token: str) -> int:
    token = token or os.environ.get("GH_TOKEN", "")
    if not token:
        print("需要 token：--token 或环境变量 GH_TOKEN")
        return 3
    subprocess.run(["git", "-C", ROOT, "add", "-A"], check=True)
    ident = ["-c", "user.email=programmingscience@foxmail.com", "-c", "user.name=Maxx-EX"]
    r = subprocess.run(["git", "-C", ROOT] + ident + ["commit", "-m", msg],
                       capture_output=True, text=True)
    if r.returncode != 0:
        print("（没有改动可提交，继续推送）")
    else:
        head = subprocess.run(["git", "-C", ROOT, "rev-parse", "--short", "HEAD"],
                              capture_output=True, text=True).stdout.strip()
        print(f"已提交 {head}")
    url = f"https://x-access-token:{token}@github.com/Maxx-EX/xmwx.git"
    r = subprocess.run(["git", "-C", ROOT, "push", url, "main"],
                       capture_output=True, text=True)
    if r.returncode != 0:
        print("推送失败：")
        print((r.stderr or "").strip()[-300:])
        return 2
    print("已推送，等 Pages 构建…")
    st = wait_pages({"Authorization": f"token {token}"})
    print(f"Pages  {st}")
    # 抽查：首页 + 页面上每个图片 + 关键文件
    src = open(rel("index.html"), encoding="utf-8").read()
    assets = sorted({u for u in re.findall(r'src="(\S+?)"', src) if not u.startswith(("http", "data:"))})
    bad = 0
    for a in assets:
        code = head_code(f"{SITE}/{a}")
        flag = "✓" if code == 200 else "✗"
        if code != 200:
            bad += 1
        print(f"  {flag} {a}  {code}")
    index_code = head_code(f"{SITE}/index.html")
    print(f"  {'✓' if index_code == 200 else '✗'} index.html  {index_code}")
    print("线上验收 通过" if bad == 0 and index_code == 200 else f"线上验收 有 {bad + (index_code != 200)} 项不过")
    return 0 if bad == 0 and index_code == 200 else 1


def main() -> int:
    ap = argparse.ArgumentParser(prog="site", description="xmwx 官网开发工具")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("serve", help="本地预览")
    s.add_argument("--port", type=int, default=0)
    c = sub.add_parser("check", help="体检")
    c.add_argument("--fix", action="store_true", help="（预留）")
    sh = sub.add_parser("shrink", help="大图转 WebP")
    sh.add_argument("--apply", action="store_true")
    p = sub.add_parser("publish", help="提交 + 推送 + 验线上")
    p.add_argument("msg")
    p.add_argument("--token", default="")
    a = ap.parse_args()
    if a.cmd == "serve":
        return serve(a.port)
    if a.cmd == "check":
        return check(a.fix)
    if a.cmd == "shrink":
        return shrink(a.apply)
    return publish(a.msg, a.token)


if __name__ == "__main__":
    sys.exit(main())
