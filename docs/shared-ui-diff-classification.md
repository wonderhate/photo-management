# 共享 UI 差异分类清单

本清单由当前工作树生成，将 `frontend/src` 与 `web/frontend/src` 中的 CRLF 归一化为 LF 后，比较同名文件的 SHA-256。两端能力文案已同步后，当前基线以实际结果为准。

- `frontend/src` 文件数：377
- `web/frontend/src` 文件数：382
- 同名文件：370
- root-only 文件：7
- web-only 文件：12
- 归一化后差异：31

## 分类定义

| 结论 | 含义 |
| --- | --- |
| 保留 | 数据或模型清单先保持双份，只校验契约。 |
| 收敛 | 纯 UI、文案或领域契约分批收敛。 |
| 适配 | 共享调用契约，运行时由 adapter 保持差异。 |
| 独占 | 平台、文件系统、worker 或网络边界保持独立。 |

## 统计

- 保留：0
- 收敛：12
- 适配：9
- 独占：10

## 当前同名差异文件（31 个）

| 相对路径 | frontend SHA-256 | web SHA-256 | M0 结论 | 差异原因 |
| --- | --- | --- | --- | --- |
| `AlbumsPage.tsx` | `6304703ec3685a935755d4e6a6e24bf244ef2e5e126599566cf9fc275368dbbe` | `f02b8d2b55f962dcec1f9716d52cb6a93275d3a99ee76f733130e58303e0b570` | 收敛 | 界面结构、文案或纯领域契约适合分批收敛 |
| `AnalysisPages.tsx` | `151892401e5d477b0855c96a588975654f7b2cb4896b3cd67b8d46c331ffe50a` | `1a8c473c72c89cf108bb27a271b9a3e3ebc18e51941a1e96a3f814b2b11f249d` | 收敛 | 界面结构、文案或纯领域契约适合分批收敛 |
| `App.tsx` | `255280f69b85b547d0c4b198630a87c78fce2cc396faf467bc69030644b0ccc6` | `fd99850468df2be14bae1be99d1b1b517df5fae3da1a8a4e252a88f1a6efde9c` | 收敛 | 界面结构、文案或纯领域契约适合分批收敛 |
| `SettingsPage.tsx` | `1378562b0b0c5096f14a4f7a0b60e4e2d2421c7236d7b1a5a18faacafce2e8a4` | `6c759d56920761530a0637d13283f9edea23c8f85d0d5d7e34a230ec89c74d8c` | 收敛 | 界面结构、文案或纯领域契约适合分批收敛 |
| `WatermarkPage.tsx` | `025fce11264fa9b55c30f6a0e8669817142bf6cb0e7d88961670af34a45b8b18` | `06a047dd34e73a2e185ee04bad80bb333c2836492750ca22b23e16d20ca7fc81` | 收敛 | 界面结构、文案或纯领域契约适合分批收敛 |
| `api.ts` | `31c5868aee6a1588074da85176f0ef1c23732b112f5d98751b94ccb13057ee7d` | `a7b50597610e223f187e9fd1958ab3446c0456c112f9c1c2d13a136b78aa7285` | 适配 | 共享接口和交互契约，运行时差异通过 adapter 保持 |
| `archive.css` | `600e41a23a47c7f219a6b576d470811d696483ddbe30bd49b5cd3dd115f2614a` | `5a408d48106b04efdf3fef76700e6b3871caca6bc9ccc32b3a8294bd816cb5a3` | 收敛 | 界面结构、文案或纯领域契约适合分批收敛 |
| `browser/DemoExperience.tsx` | `6dd2bdb1d95c287c254724a847eba2ef92982f566a4c42608e4db006fe5a2b04` | `9779685be47e250ebbf3811194978c6b297c904f29c241abfd50d3d10b8a4cb8` | 适配 | 共享接口和交互契约，运行时差异通过 adapter 保持 |
| `browser/PublicSite.tsx` | `523d5e466c8071e30d27ea6c3903d499e757106e9e8cdd4ee78e30e8741d204b` | `068f354aba77c9d5f92b13cccc55239c5ff70d4b10866a4e8895591c41559cfb` | 适配 | 共享接口和交互契约，运行时差异通过 adapter 保持 |
| `browser/Showcase.tsx` | `a42d5ae63b5100b67f69e5218696e541f36d69d3bd9718792f56ed9709e97ca5` | `1d58b3729412c83ef35dfc02bccdb92e0a049c4d70dc5b137c36fd1740bf1208` | 适配 | 共享接口和交互契约，运行时差异通过 adapter 保持 |
| `browser/Start.tsx` | `c1fb0631502828a2f008296cf3a4cae7f641a39b7dc4b96599d31a1457f720eb` | `7800bd9fc2b3564f27d7ee5b161cae7f84f5e55463c48b470e23ec2db3bedc67` | 适配 | 共享接口和交互契约，运行时差异通过 adapter 保持 |
| `browser/ToolsPage.tsx` | `2674326edccc101ea5950d4b1758f807a6449cd8859e49b49e29d332a159119e` | `155074f3b359a5927f42d04ab5876bdccf8232a79917124f75c51b13d1dd3835` | 适配 | 共享接口和交互契约，运行时差异通过 adapter 保持 |
| `browser/ai-studio.ts` | `9dc00a5409f0d18290941157e70144fb557393243753e74a09d09a2905fffc99` | `d82af4bb53979a5b7b8127f4d526415226b62ecf8df4c6a5acdb345e0ed22d6c` | 独占 | 浏览器、桌面、文件系统、worker 或网络能力不同，保留边界 |
| `browser/api.ts` | `66606cf9fd490449077c6b46be4e48662fcdd4ae3a9a73725b96847742c974f1` | `770f8f83c8e61657c31b79e447181be8a4092339d0f45b5916695b9c50bb6cd2` | 独占 | 浏览器、桌面、文件系统、worker 或网络能力不同，保留边界 |
| `browser/browser.css` | `095bc5b95fa18f42507789edf1ff3cf65eaaa032655c3ea560f151f5c10d73f6` | `3bc0160e4ebffa5e64b7b160c6e086572b230bebc5f4eab3967060d691bdc5ff` | 独占 | 浏览器、桌面、文件系统、worker 或网络能力不同，保留边界 |
| `browser/demo-experience.css` | `68ad206f065522633f693155a0c77f56912c5bbbf46feabc9f9fce741c1b0582` | `c55c4fbbbfd05cf9df9d317fd07a60d7989332f3e941359bf7a2c6e2a3736b79` | 独占 | 浏览器、桌面、文件系统、worker 或网络能力不同，保留边界 |
| `browser/edit-storage.ts` | `2d5315468ea23d433479f6a2da32cef9e112989ff29c4346bddf97fb4e582dfc` | `7b96453fff422faca062ea6116f1cf2745cc53e4720080898b45d0bbc2819140` | 独占 | 浏览器、桌面、文件系统、worker 或网络能力不同，保留边界 |
| `browser/lut-folders.ts` | `d247aea735cbebd172575439a4bb34b2e5771535c8d32bf2d183e414011e1bc6` | `906ad353a02c988e0acec6adca23431eb739ea8269f452d63db318fbb056e689` | 独占 | 浏览器、桌面、文件系统、worker 或网络能力不同，保留边界 |
| `browser/portfolio.ts` | `910c4a6f36b47a8ffa91286b42d440967248ace5bfd72697753202f6320a8b8c` | `6f4cba9bdc60bab6ef44056ad9d0594efc1046f95a12030be587ac20ab5074e5` | 独占 | 浏览器、桌面、文件系统、worker 或网络能力不同，保留边界 |
| `browser/public-site.css` | `7d8fca66b69802012f6cda24d49420b5a818be079db315684ad270c71fc3e512` | `a7575593a0ef8bd909ff01fe28dfeaaea21e70b5eec8c109e8c3053e8b227848` | 独占 | 浏览器、桌面、文件系统、worker 或网络能力不同，保留边界 |
| `browser/storage.ts` | `3f01dbafc12daafb7b97342a6239757ebeb45d20f04cf02a32415022e4bedc69` | `5b7258270be6b59f681bf7811b5480dcf62c2e73a27d35e4d94a6ec8b329463e` | 独占 | 浏览器、桌面、文件系统、worker 或网络能力不同，保留边界 |
| `browser/vision-models.ts` | `e904abfe57e787d9380bdee0746d83f4ae9f1a9ccb84b391f7307204e01ae7e2` | `e25b03627e2d8c5f6e7d9c34e44a1961f1b9645ddd3f7ce69db28ed06da6da85` | 独占 | 浏览器、桌面、文件系统、worker 或网络能力不同，保留边界 |
| `components.tsx` | `f73d1688d789a2484fdf7b888ea67899905936fd0f335aa33dda4e99e9eb3d63` | `271683a87f72e5928d0dc46772b627d477d091eddf17b1649525752bce1defdd` | 收敛 | 界面结构、文案或纯领域契约适合分批收敛 |
| `core/capability-adapter.ts` | `c1e69d2721dc6e902d340fb0f7afb4e56cc0d3bafa36577e87df85094b606bae` | `b352c9e6214fa8a43677332b2fd8f2e8636ba3b5b4d91fbf9b67fcc5c10ea575` | 适配 | 共享接口和交互契约，运行时差异通过 adapter 保持 |
| `core/frame-library.ts` | `7c98131e7b2d39b0ba9d32ee6fd0e7258d39108b3e0e368dc96acca76bbd4725` | `752488c045168d15e437d0ce33eebecc28bc1f2ac4eb76f6e62c99ac7575cddf` | 收敛 | 界面结构、文案或纯领域契约适合分批收敛 |
| `core/preference-store.ts` | `9d17125930dd8f3b2521eeb791a8260790d326736ebe212a23fd8819511e3beb` | `beb69bb2e971cebb261073cf909abb631a882637e758f0b1bc7de482b2ba89b5` | 收敛 | 界面结构、文案或纯领域契约适合分批收敛 |
| `i18n.ts` | `3ef6b1f5d7fe8ddaa25cfc659817aa2aa7d494decf7a9427e78e84980faedecd` | `366db26b5b0e5df3da3f7fcd18ab687cd45611da687a53a4249a6d93cc7d5cc8` | 适配 | 共享接口和交互契约，运行时差异通过 adapter 保持 |
| `main.tsx` | `9488096523d87a74496ad45197b19010f61e7aebfa5ef83a52340d7943c2ccd3` | `d217e9bc0f6c5116879e0cf4003ddce0d177e1c2a62bb14de8e9db59c2e0f55a` | 收敛 | 界面结构、文案或纯领域契约适合分批收敛 |
| `runtime.ts` | `51163c268cad18028dada7173fa099c10ab3a1d4c4a8698e70e4c1ee76eca37b` | `3d855150d582cc6eeb91eaa679a7683190bf71f45e610892b04e3fe95f58af01` | 适配 | 桌面临时会话通过同源代理重写运行时可访问 URL |
| `workspace/WorkspaceNavigation.tsx` | `8c80c82385025458270825064161ebd52c3a14cd34431c68c70abf3ac3b747f7` | `673c6b4559f856a94971649e535b0bafc2025fecd10ca7b1d17a4b6cbed7cf08` | 收敛 | 界面结构、文案或纯领域契约适合分批收敛 |
| `workspace/useGalleryPreferences.ts` | `57d77b742bde7f6333350ca63b9fb45a14454653f747ce9e64689bc1e69f4993` | `6ceca527abb15976fcb965c3d3cfad4c30472d4239710611f03451c9871ae1c5` | 收敛 | 界面结构、文案或纯领域契约适合分批收敛 |

