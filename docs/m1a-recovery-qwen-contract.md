# M1-A 第二批后端契约

前端设置页只需调用本地 API，不把备份恢复入口加入主导航。所有路径是本机绝对路径，恢复前先调用预演。

## 备份与恢复

`POST /api/recovery/backups`

```json
{"destination":"C:/Backups/photo-2026-12-21","include_thumbnails":true}
```

返回 `manifest`、文件数量和 `valid: true`。备份是单文件夹包，包含 `manifest.json`、`data/library.db`、可选 `data/settings.json` 和 `thumbnails/`。原片只有数据库中的路径引用，DPAPI 文件永远不会进入包。

`POST /api/recovery/backups/validate`

请求使用 `{"package":"C:/Backups/photo-2026-12-21"}`。返回文件清单校验、SQLite 完整性校验和 manifest。

`POST /api/recovery/restore/preview`

```json
{"package":"C:/Backups/photo-2026-12-21","target_data_dir":"D:/PhotoCollection/data",
 "path_map":{"C:/Pictures":"D:/Pictures"}}
```

只在临时数据库上执行路径重写，返回 `path_rewrites`，不会改变图库、原片或配置。

`POST /api/recovery/restore`

请求同预演。恢复会拒绝仍有导入、扫描或其它活动后台任务的情况。服务先校验包并在 `data/backups/recovery-rollback-<时间>-<随机>` 保留数据库、`settings.json` 和缩略图的持久回滚快照，再通过同卷临时文件加 `os.replace` 原子替换数据库。失败时完整恢复这三类内容并抛出错误，成功后仍保留 `rollback_path` 供用户查找。缩略图按包内容合并复制，外部原片不复制、不删除、不覆盖。

路径重写仅作用于数据库 `photos.file_path`、`photos.removed_original_path` 和 `photos.source_directory` 三列。`media_assets`、`collage_outputs`、`lut_folders`、`settings.json` 以及其它表不会重写。`path_map` 的源和目标必须是非空绝对路径，嵌套映射按最长源前缀优先。

## Qwen 账本

`GET /api/qwen/ledger?since=ISO8601&until=ISO8601&limit=200` 返回最近 12 个月的逐调用明细。明细包含 `called_at`、`request_id`、`model`、`usage`、`estimated_cost`、`cost_evidence`、`payload_sha256`、状态和供应商标识。

`GET /api/qwen/ledger/monthly` 返回永久月汇总，包含调用数、成功/失败/未知数、按模型计数、累计用量、估算费用、已知费用调用数、未知费用调用数和明确零费用调用数。供应商没有费用字段时，估算费用保持空值，`cost_evidence` 记录证据缺失原因，不自行猜测价格。同一 `request_id` 重复写入保持幂等。

## 源健康

`GET /api/library/scan` 的每个 `sources[]` 项新增 `health_counts`，状态为 `healthy`、`missing`、`changed`、`unreadable`。扫描只读检查、计算哈希并登记状态，不修改原片。
