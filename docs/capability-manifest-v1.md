# capability manifest v1 与 T0-4 路径基线

状态为 M0 修正契约，尚未接入生产运行时。D0=A 表示浏览器是轻量本地工作台，R4 表示 DPAPI 凭据默认不进备份包。

## 可执行校验

```powershell
python scripts/validate_manifests.py examples/capability-desktop.json --kind capability
python scripts/validate_manifests.py examples/capability-browser.json --kind capability
python scripts/validate_manifests.py examples/capability-showcase.json --kind capability
python scripts/validate_manifests.py examples/backup-desktop.json --kind backup
python scripts/validate_manifests.py examples/backup-browser.json --kind backup
python scripts/check_shared_ui_baseline.py
```

失败夹具必须非零：`capability-unknown-status.json`、`capability-missing-alternative.json`、`backup-missing-common-field.json`、`backup-dpapi-included.json`。校验器不访问网络、照片、图库或密钥。

## 路径基线（16 条）

| 规划引用 | 当前真实路径 | 两端路径存在 | M0 处理 |
| --- | --- | --- | --- |
| Start | `frontend/src/browser/Start.tsx` | `frontend/src/browser/Start.tsx` / `web/frontend/src/browser/Start.tsx` | 已核对真实路径 |
| DemoExperience | `frontend/src/browser/DemoExperience.tsx` | `frontend/src/browser/DemoExperience.tsx` / `web/frontend/src/browser/DemoExperience.tsx` | 已核对真实路径 |
| PublishPortfolio | `frontend/src/browser/PublishPortfolio.tsx` | `frontend/src/browser/PublishPortfolio.tsx` / `web/frontend/src/browser/PublishPortfolio.tsx` | 已核对真实路径 |
| PublicSite | `frontend/src/browser/PublicSite.tsx` | `frontend/src/browser/PublicSite.tsx` / `web/frontend/src/browser/PublicSite.tsx` | 已核对真实路径 |
| ToolsPage | `frontend/src/browser/ToolsPage.tsx` | `frontend/src/browser/ToolsPage.tsx` / `web/frontend/src/browser/ToolsPage.tsx` | 已核对真实路径 |
| WorkspaceNavigation | `frontend/src/workspace/WorkspaceNavigation.tsx` | `frontend/src/workspace/WorkspaceNavigation.tsx` / `web/frontend/src/workspace/WorkspaceNavigation.tsx` | 已核对真实路径 |
| PageTransition | `frontend/src/workspace/PageTransition.tsx` | `frontend/src/workspace/PageTransition.tsx` / `web/frontend/src/workspace/PageTransition.tsx` | 已核对真实路径 |
| PhotoInformation | `frontend/src/workspace/PhotoInformation.tsx` | `frontend/src/workspace/PhotoInformation.tsx` / `web/frontend/src/workspace/PhotoInformation.tsx` | 已核对真实路径 |
| viewer.css | `frontend/src/workspace/viewer.css` | `frontend/src/workspace/viewer.css` / `web/frontend/src/workspace/viewer.css` | 已核对真实路径 |
| editor-workspace.css | `frontend/src/workspace/editor-workspace.css` | `frontend/src/workspace/editor-workspace.css` / `web/frontend/src/workspace/editor-workspace.css` | 已核对真实路径 |
| workspace.css | `frontend/src/workspace/workspace.css` | `frontend/src/workspace/workspace.css` / `web/frontend/src/workspace/workspace.css` | 已核对真实路径 |
| WindowsDownload | `web/frontend/src/browser/WindowsDownload.tsx` | `web/frontend/src/browser/WindowsDownload.tsx` / `web/frontend/src/browser/WindowsDownload.tsx` | 已核对真实路径 |
| TaskRecovery | `frontend/src/core/task-recovery.ts` | `frontend/src/core/task-recovery.ts` / `web/frontend/src/core/task-recovery.ts` | 已核对真实路径 |
| launcher.py | `desktop/launcher.py` | `desktop/launcher.py` / `desktop/launcher.py` | 已核对真实路径 |
| build-installer.ps1 | `build-installer.ps1` | `build-installer.ps1` / `build-installer.ps1` | 已核对真实路径 |
| check-release-truth | `scripts/check_release_truth.py` | `scripts/check_release_truth.py` / `scripts/check_release_truth.py` | 已核对真实路径 |

