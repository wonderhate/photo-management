# Windows 签名与安装验收

本文说明后续构建的发布流程。已经发布的 2.7.4 及更早 Windows 包没有应用发布者 Authenticode 签名；新增脚本不会追溯改变既有 Release 文件。SHA-256 用于核对文件完整性，不等同于 Windows 发布者信任。

## 证书要求

公开发布应使用含代码签名用途和私钥的 PFX，证书链必须由全新 Windows 机器默认信任的受支持 CA 签发。自签名证书只能用于明确配置了信任链的隔离测试环境，不会自动成为用户机器上的受信任发布者，不能作为正式公开发布证书。时间戳使用 RFC 3161，默认服务器为 `http://timestamp.digicert.com`，可通过 `PHOTO_SIGNING_TIMESTAMP_URL` 更换。

仓库配置以下 Actions secrets：

- `WINDOWS_SIGNING_CERTIFICATE_BASE64`：完整 PFX 的 Base64，包含私钥，不包含额外说明文字。
- `WINDOWS_SIGNING_CERTIFICATE_PASSWORD`：PFX 密码。

不要把 PFX、密码、Base64 或本机环境配置提交到仓库。CI 只在临时 runner 解码证书，签名密码通过环境传给签名进程，不写入构建脚本。正式发布机器还应按证书供应商要求保护私钥和恢复材料。

## 构建行为

普通本地构建不强制证书，但会明确警告产物未签名：

```powershell
.\build-windows.ps1 -SkipDependencies
.\build-installer.ps1
```

本地候选包可输出到独立目录，保留已有发行产物：

```powershell
.\build-windows.ps1 -SkipDependencies -OutputDirectory '.test-artifacts/windows-candidate/release'
.\build-installer.ps1 -PackageDirectory '.test-artifacts/windows-candidate/release/windows/PhotoCollection' -OutputDirectory '.test-artifacts/windows-candidate/release'
```

Windows 构建要求自定义输出目录尚不存在；安装器允许沿用该目录，但拒绝覆盖其中已有的同名安装文件。指定自定义包目录时，必须同时指定安装器输出目录。相对路径均基于仓库根目录；未指定参数时继续使用 `releases/`。独立目录不改变签名要求，也不代表完成了安装验收。

需要签名时，在当前 PowerShell 会话设置 `PHOTO_SIGNING_CERTIFICATE` 和 `PHOTO_SIGNING_PASSWORD`，然后运行：

```powershell
.\build-windows.ps1 -SkipDependencies -RequireSignature
.\build-installer.ps1 -RequireSignature
```

`-RequireSignature` 在证书配置缺失时直接失败。签名配置存在时，冻结的 `PhotoCollection.exe` 在资源清单和 ZIP 生成前签名并验签；安装器编译同时签名安装器和 Inno 卸载器，编译后再次验签安装器，实际安装验收再核对卸载器。安装器脚本会拒绝把旧的未签名冻结 EXE 混入签名安装包，需用相同证书配置重新运行两个构建脚本。完成后清除当前会话的证书路径和密码。

签名助手使用 Windows SDK 的 `signtool.exe`、SHA-256 文件摘要和 RFC 3161 时间戳。可用 `desktop/sign_windows.py --verify-only <exe>` 单独验签；构建与安装验收都会检查签名，而不只检查文件是否存在。

## 发布工作流

手动运行 `Windows release files` 时，`signing=required` 是默认值。缺少 secrets、证书无效、签名或验签失败都会终止，不会转为未签名上传。只有明确选择 `signing=disabled` 才允许未签名构建，日志和工作流摘要会显示醒目警告。

工作流下载公开 v2.7.3 安装器，并要求 SHA-256 为 `2a98b01aa7069481e8d92cec445dd92cfef5d995975ac6bafbe89bade5160891`。随后在同一个全新 `windows-latest` runner 上完成：

1. 实际安装 2.7.3，启动旧版冻结应用并建立隔离合成图库。
2. 覆盖安装当前版本，核对注册版本、快捷方式以及配置、数据库和原始合成文件的保留。
3. 启动当前冻结应用，执行现有 `verify_package.py` 功能验收和数据库完整性检查。
4. 签名模式额外核对当前安装器、已安装 EXE 和实际卸载器的 Authenticode 状态。
5. 运行真实卸载器，确认程序与快捷方式移除，配置、数据库和原片保留。

只有以上步骤全部通过后，工作流才向已有草稿上传文件；它不会自动公开 Release。若公开旧版安装器被替换或哈希变化，跨版本验收会失败，不能改记录冒充通过。

## 本机边界

`desktop/verify_installer.py` 会在任何安装操作前拒绝已有注册安装的账户。不得在已有正式副本的本机账户绕过此保护；应使用独立测试账户、虚拟机或 CI 的全新 runner。测试数据只位于 `.test-artifacts/`，不调用付费 AI，也不读取私人图库。
