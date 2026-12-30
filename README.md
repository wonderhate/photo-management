# 光影集 · PhotoCollection

<img src="frontend/public/icon-192.png" width="72" alt="光影集图标">

**本地优先的 Windows 照片管理与创作软件——原片只读，支持智能整理、暗房编辑、水印工坊与备份恢复。**

[![Checks](https://github.com/wonderhate/photo-management/actions/workflows/checks.yml/badge.svg)](https://github.com/wonderhate/photo-management/actions/workflows/checks.yml)
[下载 Windows 2.8.0](https://github.com/wonderhate/photo-management/releases/tag/v2.8.0) · [正式网站](https://photomanagement.online/) · [文档索引](docs/README.md) · [版本记录](CHANGELOG.md)

> **公开试用版提示（未签名）**：当前推荐下载为 **[v2.8.0（公开试用版）](https://github.com/wonderhate/photo-management/releases/tag/v2.8.0)**，整合界面整理、系统主题跟随、浏览器本地库保存锁修复与官网改版。安装包尚未经过受信任的代码签名证书签名，首次运行可能触发 Windows SmartScreen 提示；下载后请务必核对下方 **SHA-256 校验值**（SHA-256 仅校验文件完整性，不等同于发布者签名）。

---

## 下载（Windows）

当前版本 **2.8.0**，发布标签为 `v2.8.0`。

| 文件 | 大小 | SHA-256 / 说明 |
| --- | --- | --- |
| [PhotoCollection-Setup-2.8.0-x64.exe](https://github.com/wonderhate/photo-management/releases/download/v2.8.0/PhotoCollection-Setup-2.8.0-x64.exe) | `284,986,856` 字节（约 271.78 MiB） | `65b6c5382f393941bc5b24106eb73659607c01a720a34dfecfdd893d35547e49`（Windows 10/11 x64 安装向导，未签名） |
| [PhotoCollection-Windows-2.8.0-x64.zip](https://github.com/wonderhate/photo-management/releases/download/v2.8.0/PhotoCollection-Windows-2.8.0-x64.zip) | `321,025,061` 字节（约 306.15 MiB） | `babe69f63ff29d5283f483619961a67d5f482885beb962ed9a962808d6e6f837`（解压后运行 `PhotoCollection.exe`，保留 `_internal`） |
| [SHA256SUMS.txt](https://github.com/wonderhate/photo-management/releases/download/v2.8.0/SHA256SUMS.txt) | `206` 字节 | 校验清单文件 |

> **历史版本说明**：上一维护版 [`v2.7.5`](https://github.com/wonderhate/photo-management/releases/tag/v2.7.5)（`PhotoCollection-Setup-2.7.5-x64.exe`，`290,490,367` 字节，`72348e9759b7fb7057db4bb9cfa2ac45c7d2876d945dc6a9aaf790bf934c4671`）；此前 VM 验收使用的 [`v2.7.4-trial.1`](https://github.com/wonderhate/photo-management/releases/tag/v2.7.4-trial.1) 试用包（`PhotoCollection-Setup-2.7.4-x64.exe`，`290,413,863` 字节，`3073963640c037dde9a3caf2507a3576ca1f64acf276f82481918fdc4c49c087`）与正式版 [`v2.7.4`](https://github.com/wonderhate/photo-management/releases/tag/v2.7.4)（`290,468,270` 字节，`829b2d7a0ad2d1446df4814f7f135ac3eb3f40af7ea33cf47713aa3775dd09f5`）为不同构建，请按下载来源核对，不要混用。

PowerShell 校验示例：

```powershell
Get-FileHash .\PhotoCollection-Setup-2.8.0-x64.exe -Algorithm SHA256
```

历史正式/维护发布可在 [GitHub Releases](https://github.com/wonderhate/photo-management/releases) 查看（如 [v2.7.5](https://github.com/wonderhate/photo-management/releases/tag/v2.7.5)、[v2.7.4-trial.1](https://github.com/wonderhate/photo-management/releases/tag/v2.7.4-trial.1)、[v2.7.4](https://github.com/wonderhate/photo-management/releases/tag/v2.7.4) 与地区离线地图包）。

---

## 功能概览

- **照片库与摄影空间**：目录与文件导入、内容去重、RAW + JPG 拍摄分组、EXIF 筛选、评分/留用排除、颜色圆环、条件集合、影集总览、时间线、器材统计、多图对比与分层高清查看器。
- **创作与暗房工坊**：交互裁框与校正、本地 LUT 样式库、连续切图、自由文字图层、六套拼图预设，以及支持摄影相框、沉浸光感与中英文艺术字署名的水印工坊。
- **恢复中心与数据安全**：本机备份导出（不含 DPAPI 凭据）、原片目录迁移后的路径映射预览与恢复、恢复前回滚快照，以及源健康状态检查。
- **本地智能整理**：Chinese-CLIP 语义搜索、全文/OCR 搜索、OpenCV 本地人物检测与分组确认、离线地图包（内置约 15 MB 全球离线卫星底图，支持地区 PMTiles 高清包；详见 [地图下载与覆盖说明](docs/offline-map-downloads.md)）。
- **可选云端创作**：千问 `qwen-image-3.0` / `qwen-image-3.0-pro` 水彩转绘与 AI 标题建议（默认关闭，仅在用户主动配置 API Key 并点击触发后上传选定照片，附本地用量账本）。
- **界面与无障碍**：液态玻璃视觉体系、明暗主题、中英文切换、桌面首开与隔离示例库、透明/动画减弱及高对比度降级。

---

## 界面预览（截图占位）

> 暂无脱敏公开试用版实机截图，后续补充真实界面截图（首开页 / 照片库 / 暗房与水印工坊 / 恢复中心）；此处暂留占位，不使用合成示意假图。

---

## 系统要求

- **操作系统**：Windows 10 / Windows 11 64 位（x64）。
- **运行环境**：无需预装 Python 或 Node.js；桌面界面依赖 Microsoft Edge **WebView2 Runtime**（Windows 11 及多数 Windows 10 设备已自带；缺少时安装器会调用经过 Microsoft 签名验证的官方引导程序）。
- 当前不提供 Android / iOS 客户端、手机配对或桌面远程访问。

---

## 安装、SmartScreen 与卸载说明

1. 下载 `PhotoCollection-Setup-2.8.0-x64.exe` 并使用上方 PowerShell 命令核对 SHA-256。
2. 双击运行安装程序。因本试用版尚未进行代码签名，若弹出 **Windows 已保护你的电脑（Microsoft Defender SmartScreen）**：
   - 点击 **“更多信息”**；
   - 确认文件名无误后点击 **“仍要运行”**。
3. 按安装向导完成安装（默认安装到当前用户目录，无需管理员权限）。首次打开可选择“先看看”体验隔离示例库，或直接导入自己的照片文件夹。
4. **卸载**：通过 Windows“设置 → 应用”或开始菜单卸载入口即可卸载。卸载会移除程序文件、快捷方式与注册表卸载项，**保留**原片、图库数据库（`%LOCALAPPDATA%\PhotoCollection\data`）与备份目录；重新安装后可自动恢复既有图库。

---

## 数据与隐私

- **本地优先，零默认上传**：检索、人物分析、统计、暗房、水印与备份恢复均在本机完成。
- **原片只读**：导入仅登记文件路径与 SHA-256；删除图库记录、人物、影集、水印草稿或水彩作品均不会删除硬盘原片。浏览器上传时会把用户明确选择的文件复制到导入目录；路径导入不会复制原片。
- **数据目录与备份**：Windows 默认照片库位于 `%LOCALAPPDATA%\PhotoCollection\data`，模型位于同级 `models`，导出默认至 Downloads；源码运行默认使用项目 `data/`。`library-config.example.json` 为配置示例，私人 `library-config.json` 不提交 Git。恢复中心备份包不包含 DPAPI 凭据文件；千问 DPAPI 凭证与 Windows 用户绑定，换用户或电脑后需重新填写。详见 [存储与迁移说明](docs/storage-paths.md)。
- **可选云端边界**：**水彩生成和标题建议会在用户点击后上传选定照片**（移除 EXIF / GPS 后），可能产生 API 费用，无自动计费重试。千问使用设置窗口显示的接口地址与对应 Key，详见 [水彩使用说明](docs/watercolor-usage.md)。

---

## 已知限制与未验项

- **未代码签名**：当前公开试用版无 Authenticode 代码签名，会触发 SmartScreen 拦截提示。
- **无 WebView2 机器引导未实测**：本轮干净 Windows 11 虚拟机（`10.0.26300`）已预装 WebView2 `152.0.4191.66`，缺少 WebView2 时的在线/离线引导链路本轮未独立验证。
- **`v2.7.3 → 本版` 跨版本升级未实测**：本轮已在干净 Windows 11 VM 上完成全新安装、`v2.7.4 → 本版` 升级覆盖、本版重复安装及卸载重装验证，但缺少归档 `v2.7.3` 安装包，升级前建议先备份图库。
- **低端核显 60Hz/8GB 基准机与触控屏实机未验**：本轮在本机 RTX 5070 Ti 与 AMD 610M 核显代理下完成滚动性能验证，尚未在独立低端 60Hz/8GB 参考机与真实触控屏（`pointer: coarse`）设备上实测。
- **外部多人可用性测试待开展**：5 人外部实机试用反馈收集尚未完成。

---

## 正式网站与浏览器本地图库

纯浏览器构建：用户选择本地图库和原片目录，日常照片处理无需后端。运行 `npm run dev:web` 或 `npm run build:web`；部署及首版功能边界见 [浏览器版实施与部署](docs/browser-local-first.md)。正式网站：[photomanagement.online](https://photomanagement.online/)，网页本地图库与展示页共用入口。

公开作品展示模式由作者工具准备，普通用户界面不会自动发布网站。作者构建与上传步骤见 [作者工具说明](docs/author-showcase-tools.md)。

---

## 开发运行方式

### 源码启动

需要 Python 3.12+、Node.js 22.12+；CI 使用 Python 3.12 和 Node.js 24。

```powershell
git clone https://github.com/wonderhate/photo-management.git
cd photo-management
.\start.ps1 -Install
```

打开 <http://127.0.0.1:8000>。后续可双击 `start.cmd` 或运行 `.\start.ps1`。更新代码后运行 `.\start.ps1 -Rebuild -Restart`；`.\stop.ps1` 只停止当前目录管理的服务。

可选本地智能依赖（首次需下载公开模型权重，照片不会因加载本地模型而上传）：

```powershell
.\start.ps1 -AI -Restart
.\start.ps1 -Faces -Restart
```

Windows PowerShell 阻止脚本时，可对本次启动使用：

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\start.ps1 -Install
```

### 本机容器版

[GitHub Packages](https://github.com/users/wonderhate/packages/container/package/photo-management) 提供网页容器。镜像不包含本地智能模型依赖、Windows 原生选择器或私人数据；水彩凭证通过环境变量 `DASHSCOPE_API_KEY` 提供。

```powershell
docker build -t photo-management:2.8.0 .
docker run -d --name photo-management -p 127.0.0.1:8000:8000 --mount type=volume,source=photo-management-data,target=/data --mount "type=bind,source=D:\Photos,target=/photos,readonly" photo-management:2.8.0
```

将示例原片目录换成自己的目录；网页导入路径填写容器中的 `/photos`。原片只读挂载，数据卷与原片分离，不要公开服务端口。

### 测试与打包验证

```powershell
npm test
npm run test:frontend
npm run build
npm run test:browser
.venv/Scripts/python.exe -m unittest desktop.test_icon
```

Windows 2.7.3 的历史公开试用验收见 [交付验证](docs/windows-2.7.3-verification.md)；2.7.4 基准验收见 [2.7.4 版本验证记录](docs/windows-2.7.4-verification.md)，正式浏览器网站源码在 `web/`。

发布构建：

```powershell
# 先准备后端、可选智能依赖和 desktop/requirements.txt
.\build-windows.ps1 -SkipDependencies
.\build-installer.ps1
.venv/Scripts/python.exe desktop/verify_package.py
.venv/Scripts/python.exe desktop/verify_installer.py releases/PhotoCollection-Setup-2.8.0-x64.exe
```

安装验证会拒绝覆盖已有的注册安装副本。签名证书配置和全新 Windows runner 的真实跨版本安装验收见 [Windows 签名与安装验收](docs/windows-release-signing.md)。分发包不得包含个人库配置、数据库、原片、模型权重或密钥。

---

## 仓库导航与文档

| 目录 | 内容 |
| --- | --- |
| `backend/app/` | FastAPI、数据库、迁移、EXIF、搜索、人物、水印、水彩和任务服务 |
| `frontend/src/` | React 页面、路由、主题、翻译、浏览及编辑工作流 |
| `desktop/` | Windows 启动器、安装脚本、打包与实际应用验证 |
| `backend/tests/`、`frontend/tests/` | 隔离照片库及界面回归 |
| `plugins/` | 用户显式运行的本地插件示例 |
| `docs/` | 使用说明、开发交接与历史验证记录（含 [开发交接](docs/development-handoff-2026-10-13.md)、[实施记录](docs/afterframe-upgrade.md)） |

独立网站工程位于 `web/`，独立安装依赖与构建：`npm ci --prefix web/frontend`、`npm --prefix web test`、`npm --prefix web run build`。维护记录见 [网站整合](web/docs/website-lumina-integration.md)。

贡献流程见 [CONTRIBUTING](CONTRIBUTING.md)，后续自动化开发约束见 [AGENTS](AGENTS.md)。

---

## 许可证 / License

项目代码采用 [MIT License](LICENSE)，Copyright (c) 2026 wonderhate。Windows 安装包和便携包均附带 `LICENSE`。

Project code is licensed under the [MIT License](LICENSE). Bundled third-party components, fonts and artwork retain their respective licenses and notices.

第三方组件、字体及品牌资源沿用各自授权：字体 OFL 文本随资源保留；品牌图案来源见 `backend/app/assets/brand_logos/sources.json`。

Linux 继续提供历史 [2.6.1 预览包](https://github.com/wonderhate/photo-management/releases/tag/v2.6.1)，保留其构建脚本和 [平台限制](docs/linux-desktop.md)。
