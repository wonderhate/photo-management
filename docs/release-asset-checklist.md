# 2.8.0 发布资产核对清单

本清单只描述本地仓库中的发布元数据，不代表本次已经重新发布或部署。当前版本真相由 backend/version.py、四个 package.json 及三个 lockfile、web/frontend/src/browser/windows-release.json 和当前版本验证记录共同校验，冲突时由 scripts/check_release_truth.py 失败阻断。

## 本地元数据

| 项目 | 当前值 |
| --- | --- |
| 版本 | 2.8.0 |
| GitHub Release | https://github.com/wonderhate/photo-management/releases/tag/v2.8.0 |
| 直连目录 | https://ai.photomanagement.online/downloads/2.8.0/ |
| GitHub 备用目录 | https://github.com/wonderhate/photo-management/releases/download/v2.8.0/ |

| 资产 | 字节数 | SHA-256 |
| --- | ---: | --- |
| PhotoCollection-Setup-2.8.0-x64.exe | 284986856 | 65b6c5382f393941bc5b24106eb73659607c01a720a34dfecfdd893d35547e49 |
| PhotoCollection-Windows-2.8.0-x64.zip | 321025061 | babe69f63ff29d5283f483619961a67d5f482885beb962ed9a962808d6e6f837 |

## 发布前线上核对

执行发布或重新指向下载页前，逐项记录时间、地址、HTTP 结果和执行人：

- [ ] GitHub Release 标签为 v2.8.0，资产名称、字节数和 SHA-256 与 windows-release.json 一致。
- [ ] 直连目录的安装包和 ZIP 均返回 HEAD 200，并支持预期的 Range 206。
- [ ] 完整下载后的 SHA-256 与清单一致。
- [ ] 下载页版本、文件名、大小、SHA-256、未签名说明和 WebView2 说明一致。
- [ ] 安装包签名状态已单独记录。未采购证书时必须醒目标注“未签名 + SHA-256”。
- [ ] Windows 10/11 独立 VM 的全新安装、升级、覆盖、无 WebView2、卸载和重装证据已归档。
- [ ] 旧版下载与上一份可安装公开版本仍可回退。

本次 M0 不执行线上 HEAD、Range、完整下载、清洁机安装、签名采购、发布或部署。

