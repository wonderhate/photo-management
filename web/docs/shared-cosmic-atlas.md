# 与宇宙尺度共用静态站点

现有摄影网站根路径及 18 张公开照片保留；宇宙尺度位于 `/cosmic-atlas/`，共用原 EdgeOne Makers 项目。

`frontend/scripts/package-showcase.py` 在原公开文件校验后调用 `shared-cosmic-atlas.py`，按 `.local-notes/cosmic-atlas-public.json` 加入已经验证的宇宙静态产物。没有登记文件时维持原打包行为；有登记但文件丢失、哈希改变、路径冲突或存在未登记文件时停止打包。登记、源码、本机路径和凭据不会进入公开站点。

普通 `npm run author` 发布因此会保留已登记的宇宙项目。保留登记指向的产物目录和清单；需要迁移时重新生成登记，不要删除产物后绕过校验发布。

安全头仅在 `/cosmic-atlas/*` 允许同源摄像头及 WASM 编译；摄影根页面继续禁用摄像头。打包时为摄影 Service Worker 加入宇宙路径排除，避免大型资源进入摄影离线缓存或被导航回退处理。其他摄影页面、图库和选片逻辑不变。

验证：

```powershell
python frontend/tests/test_shared_cosmic_atlas.py
node --experimental-strip-types --test frontend/tests/package-showcase.test.mjs
```

宇宙项目的 `scripts/prepare-shared-site.py` 负责使用已有公开 ZIP 合并当前版本；其 `scripts/check-shared-site.mjs` 在本机模拟正式路径、安全头与根 PWA，验证真实模型加载及桌面/手机体验。

2026-11-16 已在原生产项目上线，最终部署编号 `dp081jm7z67l`。根首页及原 18 张公开照片保持一致；933 个可访问文件的线上哈希核对通过，宇宙页面真实模型加载、九尺度、桌面/手机尺寸及摄影 PWA 隔离检查通过。`.mjs` 和 WASM 的实际 MIME 响应头均已验证。未更改 DNS 或 AI 中转。
