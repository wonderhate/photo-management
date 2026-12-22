# 2026-11-16 隔离复验记录

下述较早的桌面、前端和完整浏览器复验的应用源码基于提交 `65cbcbf`，沿用 `codex/darkroom-library-picker` 分支和 2.7.4 版本。后续新增独立合成图库恢复工具，并依据 5 万张合成照片实测优化了深分页查询；这项变更的回归与跨盘恢复结果另见 [专门记录](library-recovery-verification.md)。随后基于 `ae6be0f` 重建独立 Windows 候选包，冻结 EXE 已包含分页优化，结果单独记在本文末尾。原有发行标签、安装器及发布文件保持不变。所有新建图库与测试素材均位于忽略的 `.test-artifacts/`，没有访问私人图库或调用付费生图。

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

较早验证使用的原有冻结 EXE 与正式安装器 SHA-256：

| 文件 | SHA-256 |
| --- | --- |
| `PhotoCollection.exe` | `97c5cee5a2918aa5b00d1b760c7eac1d8184fa3741ebaa4f61a580df6772a2a4` |
| `PhotoCollection-Setup-2.7.4-x64.exe` | `829b2d7a0ad2d1446df4814f7f135ac3eb3f40af7ea33cf47713aa3775dd09f5` |

当前账户已有注册的 2.7.4 安装，安装验证器的保护仍有效。本次没有绕过保护、覆盖安装、卸载现有程序或修改注册信息。当前账户没有可用的代码签名证书，安装器状态为 `NotSigned`，因此受信任 CA 签名与干净 Windows 环境的安装、跨版本升级、卸载仍待独立验收。

既有发布和安装边界继续以 [2.7.4 版本验证记录](windows-2.7.4-verification.md) 与 [Windows 签名流程](windows-release-signing.md) 为准。本次没有发布、推送或部署，也没有增加人工实机验收结论。

## 独立 Windows 候选包复验

基于提交 `ae6be0f`，使用 `build-windows.ps1 -SkipDependencies -OutputDirectory` 在新目录构建 2.7.4 候选包，构建标识为 `476f8b70e872d386`。该候选包含深分页优化，原有 `releases/` 文件没有被替换；它尚未公开发布。构建脚本新增独立输出目录，拒绝覆盖已有的自定义输出目录；安装器脚本新增包目录与输出目录参数，指定自定义包时要求显式提供输出目录，并拒绝覆盖其中已有的同名安装文件。

本机证据目录为 `.test-artifacts/windows-candidate-20261116-e43b94da/`，报告、日志、合成图库和候选二进制均不提交 Git。

| 检查 | 结果 |
| --- | --- |
| PowerShell 构建脚本解析、UTF-8 BOM 和两项目录约束检查 | 通过；验证已有输出目录被拒绝、自定义包缺少输出目录被拒绝 |
| 前端生产构建与 PyInstaller 冻结 | 通过，复用本机已有依赖 |
| 发布目录隐私、资源和文件哈希审计 | 7,036 个文件通过；不含私人配置、数据库、凭据或模型权重 |
| ZIP 完整内容校验 | 7,037 个文件逐项核对大小与 SHA-256，通过；包含发布清单本身 |
| 实际冻结 EXE 工作流 | 启动、EXIF、去重、统计、草稿、导出、安全移除、Windows 凭据加密、中文排版及水印衔接通过；原片哈希不变 |
| 实际冻结 EXE 分页 | 新生成 163 张合成 JPEG，升序与降序分别核对各页为 80、80、3、0 张，与单次完整响应顺序一致；筛选后的第二页通过 |
| 原生 WebView2 窗口 | 构建标识匹配，`app_ready`、`home_ready`、`isolated`、`wasm`、`worker`、`window_loaded` 全部为 `true` |
| 原发行文件保护 | 5 个原有发行文件的 SHA-256 与构建前一致 |

分页检查使用 96×64 合成 JPEG，只补验新冻结程序的分页正确性，不是新一轮 5 万张性能测试。所有验收子进程清除继承的 `PHOTO_*` 设置及云端 AI 密钥，并显式指定隔离图库、模型、配置、导出和用户状态目录；未调用付费生图。

| 文件 | SHA-256 |
| --- | --- |
| 候选 `PhotoCollection.exe` | `639f34f7c952750b18aa645bf6c4605db09c4305cc712693b6e0b0cc79f6ead7` |
| 候选 `PhotoCollection-Windows.zip` | `10b3e8c40298802fb582b6b2dd7d3c98758b80e0bc6065c7b7853011686ec49b` |
| 候选 `release-manifest.json` | `6a7f2e35e37fe87e5ee8eb0b35a6ff93c99e03377399b718d2d9f1480ab3c8a7` |

候选 EXE 的 Authenticode 状态为 `NotSigned`。首次构建时未发现可用的安装编译器，便携编译器准备受执行策略限制，当时没有生成新安装器；用户随后自行安装 Inno Setup，后续实际编译结果见下节。既有注册安装未被覆盖，签名、干净环境安装、跨版本升级及卸载仍待独立验收。本轮未重复执行完整后端或浏览器套件，沿用分页优化后的 475 通过、8 跳过和定向浏览器 12/12 结果。

## 独立候选安装器构建

2026-11-16 使用用户已安装的 `C:\Program Files\Inno Setup 7\ISCC.exe`，通过 `--version` 确认为 **7.1.1**，编译器 Authenticode 为 `Valid`，发布者为 Pyrsys B.V.。直接复用上述已验收的候选包，通过 `build-installer.ps1 -Compiler ... -PackageDirectory ... -OutputDirectory ...` 构建，没有重建冻结 EXE 或覆盖原有发行目录。

| 检查 | 结果 |
| --- | --- |
| 编译前发布包审计 | 7,036 个文件的隐私、资源和 SHA-256 检查通过 |
| WebView2 引导程序 | 1.3.315.17；Authenticode 为 `Valid`，发布者为 Microsoft Corporation；仅打包，未运行 |
| Inno Setup 实际编译 | 通过，编译器记录 `Successful compile (17.266 sec)` |
| 产物静态检查 | PE 头有效，产品版本去除资源字段填充空格后为 2.7.4，大小为 290,502,792 字节 |
| 同名输出防覆盖 | 再次调用构建脚本时明确拒绝覆盖；安装器 SHA-256 不变 |
| 既有产物保护 | 原发行文件 5/5 哈希不变；候选 EXE、ZIP 和发布清单哈希不变 |

候选安装器位置为 `.test-artifacts/windows-candidate-20261116-e43b94da/release/PhotoCollection-Setup-2.7.4-x64.exe`，SHA-256 为 `1a46658693831ee02331d4cf5a7d57042c6d9d9f253439ef68cefe0c9d0f0647`。同一证据目录新增 `build-installer.log`、`installer-verification.json`、`installer-no-overwrite.log` 和 `verify-installer.ps1`；产物、日志和检查工具不提交 Git。

该安装器及其卸载器是**未签名测试候选**，不是新的正式发行。本次仅完成编译、输入包审计、静态头部/元数据检查、哈希与防覆盖验证，没有执行安装器或卸载器，也没有对安装器压缩负载另做完整解包核验。当前账户原有注册安装保持不变；真实 CA 签名、干净机器安装、覆盖安装、跨版本升级及卸载仍待隔离环境验收。本次没有访问私人图库、调用付费 AI、推送或部署。
