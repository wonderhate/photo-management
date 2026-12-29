# 共用生日惊喜网站

生日惊喜与摄影主页共用 EdgeOne 项目，挂载在 `https://photomanagement.online/birthday-surprise/`，管理页为 `/birthday-surprise/admin/`。这两个入口缺少尾斜杠时，中间件以 308 重定向并保留查询参数。摄影站的 Service Worker 跳过生日惊喜请求。该路径单独设置同源摄像头权限、MediaPipe 文件类型、`private, no-store` 和 `noindex, nofollow`。

## 登记发布产物

以下路径以 `web/` 为基准。将固定版本的页面、管理页和 Node 云函数放在同一产物目录中。目录外另存一份 UTF-8 JSON 清单，`mount` 为 `/birthday-surprise/`，`files` 将每个相对文件路径映射到文件内容的 SHA-256 小写十六进制摘要。路径用正斜杠分隔，不加前导斜杠。

在本机创建 `.local-notes/birthday-surprise-public.json`，只填写以下两项。将示例路径换成实际绝对路径。

```json
{
  "directory": "D:/releases/birthday-surprise/v1/public",
  "manifest": "D:/releases/birthday-surprise/v1/manifest.json"
}
```

`frontend/scripts/package-showcase.py` 自动加载 `shared-birthday.py`。未登记时跳过，登记并校验通过后将清单写入 `release-manifest.json` 的 `birthday` 字段。后续摄影发布仍会使用这份登记，请保留对应版本的产物和清单。

## 必需文件

- `birthday-surprise/` 下的 `index.html`、`app.js`、`auth-ui.js`、`particles.js`、`hands.js`、`gesture-guide.js` 和 `styles.css`。
- `birthday-surprise/admin/` 下的 `index.html`、`style.css` 和 `admin.js`。
- `cloud-functions/birthday-surprise/api/[[route]].js`。
- `cloud-functions/birthday-surprise/runtime/` 下的 `accounts.mjs` 和 `database.mjs`。

可选文件也要列入清单。`birthday-surprise/` 下仅允许额外加入 `assets/[a-z-]+\.webp`，以及 `vendor/mediapipe/` 下的 `LICENSE.txt`、`README.md`、`hand_landmarker.task`、`vision_bundle.js` 和匹配 `wasm/[a-z_]+\.(js|wasm)` 的文件。

## 会阻止发布的情况

登记或清单无法读取、挂载路径错误、文件增减、摘要不符、符号链接、路径越界或与已有条目冲突都会使打包失败。共享包根目录已有的 `package.json` 必须声明 `"type": "module"`，缺失时脚本会自动补齐该文件。

已有生日惊喜响应头或无法识别的摄影 Service Worker 会阻止合并。若已有非空的 `middleware.js`，脚本要求其中已包含便利店与蓝桥的联合重定向规则。仅登记二者之一时会报 `Review Birthday shared redirect`。

在 `web/` 下运行独立测试。

```bash
python frontend/tests/test_shared_birthday.py
```
