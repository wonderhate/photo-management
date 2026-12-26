# ADR-M0：共享 UI 源边界与分批迁移

- 状态：M0 修正基线，等待 Antigravity/Claude 复验
- 日期：2026-12-20
- 决策：D0=A
- 相关目录：`frontend/src` 与 `web/frontend/src`

## 决策摘要

浏览器继续作为轻量本地工作台。两端共享设计 Token、文案、能力契约和关键流程，存储、文件选择器、worker、本地后端和重模型能力通过适配层分层。M0 不合并两棵 src 树，也不改 package、构建入口、存储层或备份 API。

## 可执行基线

差异分类见 `docs/shared-ui-diff-classification.md`，机器可读冻结表见 `docs/shared-ui-freeze-v1.json`。运行以下命令作为 CI 门禁：

```powershell
python scripts/check_shared_ui_baseline.py
```

该脚本检查当前两侧 SHA-256、差异分类集合、12 个 web-only 独占清单、20 个冻结文件的存在性和哈希，并逐行交叉核对本 ADR 的人读冻结表与 JSON。哈希一律按 LF 归一化后的字节计算（CRLF 与 LF 视为同一内容），所以 Windows 工作树与 Linux 检出得到相同哈希；直接在 Windows 用 `Get-FileHash` 算 CRLF 文件得不到表中数值。未登记差异、哈希漂移、ADR 漂移或独占层规则回退直接失败。

`#1 App.tsx` 登记 `BrowserLibraryContext` 与浏览器运行时路由为唯一合法差异；替换浏览器 `faces/smart` 静默跳转时必须保留该上下文和轻量路由边界。`#6 browser/api.ts` 与 `#7 browser/storage.ts` 是永久独占运行时层，允许 File System Access、`library.json` 等内部实现差异，但共享导出函数签名与错误类型必须保持契约兼容。CI 规则名分别为 `hash-and-adapter-contract` 与 `runtime-adapter-contract`。

## 分批迁移顺序

1. 冻结本 ADR、分类清单和首批 20 个关键文件。
2. 先统一 schema、i18n key、Token、ARIA 和关键流程测试。
3. 再收敛纯展示组件和 workspace 页面，逐页验证 Windows 与浏览器。
4. 用 adapter 接入文件选择、存储、worker、任务和 AI 能力。
5. 未登记差异阻断 CI，已登记运行时差异必须有 owner、回滚方式和目标阶段。

## 首批 20 个关键文件冻结表

