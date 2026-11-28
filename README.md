# 星芒无限 · Aster

**星光无止境。**  

这是 Aster（星芒）的项目官网——一个从零构建的 ARM64 原创操作系统。不基于任何现有内核：引导器、校验系统、内核、文件系统、图形栈、网络协议栈全部自研。

## 现状

- 版本 **v0.9** · ARM64 · 开源
- `make test` 46 项全绿
- 四窗口 UI、离屏合成、静止帧 0 ms
- 手写 TCP/IP + DHCP + DNS，公网页面可渲染进窗口
- AsterFS、多用户与权限、80 包索引、能跑自制 APK
- 正在做：SDHCI/SDIO 无线骨架；规划：EXE 转译

## 文件

- `index.html` — 官网单页（自包含，无构建步骤，无外部依赖）
- `CNAME` — 自定义域名

## 本地预览

直接打开 `index.html`，或：

```
python3 -m http.server 8000
```

## 部署

GitHub Pages，`main` 分支根目录。自定义域名写在 `CNAME` 里，DNS 把该域名 CNAME 到 `maxx-ex.github.io`。

主项目：[Maxx-EX/aster-os](https://github.com/Maxx-EX/aster-os)
