# Context Snapshot (Overwrite-Only Live State)

> **单点真相 · 覆写式快照**：仅保留当前有效状态，禁止追加历史流水账。新对话首轮读完本文件即可零噪音接续。

## 1. Runtime & Repo Anchor

| Field | Value |
|---|---|
| Snapshot Updated | `2026-12-09 13:30 UTC` |
| Branch / HEAD | `antigravity-ppt-pipeline` @ `5e36488` |
| Bundled Skills | `cyber-ppt`, `distill-slide-style`, `ppt-master` (`ppt-master` **v6.11.0**) |
| Custom Assets | Brand: `huawei` · Layouts: `blm_strategy`, `omea_b2b_summit`, `financial_briefing_dense` · Stage: `blueprint-preview` · Doc: `docs/agents/ppt-master-evidence.md` |
| Fast Env Rebuild | `bash setup.sh --verify`（新云环境由 `.agents/environment.json` 自动触发） |

## 2. Google Drive Workspace

- **项目根目录**：`PPT_Pipeline_Workspace` (`102RCvn-aJEofeWIZU_aqT6KHpNB21-vy`) — https://drive.google.com/drive/folders/102RCvn-aJEofeWIZU_aqT6KHpNB21-vy

| 分区 | Folder ID | 当前内容 |
|---|---|---|
| `01_原始输入区` | `14nhWh1UFS6c6aYPofDLyfIr4tQjUIDJy` | `Orange集团全板块云洞察`, `Orange集团全板块云洞察.pdf`（2 项） |
| `02_中间加工区` | `14hGBD0ppTxrzJzQn_iKTCbTGZXupTUGB` | 空 |
| `03_成品优化区` | `1W5rFfStbwTBc1Cu29eyM7sc23rtXzY-6` | 空 |

**参考目录**：
- `胶片专项`: `1tneXZlt8snqZlK5OfGkhMyBHBtLuZwgv`

## 3. Active Task & Handoff

- **当前任务**：环境幂等重建与覆写式快照就绪；已检测到 01_原始输入区 新资料（Orange集团全板块云洞察 / PDF）
- **当前阶段**：`intake_ready`
- **下一步动作**：新对话中可直接从 01_原始输入区 拉取 Orange集团全板块云洞察.pdf，按需组合 huawei + mbb-consulting + blm_strategy/financial_briefing_dense 启动 PPT 管线
- **阻塞项**：无

## 4. Settled Decisions (Do Not Re-Ask)

- 活跃开发分支为 `antigravity-ppt-pipeline`（旧 `custom-ppt-master-clean` 与 `env-setup` 分支已删除）
- `ppt-master` 已升级至 `v6.11.0`；保留官方 `huawei` Brand、3 套业务 Layout（`blm_strategy` / `omea_b2b_summit` / `financial_briefing_dense`）、`blueprint-preview` 与 `ppt-master-evidence.md`
- 已显式放弃旧版 5a（`_check_page_layouts_resolve` patch）与 5b（`verify_template_fidelity.py`），不再引入上游核心校验器补丁
- 华为品牌字体统一使用 CSS 栈 `Arial, "Microsoft YaHei", sans-serif`（由 `svg_to_pptx.py` 自动写 `<a:latin>` + `<a:ea>`），禁止手动拆 `<tspan>`
- `cyber-ppt` 在 Linux/Antigravity 环境下使用 `PptxGenJS` + `export_ppt_render.sh`（LibreOffice + pdftoppm）+ `merge_verified_pages.py`（无损 OOXML 合并）
- Google Drive `PPT_Pipeline_Workspace` 全部三个分区（`01_原始输入区`、`02_中间加工区`、`03_成品优化区`）仅存放内容文档与业务产物，不放置任何脚本或快照文件（脚本与快照仅保留在仓库根目录）

## 5. Refresh Command

```bash
python3 snapshot.py update --task "<当前任务>" --stage "<阶段>" --next "<下一步>" --sync-drive
```
