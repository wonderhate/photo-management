# 共用便利店网站

便利店使用 `https://photomanagement.online/midnight-store/`，摄影根页面及 `/cosmic-atlas/` 共用已有 `photomanagement` EdgeOne 项目。没有修改 DNS 或摄影 AI 中转。

`frontend/scripts/package-showcase.py` 按顺序合并已登记的 Atlas 和便利店。便利店登记在本机 `.local-notes/midnight-store-public.json`，指向固定产物目录和 SHA-256 清单；缺文件、额外文件、内容变化、路由冲突或无法识别的 Service Worker 会阻止发布。登记和服务端凭据不会出现在公开网站中。

便利店包含静态目录和同项目的私有 Node 云函数；`cloud-functions/` 由 EdgeOne 构建器识别，不能复制到静态资源目录。CloudBase 服务密钥只放在 EdgeOne 项目服务端环境中，已有数据库继续保存业务数据。

摄影 Service Worker 同时排除 `/cosmic-atlas/` 与 `/midnight-store/`；三个应用的 CSP 范围保持独立。未来发布必须保留两个登记指向的产物，更新共享应用时使用最新完整发布包为基线。

```powershell
python -m unittest discover -s frontend/tests -p "test_shared*.py"
node --test frontend/tests/package-showcase.test.mjs
```

在本机创建 `.local-notes/midnight-store-public.json`，只填写以下两项。将示例路径换成实际绝对路径。

```json
{
  "directory": "D:/releases/midnight-store/v1/public",
  "manifest": "D:/releases/midnight-store/v1/manifest.json"
}
```

2026-11-16 已完成正式合包发布并登记 `.local-notes/midnight-store-public.json`；后续摄影打包请保留登记指向的固定产物目录和清单。945 个公开文件的线上哈希一致，摄影与 Atlas 功能保留，旧 Railway 和 CloudBase 应用托管已移除。