## capability manifest v1 结构

每个能力同时提供 `status`、`reason_code`、双语 `message`、`desktop_alternative` 和双语 `in_browser_alternative`。status 只能是 `available`、`degraded`、`unavailable`。顶层 `version` 与 `items` 是现有运行时兼容映射，`items.<id>.status` 必须与 `features.<id>.status` 相同。

```json
{
  "schema_version": 1,
  "version": 1,
  "runtime": "browser",
  "storage_mode": "directory-handle-json",
  "backend_mode": "in-browser",
  "import_formats": ["jpeg", "png"],
  "export_formats": ["png", "jpg"],
  "features": {
    "faces": {
      "status": "unavailable",
      "reason_code": "runtime_unsupported",
      "message": {"zh": "需要 Windows 桌面版的人物模型。", "en": "Requires the Windows desktop face model."},
      "desktop_alternative": "faces",
      "in_browser_alternative": {"zh": "使用标签和手动人物分组。", "en": "Use tags and manual people groups."}
    }
  },
  "items": {"faces": {"status": "unavailable", "reason_code": "runtime_unsupported"}}
}
```

## backup manifest 统一契约

共有字段固定为 `schema_version`、`runtime`、`app_version`、`created_at`、`included_categories`、`excluded_categories`、`external_originals_policy`。`external_originals_policy` 固定为 `reference-only-not-copied`，原片只记录引用，不复制。

桌面还必须有 `db_engine: sqlite`、与目录映射一致的 `managed_dirs`、`dpapi_excluded: true`。浏览器还必须有 `db_engine: library-json`、`directory_handles_excluded: true`、`storage_permissions` 列表。两种格式不互相恢复，恢复时分别重新授权目录或重新配置 DPAPI 凭据。文档、`examples/backup-*.json`、校验器和失败夹具共用这组字段。

### 动态目录清单契约

备份实现不得只依赖手写短名单：每次备份前从实际 `DATA` 目录扫描，并按以下四类写入 `directory_contract`。缺漏任一类必选项时 `validate_manifests.py` 失败；实现发现未知目录应报错/显式归类，不得静默漏备。

| 分类 | 桌面（DATA 下） | 浏览器（library 根下） | 处理 |
| --- | --- | --- | --- |
| `required` 必须备份 | `library.db`、`imports/`、`watermark_previews/`、`artworks/`、`export-records/`、`exports/`、`ai-studio/`、`removed-records/`、`documents/`（含 edits/collages/collage-outputs）、`assets/`、`masks/` | `library.json`、`photos/`、`drafts/`、`works/`、`exports/`、`documents/`、`assets/`、`masks/` | 快照与哈希校验；缺失为空则跳过，不伪造空文件 |
| `rebuildable` 可重建 | `thumbnails/`、`previews/`、`cache/` | `thumbnails/`、`previews/`、`cache/` | 默认排除，恢复后重建 |
| `excluded` 明确排除 | `recycle/`、`qwen-art-key.dpapi` | `recycle/` | 不入包；DPAPI 默认排除，恢复后重填 |
| `external` 外部依赖 | 外部原片引用、用户自定义导出目录 | 外部原片引用、用户自定义导出目录、目录句柄 | 只记录引用/预检，不复制、不保存句柄 |

校验器同时约束 `unavailable` 能力文案不得声称“支持”或 “is/are available”，并保持 `features` 与兼容 `items` 状态一致。

M0 只冻结字段和语义，不改 `POST /api/backup`，不新增数据库表。恢复应写入新空目录，失败清理临时目录，旧库和原片保持不动。
