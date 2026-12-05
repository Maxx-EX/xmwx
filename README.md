# 星芒无限 · Aster

**星光无止境。** 这是 Aster（星芒）的官网：一个从零构建的 ARM64 原创操作系统。不基于任何现有内核。由 **无定工作室** 开发与维护。

- 线上：`xmwx.cc.cd` / `xmwx.xyz.ci`（GitHub Pages，CNAME 见 `CNAME`）
- 主项目：[Maxx-EX/aster-os](https://github.com/Maxx-EX/aster-os)
- 联系：programmingscience@foxmail.com

## 站点内容

- 单文件 `index.html`（内联 CSS / JS，无构建步骤）
- 中英双语，右上角切换，记住偏好（`?lang=en` 可直接进英文）
- 动态星空 + 流星 + 极光背景（Canvas，尊重 `prefers-reduced-motion`）
- 真实截图墙（14 张，点击放大、左右切换）
- 端选择下载：手机 Termux / 电脑云端 / 树莓派 SD / ISO / 完整 SDK / 独立星语包 / 完整源码（指向 `Maxx-EX/aster-os` Release v1.0.5）
- 固定背景音乐，循环播放，无暂停控件（入场点击后开始）
- 电脑 / 平板 / 手机三档响应式

## 本地预览

```
python3 -m http.server 8011
# http://127.0.0.1:8011/index.html
```

调试参数：`?skip=1` 跳过入场，`?skip=1&flat=1` 静态展开（截图用），`?lang=en` 英文。

## 素材

- `assets/shots/*.jpg` — 来自真实 QEMU 会话的项目截图
- `assets/audio/bgm96.mp3` — 背景音乐（站内自托管）

## 部署

GitHub Pages（`main` 分支根目录）。自定义域名写在 `CNAME`，DNS 把域名 CNAME 到 `maxx-ex.github.io`。

## 性能与动效（2.2）

- 星空改为**一次性离屏绘制**（resize 才重绘），页面滚动/静止时不再跑 canvas 帧；视差靠 `translate3d` 交给合成层。
- 流星改为**纯 CSS 关键帧**（6 条不同时长/角度/延迟），拖尾为渐变 + 头部光点 + `drop-shadow`，零主线程开销。
- 去掉 `filter: blur()` 的大面积极光与全屏 `mix-blend-mode: grain`（首屏最大两个开销项）。
- 截图墙 9 张由 JPG 转 **WebP**（477 KB → 245 KB）。
- 移动端不加光标光晕；`prefers-reduced-motion` 下关闭流星。
- 音乐改为"自动尝试 + 被拦则浮出播放按钮"：不提供暂停键，但用户可主动点开。

## 上线状态（2026-12-05）

- 主站同步到 Aster OS **v1.0.3**：新增 STEP 37 桌面任务管理器、`assets/shots/taskmgr.webp`、六格侧栏说明与 v1.0.3 下载链接。
- `lite.html` 与 `site-full.html` 同步更新到 v1.0.3；`sitemap.xml` 加入极简版与完整文字版。
- 同步 v1.0.3 tag 之后的 main 桌面修复（STEP 38，后随 v1.0.4 发布）：桌面 WiFi 密码/连接演示、包大小列、aedit 跨行输入；新增 `wifi-desktop.webp`、`wifi-password.webp`、`pkg-size.webp`、`aedit-click.webp`。文案明确 QEMU `wifi demo` 仅为界面演示，不代表真机 WiFi 已通。
- 源码版本常量与打包默认值升到 **v1.0.4**：`make test` 49 PASS，`make dist VER=1.0.4` 产出 9 个资产并通过 sha256 校验；main、v1.0.3/v1.0.4 tag 已推送，v1.0.4 Release 已发布，官网下载链接已切换。
- 主站、`lite.html` 与 `site-full.html` 同步到 **v1.0.5**：新增 STEP 39，下载链接切换到 v1.0.5 Release；完整 SDK（131 KB）、独立星语包（39 KB）、Termux 星语适配、`TERMUX.md`、`termux-run.sh`、QEMU TCG 多线程启动说明与 2 份 SHA-256 清单均已上线。v1.0.5 全量构建退出码 0，`make test` 49 PASS / 0 FAIL，10 个 Release 资产上传完成。

## 历史上线状态（2026-11-28）

- 域名：`xmwx.cc.cd`（本站）→ GitHub Pages，**HTTPS 证书已签发并强制 https**（有效期至 2027-02-26）。
- 已加：`assets/og.jpg` 分享卡（1200×630）、`robots.txt`、`sitemap.xml`、`404.html`、顶部滚动进度条。
- 体积：首屏 HTML 23.9 KB（gzip），首屏 0 张图片请求；截图合计 132 KB；音乐 2.1 MB 且 `preload="none"`，点击才加载。
- 中国内地访问 GitHub Pages 会有波动（TTFB 1.2–3.2 s 不等），属线路问题，页面本身已无冗余。

## 开发工具

```sh
python3 tools/site.py serve      # 本地预览（自动选端口）
python3 tools/site.py check      # 体检：引用/缺失文件/图片体积/STEP 连续性/div 配平
python3 tools/site.py shrink --apply   # >300 KB 的 PNG 转 WebP 并改写引用
python3 tools/site.py publish "提交说明" --token <GH_TOKEN>   # 提交+推送+等 Pages+逐项验 200
```
