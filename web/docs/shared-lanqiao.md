# 共用蓝桥网站

蓝桥与摄影主页共用 EdgeOne 项目，挂载在 `https://photomanagement.online/lanqiao/`。摄影站的 Service Worker 跳过蓝桥请求，访问 `/lanqiao` 时中间件以 308 补上尾斜杠并保留查询参数。蓝桥页面使用 `private, no-store` 和 `noindex, nofollow`。

## 登记发布产物

以下路径以 `web/` 为基准。将固定版本的静态资源和 Python 云函数放在同一产物目录中。目录外另存一份 UTF-8 JSON 清单，`mount` 为 `/lanqiao/`，`files` 将每个相对文件路径映射到文件内容的 SHA-256 小写十六进制摘要。路径用正斜杠分隔，不加前导斜杠。

在本机创建 `.local-notes/lanqiao-public.json`，只填写以下两项。将示例路径换成实际绝对路径。

```json
{
  "directory": "D:/releases/lanqiao/v1/public",
  "manifest": "D:/releases/lanqiao/v1/manifest.json"
}
```

`frontend/scripts/package-showcase.py` 自动加载 `shared-lanqiao.py`。未登记时跳过，登记并校验通过后将清单写入 `release-manifest.json` 的 `lanqiao` 字段。后续摄影发布仍会使用这份登记，请保留对应版本的产物和清单。

## 必需文件

- `lanqiao/index.html` 和 `lanqiao/fonts/study-sans.ttf`。
- `lanqiao/assets/` 下各一个 `index-<标识>.js` 和 `index-<标识>.css`。标识只能包含英文字母、数字、下划线和连字符。
- `cloud-functions/lanqiao/api/` 下的 `index.py`、`app.py`、`hosted_lanqiao.py`、`bundled_content.py`、`practice_records.py` 和 `study_plan.py`。

云函数目录还可包含 `ai_tutor.py`。若包含该文件，打包脚本将 EdgeOne Python 云函数的 `maxDuration` 设为 120 秒。

## 会阻止发布的情况

登记或清单无法读取、挂载路径错误、文件增减、摘要不符、符号链接、路径越界或与已有条目冲突都会使打包失败。已有蓝桥响应头、无法识别的摄影 Service Worker 或无法安全扩展的中间件也会阻止合并。若已登记便利店，蓝桥会在其重定向规则上追加自己的路径。

在 `web/` 下运行独立测试。

```bash
python frontend/tests/test_shared_lanqiao.py
```