| # | 桌面路径 | 浏览器路径 | desktop SHA-256 | browser SHA-256 | owner | 允许差异 | CI 规则 | 目标阶段 |
| ---: | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | `frontend/src/App.tsx` | `web/frontend/src/App.tsx` | `255280f69b85b547d0c4b198630a87c78fce2cc396faf467bc69030644b0ccc6` | `fd99850468df2be14bae1be99d1b1b517df5fae3da1a8a4e252a88f1a6efde9c` | Antigravity | BrowserLibraryContext and browser runtime routing only | `hash-and-adapter-contract` | M1-B |
| 2 | `frontend/src/browser/Start.tsx` | `web/frontend/src/browser/Start.tsx` | `c1fb0631502828a2f008296cf3a4cae7f641a39b7dc4b96599d31a1457f720eb` | `7800bd9fc2b3564f27d7ee5b161cae7f84f5e55463c48b470e23ec2db3bedc67` | Antigravity | runtime adapter or platform capability only | `hash-and-adapter-contract` | M1-B |
| 3 | `frontend/src/browser/DemoExperience.tsx` | `web/frontend/src/browser/DemoExperience.tsx` | `6dd2bdb1d95c287c254724a847eba2ef92982f566a4c42608e4db006fe5a2b04` | `9779685be47e250ebbf3811194978c6b297c904f29c241abfd50d3d10b8a4cb8` | Antigravity | runtime adapter or platform capability only | `hash-and-adapter-contract` | M1-B |
| 4 | `frontend/src/browser/Showcase.tsx` | `web/frontend/src/browser/Showcase.tsx` | `a42d5ae63b5100b67f69e5218696e541f36d69d3bd9718792f56ed9709e97ca5` | `1d58b3729412c83ef35dfc02bccdb92e0a049c4d70dc5b137c36fd1740bf1208` | Codex | runtime adapter or platform capability only | `hash-and-adapter-contract` | M1-B |
| 5 | `frontend/src/browser/Settings.tsx` | `web/frontend/src/browser/Settings.tsx` | `1c1e5303684e012e009e77cc39673bceb5fb1cf28ef422b5c2f0a53861a8c7fb` | `1c1e5303684e012e009e77cc39673bceb5fb1cf28ef422b5c2f0a53861a8c7fb` | Antigravity | runtime adapter or platform capability only | `hash-and-adapter-contract` | M1-B |
| 6 | `frontend/src/browser/api.ts` | `web/frontend/src/browser/api.ts` | `66606cf9fd490449077c6b46be4e48662fcdd4ae3a9a73725b96847742c974f1` | `770f8f83c8e61657c31b79e447181be8a4092339d0f45b5916695b9c50bb6cd2` | Antigravity | runtime implementation differences; shared export signatures and error types remain contract-checked | `runtime-adapter-contract` | M1-B |
| 7 | `frontend/src/browser/storage.ts` | `web/frontend/src/browser/storage.ts` | `3f01dbafc12daafb7b97342a6239757ebeb45d20f04cf02a32415022e4bedc69` | `5b7258270be6b59f681bf7811b5480dcf62c2e73a27d35e4d94a6ec8b329463e` | Antigravity | runtime implementation differences; shared export signatures and error types remain contract-checked | `runtime-adapter-contract` | M1-B |
| 8 | `frontend/src/components.tsx` | `web/frontend/src/components.tsx` | `f73d1688d789a2484fdf7b888ea67899905936fd0f335aa33dda4e99e9eb3d63` | `271683a87f72e5928d0dc46772b627d477d091eddf17b1649525752bce1defdd` | Antigravity | none without ADR update | `hash-and-contract` | M1-B |
| 9 | `frontend/src/core/capability-adapter.ts` | `web/frontend/src/core/capability-adapter.ts` | `c1e69d2721dc6e902d340fb0f7afb4e56cc0d3bafa36577e87df85094b606bae` | `b352c9e6214fa8a43677332b2fd8f2e8636ba3b5b4d91fbf9b67fcc5c10ea575` | Antigravity | runtime adapter or platform capability only | `hash-and-adapter-contract` | M1-B |
| 10 | `frontend/src/core/editing.ts` | `web/frontend/src/core/editing.ts` | `f66969e446059c9894b2da127dc1f4b8bc3f69afe59358cea60f4584bd4c9018` | `f66969e446059c9894b2da127dc1f4b8bc3f69afe59358cea60f4584bd4c9018` | Antigravity | none without ADR update | `hash-and-contract` | M1-B |
| 11 | `frontend/src/SettingsPage.tsx` | `web/frontend/src/SettingsPage.tsx` | `1378562b0b0c5096f14a4f7a0b60e4e2d2421c7236d7b1a5a18faacafce2e8a4` | `6c759d56920761530a0637d13283f9edea23c8f85d0d5d7e34a230ec89c74d8c` | Antigravity | none without ADR update | `hash-and-contract` | M1-B |
| 12 | `frontend/src/workspace/CapabilitiesPanel.tsx` | `web/frontend/src/workspace/CapabilitiesPanel.tsx` | `e39b68fd828f832ea06359bb51ca65c86772e415d97a05dc9a34db92bda4d943` | `e39b68fd828f832ea06359bb51ca65c86772e415d97a05dc9a34db92bda4d943` | Codex | none without ADR update | `hash-and-contract` | M1-B |
| 13 | `frontend/src/workspace/WorkspaceNavigation.tsx` | `web/frontend/src/workspace/WorkspaceNavigation.tsx` | `8c80c82385025458270825064161ebd52c3a14cd34431c68c70abf3ac3b747f7` | `673c6b4559f856a94971649e535b0bafc2025fecd10ca7b1d17a4b6cbed7cf08` | Antigravity | none without ADR update | `hash-and-contract` | M1-B |
| 14 | `frontend/src/workspace/PageTransition.tsx` | `web/frontend/src/workspace/PageTransition.tsx` | `b4c04481dad61eac7e38b65a2adad8b0a795983cd03569d0d497e5b5b6112bc6` | `b4c04481dad61eac7e38b65a2adad8b0a795983cd03569d0d497e5b5b6112bc6` | Antigravity | none without ADR update | `hash-and-contract` | M1-B |
| 15 | `frontend/src/workspace/PhotoInformation.tsx` | `web/frontend/src/workspace/PhotoInformation.tsx` | `540c7048f7dc343e9f83dc6290f29b9b55d5532b3c8f3283a8bb01073556e29f` | `540c7048f7dc343e9f83dc6290f29b9b55d5532b3c8f3283a8bb01073556e29f` | Antigravity | none without ADR update | `hash-and-contract` | M1-B |
| 16 | `frontend/src/workspace/PhotoSimilarity.tsx` | `web/frontend/src/workspace/PhotoSimilarity.tsx` | `9b0ed89e3af56ea710abacf35e30a50c3324885178d3e3596cc65b08392c1943` | `9b0ed89e3af56ea710abacf35e30a50c3324885178d3e3596cc65b08392c1943` | Antigravity | runtime adapter or platform capability only | `hash-and-adapter-contract` | M1-B |
| 17 | `frontend/src/workspace/ViewerPicture.tsx` | `web/frontend/src/workspace/ViewerPicture.tsx` | `565f10b14fbe85cbfe7f0a28408650bd7b064fe217d9a43580bc065345c5ac5f` | `565f10b14fbe85cbfe7f0a28408650bd7b064fe217d9a43580bc065345c5ac5f` | Antigravity | runtime adapter or platform capability only | `hash-and-adapter-contract` | M1-B |
| 18 | `frontend/src/StorageSettings.tsx` | `web/frontend/src/StorageSettings.tsx` | `91c20d45f2e7181b4271ee57b67f21c7cbe5f7bea4b4218d033b2ab8e8d14291` | `91c20d45f2e7181b4271ee57b67f21c7cbe5f7bea4b4218d033b2ab8e8d14291` | Codex | none without ADR update | `hash-and-contract` | M1-B |
| 19 | `frontend/src/ArtPage.tsx` | `web/frontend/src/ArtPage.tsx` | `d0894a9961a40e36b6f556ab50ce58de13cefd108b3cdaef4bd170b789cdb3b9` | `d0894a9961a40e36b6f556ab50ce58de13cefd108b3cdaef4bd170b789cdb3b9` | Codex | none without ADR update | `hash-and-contract` | M1-B |
| 20 | `frontend/src/i18n.ts` | `web/frontend/src/i18n.ts` | `3ef6b1f5d7fe8ddaa25cfc659817aa2aa7d494decf7a9427e78e84980faedecd` | `366db26b5b0e5df3da3f7fcd18ab687cd45611da687a53a4249a6d93cc7d5cc8` | Codex | runtime adapter or platform capability only | `hash-and-adapter-contract` | M1-B |
## 三方签核留位

| 角色 | 状态 | 日期/备注 |
| --- | --- | --- |
| Codex | 已准备 | 2026-12-20，基线由当前工作树生成 |
| Antigravity | 待复验 | 由前端边界审查人填写 |
| Claude | 待复验 | 由正式验收人填写 |

## 回滚

- M0 不删除旧路由、旧 API 或源文件。
- 共享组件迁移失败时回退到该文件原来的端内实现。
- capability manifest 版本回退到上一个已知版本，页面显示能力状态，不静默跳转。
