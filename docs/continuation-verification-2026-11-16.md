# 2026-11-16 隔离复验记录

下述桌面、前端和完整浏览器复验的应用源码基于提交 `65cbcbf`，沿用 `codex/darkroom-library-picker` 分支和 2.7.4 版本。后续新增独立合成图库恢复工具，并依据 5 万张合成照片实测优化了深分页查询；这项新变更的回归与跨盘恢复结果另见 [专门记录](library-recovery-verification.md)。发行标签、安装器和冻结 EXE 尚未随此次分页优化重建。所有新建图库与测试素材均位于忽略的 `.test-artifacts/`，没有访问私人图库或调用付费生图。

## 源码与桌面检查

| 检查 | 本次结果 |
| --- | --- |
| `npm test` | 469 通过、14 跳过；跳过项不计为通过 |
| `npm run test:frontend` | 通过，退出码 0；本次未单独保存数量统计 |
| `npm run build` | 生产构建通过 |
| `.venv/Scripts/python.exe -m unittest desktop.test_icon` | 1/1 通过 |
| `.venv/Scripts/python.exe desktop/verify_package.py` | 真实冻结 EXE 验证通过：启动、EXIF、去重、统计、草稿、导出、安全移除、Windows 凭据加密、中文水彩排版及水印衔接；合成原片 SHA-256 不变 |
| 冻结 EXE `--window-check` | 原生 WebView2 窗口加载成功；`app_ready`、`home_ready`、`isolated`、`wasm`、`worker` 和 `window_loaded` 均为 `true` |

窗口状态文件为 `.test-artifacts/continuation-2026-11-16/native-window/window-status.json`。窗口检查未配置真实水彩账户，`watercolor_ready=false`，不代表真实付费生图已经验收。

## 桌面浏览器完整运行与补验

本次让 `npm run test:browser -- --reporter=dot,json` 完整执行至结束，共 250 项，单 worker，使用回环地址的独立测试服务。首次结果为 **247 通过、2 失败、1 跳过**，耗时约 13.3 分钟，未主动中止。

两项初次失败均保留原始报告与 trace：

1. `collage worker renders 80 layouts exact pixels full sources RAW and atomic recovery`：缺少公开 RAW 夹具 `sample.DNG`。运行 `npm run test:web:fixtures` 后，清单中的 RAW 样本下载与校验通过。
2. `video import playback range and removal preserve source and photo counts`：当前进程的 `PATH` 缺少 `ffmpeg`，报 `spawnSync ffmpeg ENOENT`。在忽略的测试工具目录安装独立 `ffmpeg`、`ffprobe`，仅为补验进程设置 `PATH`、`PHOTO_FFMPEG` 和 `PHOTO_FFPROBE`。

补齐依赖后执行 `npm run test:browser -- --last-failed --reporter=dot,json`，**2/2 通过**，耗时约 20.3 秒，无重试后不稳定项。没有修改应用代码或测试断言。合并两次运行的证据，249 个不同用例通过、1 个可选用例跳过；这不是单次全绿结果，也不代表另一个 `test:web` 浏览器配置全部复跑。

跳过的是 `real local depth UI imports weights cancels and reopens the mask`，原因是 `Explicit public model fixtures required`；本次未下载额外深度模型权重，不把该场景记录为实测通过。

本机证据目录为 `.test-artifacts/continuation-2026-11-16/`：

| 文件 | SHA-256 |
| --- | --- |
| `browser-results.json` | `6e3bdeb3a9d05c2687adb23214a85cc16eea037155221c6bdff0eea77fd54ecb` |
| `browser-recheck.json` | `815a7749ee85fd0e9320f66a2146298c4a77bc33d6b9cc591fbe960b811ff511` |

初次失败上下文与 trace 另存于该目录的 `initial-failures/`，避免后续运行清理测试输出时覆盖。报告、截图、trace 和工具二进制不提交到 Git。

## 发行产物与安装边界

本次验证使用的冻结 EXE 与正式安装器 SHA-256：

| 文件 | SHA-256 |
| --- | --- |
| `PhotoCollection.exe` | `97c5cee5a2918aa5b00d1b760c7eac1d8184fa3741ebaa4f61a580df6772a2a4` |
| `PhotoCollection-Setup-2.7.4-x64.exe` | `829b2d7a0ad2d1446df4814f7f135ac3eb3f40af7ea33cf47713aa3775dd09f5` |

当前账户已有注册的 2.7.4 安装，安装验证器的保护仍有效。本次没有绕过保护、覆盖安装、卸载现有程序或修改注册信息。当前账户没有可用的代码签名证书，安装器状态为 `NotSigned`，因此受信任 CA 签名与干净 Windows 环境的安装、跨版本升级、卸载仍待独立验收。

既有发布和安装边界继续以 [2.7.4 版本验证记录](windows-2.7.4-verification.md) 与 [Windows 签名流程](windows-release-signing.md) 为准。本次没有发布、推送或部署，也没有增加人工实机验收结论。
