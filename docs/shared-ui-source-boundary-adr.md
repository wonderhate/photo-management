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

该脚本检查当前两侧 SHA-256、差异分类集合、12 个 web-only 独占清单、20 个冻结文件的存在性和哈希，并逐行交叉核对本 ADR 的人读冻结表与 JSON。未登记差异、哈希漂移、ADR 漂移或独占层规则回退直接失败。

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
| 1 | `frontend/src/App.tsx` | `web/frontend/src/App.tsx` | `4b934b53307a85717e0ec2311c7790303e69b1124efe6656a80c163eef53b27f` | `6541bba1e707d6e7b8f2923391e09452ace4f1e6b68f5a3124b569880f4a80cf` | Antigravity | BrowserLibraryContext and browser runtime routing only | `hash-and-adapter-contract` | M1-B |
| 2 | `frontend/src/browser/Start.tsx` | `web/frontend/src/browser/Start.tsx` | `03c6e21dec093b02c614e2426c177b983bdd2837f587b847d1d7d98e5cfc1201` | `0d0f1377c577a470a446ec7672ba662fdb5a95d7d12655ee44d8491df710c62c` | Antigravity | runtime adapter or platform capability only | `hash-and-adapter-contract` | M1-B |
| 3 | `frontend/src/browser/DemoExperience.tsx` | `web/frontend/src/browser/DemoExperience.tsx` | `5ef0240e1f8f6e7286f8c2b1460efe50974bc82f78441b0f71f2caa399f91395` | `ee5ac3fa5621183863e4e564a0cda71a4d6ef70eaf1a32471a59b82c61b73cfd` | Antigravity | runtime adapter or platform capability only | `hash-and-adapter-contract` | M1-B |
| 4 | `frontend/src/browser/Showcase.tsx` | `web/frontend/src/browser/Showcase.tsx` | `3bd7fc8ff1ef84a60360fd5fe7e207a5fbe9f667e6f31be87736c21387516217` | `27cf12c9426f38642285797ceb8226f81db5a84bdff3d8c95d69b886c4ec0030` | Codex | runtime adapter or platform capability only | `hash-and-adapter-contract` | M1-B |
| 5 | `frontend/src/browser/Settings.tsx` | `web/frontend/src/browser/Settings.tsx` | `df34542516b3f1c085127ef3a4cba2bd2ed5a50247894d2de4b4714247a78f3b` | `cb843ddb09d281ca850301119e1f799e7d2b0c37de00b09bc599197295ba3fde` | Antigravity | runtime adapter or platform capability only | `hash-and-adapter-contract` | M1-B |
| 6 | `frontend/src/browser/api.ts` | `web/frontend/src/browser/api.ts` | `35cecc514e255ecf0f0ee922e32eb68ffff370b47f2a34762b3516046c6ec49e` | `95ee615bb2285d64fa50ba00e4f894999fe1c52790e510963c1d705204db8512` | Antigravity | runtime implementation differences; shared export signatures and error types remain contract-checked | `runtime-adapter-contract` | M1-B |
| 7 | `frontend/src/browser/storage.ts` | `web/frontend/src/browser/storage.ts` | `f113a4e4a5fe1c468e3440e6b1903379ef424265088c1764ce2089cb262e9c01` | `5b7258270be6b59f681bf7811b5480dcf62c2e73a27d35e4d94a6ec8b329463e` | Antigravity | runtime implementation differences; shared export signatures and error types remain contract-checked | `runtime-adapter-contract` | M1-B |
| 8 | `frontend/src/components.tsx` | `web/frontend/src/components.tsx` | `4a26ff0e7f5d9638aec821bd1db554b545cf3ada0cb009edba670b34de77620c` | `224da72f079ae605a9f99531c9b4bc518655c93c45deb061c350610399035d24` | Antigravity | none without ADR update | `hash-and-contract` | M1-B |
| 9 | `frontend/src/core/capability-adapter.ts` | `web/frontend/src/core/capability-adapter.ts` | `c1e69d2721dc6e902d340fb0f7afb4e56cc0d3bafa36577e87df85094b606bae` | `b352c9e6214fa8a43677332b2fd8f2e8636ba3b5b4d91fbf9b67fcc5c10ea575` | Antigravity | runtime adapter or platform capability only | `hash-and-adapter-contract` | M1-B |
| 10 | `frontend/src/core/editing.ts` | `web/frontend/src/core/editing.ts` | `64091119cb819877b911a244bd6bd760d3b042cca84ad2d99a52d246d482663b` | `f66969e446059c9894b2da127dc1f4b8bc3f69afe59358cea60f4584bd4c9018` | Antigravity | none without ADR update | `hash-and-contract` | M1-B |
| 11 | `frontend/src/SettingsPage.tsx` | `web/frontend/src/SettingsPage.tsx` | `0b6a5a13a62edbd89da23f6e1d57931afc23cfa23c344def71c153c2e06a49c2` | `7d0cc1f15ac2691b34e708228dd3db0d56668f4e4b4c5c895a6e6973bd52afde` | Antigravity | none without ADR update | `hash-and-contract` | M1-B |
| 12 | `frontend/src/workspace/CapabilitiesPanel.tsx` | `web/frontend/src/workspace/CapabilitiesPanel.tsx` | `30fd5a48bdbd643e29f64e8b18e31224d30d94a0cfb2b780441e8b9c7f7358b9` | `30fd5a48bdbd643e29f64e8b18e31224d30d94a0cfb2b780441e8b9c7f7358b9` | Codex | none without ADR update | `hash-and-contract` | M1-B |
| 13 | `frontend/src/workspace/WorkspaceNavigation.tsx` | `web/frontend/src/workspace/WorkspaceNavigation.tsx` | `8c80c82385025458270825064161ebd52c3a14cd34431c68c70abf3ac3b747f7` | `673c6b4559f856a94971649e535b0bafc2025fecd10ca7b1d17a4b6cbed7cf08` | Antigravity | none without ADR update | `hash-and-contract` | M1-B |
| 14 | `frontend/src/workspace/PageTransition.tsx` | `web/frontend/src/workspace/PageTransition.tsx` | `b4c04481dad61eac7e38b65a2adad8b0a795983cd03569d0d497e5b5b6112bc6` | `b4c04481dad61eac7e38b65a2adad8b0a795983cd03569d0d497e5b5b6112bc6` | Antigravity | none without ADR update | `hash-and-contract` | M1-B |
| 15 | `frontend/src/workspace/PhotoInformation.tsx` | `web/frontend/src/workspace/PhotoInformation.tsx` | `b5a0def932062877fbc0b56fdbb14727a8a4c820ef195f90f6536942dd3c3dc6` | `540c7048f7dc343e9f83dc6290f29b9b55d5532b3c8f3283a8bb01073556e29f` | Antigravity | none without ADR update | `hash-and-contract` | M1-B |
| 16 | `frontend/src/workspace/PhotoSimilarity.tsx` | `web/frontend/src/workspace/PhotoSimilarity.tsx` | `504a1b56632a2093e0324d20c8dfd3cf2b1d3ab79aca6d29440a7e1e0d099952` | `9b0ed89e3af56ea710abacf35e30a50c3324885178d3e3596cc65b08392c1943` | Antigravity | runtime adapter or platform capability only | `hash-and-adapter-contract` | M1-B |
| 17 | `frontend/src/workspace/ViewerPicture.tsx` | `web/frontend/src/workspace/ViewerPicture.tsx` | `7977c49134e57212259ecf519207307b7d4d7460eff8c6d291c719f3189810c0` | `565f10b14fbe85cbfe7f0a28408650bd7b064fe217d9a43580bc065345c5ac5f` | Antigravity | runtime adapter or platform capability only | `hash-and-adapter-contract` | M1-B |
| 18 | `frontend/src/StorageSettings.tsx` | `web/frontend/src/StorageSettings.tsx` | `7ebbb45f185f5e67c04691c32a954afadb4fed2a5159fce8ba1f7ba43f623078` | `7ebbb45f185f5e67c04691c32a954afadb4fed2a5159fce8ba1f7ba43f623078` | Codex | none without ADR update | `hash-and-contract` | M1-B |
| 19 | `frontend/src/ArtPage.tsx` | `web/frontend/src/ArtPage.tsx` | `53c8dbc7054b6d51f20a11efacd87a08f65c47f8874c7a29dbd06b263c776758` | `53c8dbc7054b6d51f20a11efacd87a08f65c47f8874c7a29dbd06b263c776758` | Codex | none without ADR update | `hash-and-contract` | M1-B |
| 20 | `frontend/src/i18n.ts` | `web/frontend/src/i18n.ts` | `be1220fd568921662fdc9f975f235de190db194e783e7d6b8dc845beaf60e61f` | `a8c4847f7517657f4b04862b5c9455e40c005816f1b7a02e61e48e594548fe0b` | Codex | runtime adapter or platform capability only | `hash-and-adapter-contract` | M1-B |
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