## 12 个 web-only 文件

| 相对路径 | M0 结论 | 处理理由 |
| --- | --- | --- |
| `browser/LibraryContext.ts` | 独占 | web 端专属入口或能力，先保留，不向桌面树复制。 |
| `browser/ProductWalkthrough.tsx` | 独占 | web 端专属入口或能力，先保留，不向桌面树复制。 |
| `browser/WindowsDownload.tsx` | 独占 | web 端专属入口或能力，先保留，不向桌面树复制。 |
| `browser/memory-directory.ts` | 独占 | web 端专属入口或能力，先保留，不向桌面树复制。 |
| `browser/product-walkthrough.css` | 独占 | web 端专属入口或能力，先保留，不向桌面树复制。 |
| `browser/public-home.css` | 独占 | web 端专属入口或能力，先保留，不向桌面树复制。 |
| `browser/public-profile.ts` | 独占 | web 端专属入口或能力，先保留，不向桌面树复制。 |
| `browser/published-sample.ts` | 独占 | web 端专属入口或能力，先保留，不向桌面树复制。 |
| `browser/temporary-library.ts` | 独占 | web 端专属入口或能力，先保留，不向桌面树复制。 |
| `browser/windows-download.css` | 独占 | web 端专属入口或能力，先保留，不向桌面树复制。 |
| `browser/windows-release.json` | 独占 | web 端专属入口或能力，先保留，不向桌面树复制。 |
| `core/demo-sample.ts` | 独占 | web 端专属入口或能力，先保留，不向桌面树复制。 |
