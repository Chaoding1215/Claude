#!/usr/bin/env python3
"""Overwrite-style context snapshot manager for zero-noise session handoff.

Maintains a single live state file (.agents/snapshot_state.json) and renders a
compact, overwrite-only Markdown snapshot (.agents/CONTEXT_SNAPSHOT.md) that any
new Antigravity conversation can read on Turn 1 to restore Drive anchors, active
task state, and settled decisions without historical log noise.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
STATE_PATH = REPO_ROOT / ".agents" / "snapshot_state.json"
SNAPSHOT_PATH = REPO_ROOT / ".agents" / "CONTEXT_SNAPSHOT.md"

DEFAULT_STATE: dict[str, Any] = {
    "drive_workspace": {
        "root_name": "PPT_Pipeline_Workspace",
        "root_id": "102RCvn-aJEofeWIZU_aqT6KHpNB21-vy",
        "root_url": "https://drive.google.com/drive/folders/102RCvn-aJEofeWIZU_aqT6KHpNB21-vy",
        "zones": {
            "01_原始输入区": "14nhWh1UFS6c6aYPofDLyfIr4tQjUIDJy",
            "02_中间加工区": "14hGBD0ppTxrzJzQn_iKTCbTGZXupTUGB",
            "03_成品优化区": "1W5rFfStbwTBc1Cu29eyM7sc23rtXzY-6",
        },
        "reference_folders": {
            "胶片专项": "1tneXZlt8snqZlK5OfGkhMyBHBtLuZwgv",
        },
    },
    "active_work": {
        "task": "待命：等待用户向 01_原始输入区 上传原始资料或发起新 PPT 任务",
        "stage": "ready",
        "next_action": "检查 01_原始输入区 新文件或按用户需求选择 Brand / Style / Layout 组合启动 ppt-master / cyber-ppt",
        "blockers": "无",
    },
    "settled_decisions": [
        "活跃开发分支为 `antigravity-ppt-pipeline`（旧 `custom-ppt-master-clean` 与 `env-setup` 分支已删除）",
        "`ppt-master` 已升级至 `v6.11.0`；保留官方 `huawei` Brand、3 套业务 Layout（`blm_strategy` / `omea_b2b_summit` / `financial_briefing_dense`）、`blueprint-preview` 与 `ppt-master-evidence.md`",
        "已显式放弃旧版 5a（`_check_page_layouts_resolve` patch）与 5b（`verify_template_fidelity.py`），不再引入上游核心校验器补丁",
        "华为品牌字体统一使用 CSS 栈 `Arial, \"Microsoft YaHei\", sans-serif`（由 `svg_to_pptx.py` 自动写 `<a:latin>` + `<a:ea>`），禁止手动拆 `<tspan>`",
        "`cyber-ppt` 在 Linux/Antigravity 环境下使用 `PptxGenJS` + `export_ppt_render.sh`（LibreOffice + pdftoppm）+ `merge_verified_pages.py`（无损 OOXML 合并）",
    ],
    "drive_inventory": {},
}


def _run(cmd: list[str], cwd: Path | None = None) -> tuple[int, str, str]:
    try:
        proc = subprocess.run(
            cmd,
            cwd=str(cwd) if cwd else None,
            capture_output=True,
            text=True,
            timeout=20,
        )
        return proc.returncode, proc.stdout.strip(), proc.stderr.strip()
    except Exception as exc:
        return 1, "", str(exc)


def _git_info() -> dict[str, str]:
    _, branch, _ = _run(["git", "rev-parse", "--abbrev-ref", "HEAD"], cwd=REPO_ROOT)
    _, sha, _ = _run(["git", "rev-parse", "--short", "HEAD"], cwd=REPO_ROOT)
    _, status, _ = _run(["git", "status", "--porcelain"], cwd=REPO_ROOT)
    dirty_count = len([line for line in status.splitlines() if line.strip()])
    return {
        "branch": branch or "unknown",
        "head": sha or "unknown",
        "dirty_files": str(dirty_count),
    }


def _ppt_master_version() -> str:
    skill_md = REPO_ROOT / ".agents" / "skills" / "ppt-master" / "SKILL.md"
    if not skill_md.is_file():
        return "missing"
    text = skill_md.read_text(encoding="utf-8", errors="ignore")
    m = re.search(r'^\s*version:\s*"?([^"\n]+)"?', text, re.MULTILINE)
    return m.group(1).strip() if m else "unknown"


def _list_skills() -> list[str]:
    skills_dir = REPO_ROOT / ".agents" / "skills"
    if not skills_dir.is_dir():
        return []
    return sorted(
        p.name for p in skills_dir.iterdir()
        if p.is_dir() and (p / "SKILL.md").is_file()
    )


def _sync_drive_inventory(state: dict[str, Any]) -> dict[str, list[dict[str, str]]]:
    zones: dict[str, str] = state["drive_workspace"]["zones"]
    inventory: dict[str, list[dict[str, str]]] = {}
    rc, _, _ = _run(["gdrive", "auth", "status"])
    if rc != 0:
        return {"_error": [{"name": "gdrive not authenticated", "id": ""}]}
    for zone_name, folder_id in zones.items():
        rc, out, _ = _run(["gdrive", "readonly", "ls", folder_id, "--max", "30", "--json"])
        if rc != 0:
            inventory[zone_name] = [{"name": "(查询失败)", "id": folder_id}]
            continue
        try:
            items = json.loads(out) if out else []
        except json.JSONDecodeError:
            items = []
        inventory[zone_name] = [
            {
                "name": str(item.get("name", "")),
                "id": str(item.get("id", "")),
                "mimeType": str(item.get("mimeType", "")),
                "modifiedTime": str(item.get("modifiedTime", ""))[:19].replace("T", " "),
            }
            for item in items
        ]
    return inventory


def _upload_snapshot_to_drive(state: dict[str, Any]) -> str:
    mid_folder_id = state["drive_workspace"]["zones"]["02_中间加工区"]
    rc, out, err = _run(["gdrive", "readonly", "ls", mid_folder_id, "--max", "50", "--json"])
    if rc != 0:
        return f"failed to list 02_中间加工区: {err}"
    existing_id = None
    try:
        items = json.loads(out) if out else []
        for item in items:
            if item.get("name") == "CONTEXT_SNAPSHOT.md":
                existing_id = item.get("id")
                break
    except json.JSONDecodeError:
        pass

    if existing_id:
        rc, out, err = _run(["gdrive", "mutate", "update", existing_id, str(SNAPSHOT_PATH)])
        if rc == 0:
            return f"updated in-place ({existing_id})"
        return f"update failed: {err or out}"
    rc, out, err = _run(["gdrive", "mutate", "upload", str(SNAPSHOT_PATH), "--parent", mid_folder_id])
    if rc == 0:
        return f"uploaded ({out})"
    return f"upload failed: {err or out}"


def _load_state() -> dict[str, Any]:
    if STATE_PATH.is_file():
        return json.loads(STATE_PATH.read_text(encoding="utf-8"))
    return json.loads(json.dumps(DEFAULT_STATE))


def _atomic_write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(content, encoding="utf-8")
    os.replace(tmp, path)


def _render_snapshot(state: dict[str, Any]) -> str:
    now_utc = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    git = _git_info()
    skills = ", ".join(f"`{s}`" for s in _list_skills())
    ppt_ver = _ppt_master_version()
    drive = state["drive_workspace"]
    work = state["active_work"]
    decisions = state.get("settled_decisions", [])
    inventory = state.get("drive_inventory", {})

    zone_rows = []
    for zname, zid in drive["zones"].items():
        files = inventory.get(zname)
        if files is None:
            summary = "_未同步（运行 `--sync-drive` 刷新）_"
        elif not files:
            summary = "空"
        else:
            names = [f"`{f['name']}`" for f in files[:6]]
            extra = f" 等共 {len(files)} 项" if len(files) > 6 else f"（{len(files)} 项）"
            summary = ", ".join(names) + extra
        zone_rows.append(f"| `{zname}` | `{zid}` | {summary} |")

    ref_rows = [
        f"- `{name}`: `{fid}`"
        for name, fid in drive.get("reference_folders", {}).items()
    ]
    decision_lines = "\n".join(f"- {d}" for d in decisions) if decisions else "- 无"

    return (
        "# Context Snapshot (Overwrite-Only Live State)\n\n"
        "> **单点真相 · 覆写式快照**：仅保留当前有效状态，禁止追加历史流水账。"
        "新对话首轮读完本文件即可零噪音接续。\n\n"
        "## 1. Runtime & Repo Anchor\n\n"
        "| Field | Value |\n"
        "|---|---|\n"
        f"| Snapshot Updated | `{now_utc}` |\n"
        f"| Branch / HEAD | `{git['branch']}` @ `{git['head']}` |\n"
        f"| Bundled Skills | {skills} (`ppt-master` **v{ppt_ver}**) |\n"
        "| Custom Assets | Brand: `huawei` · Layouts: `blm_strategy`, `omea_b2b_summit`, `financial_briefing_dense` · Stage: `blueprint-preview` · Doc: `docs/agents/ppt-master-evidence.md` |\n"
        "| Fast Env Rebuild | `bash .agents/setup.sh --verify`（新云环境由 `.agents/environment.json` 自动触发） |\n\n"
        "## 2. Google Drive Workspace\n\n"
        f"- **项目根目录**：`{drive['root_name']}` (`{drive['root_id']}`) — {drive['root_url']}\n\n"
        "| 分区 | Folder ID | 当前内容 |\n"
        "|---|---|---|\n"
        + "\n".join(zone_rows)
        + "\n\n"
        + ("**参考目录**：\n" + "\n".join(ref_rows) + "\n\n" if ref_rows else "")
        + "## 3. Active Task & Handoff\n\n"
        f"- **当前任务**：{work.get('task', '无')}\n"
        f"- **当前阶段**：`{work.get('stage', 'ready')}`\n"
        f"- **下一步动作**：{work.get('next_action', '无')}\n"
        f"- **阻塞项**：{work.get('blockers', '无')}\n\n"
        "## 4. Settled Decisions (Do Not Re-Ask)\n\n"
        + decision_lines
        + "\n\n"
        "## 5. Refresh Command\n\n"
        "```bash\n"
        'python3 .agents/snapshot.py update --task "<当前任务>" --stage "<阶段>" --next "<下一步>" --sync-drive --upload-drive\n'
        "```\n"
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="Overwrite-style context snapshot manager")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_upd = sub.add_parser("update", help="Overwrite snapshot_state.json and CONTEXT_SNAPSHOT.md in place")
    p_upd.add_argument("--task", help="Current active task summary")
    p_upd.add_argument("--stage", help="Current stage token (e.g. ready, intake, strategist, blueprint, execute, polish)")
    p_upd.add_argument("--next", dest="next_action", help="Concrete next action for the next turn/session")
    p_upd.add_argument("--blocker", help="Current blocker, or '无'")
    p_upd.add_argument("--decision", action="append", default=[], help="Add a settled decision (deduplicated)")
    p_upd.add_argument("--clear-decisions", action="store_true", help="Reset settled decisions before adding")
    p_upd.add_argument("--sync-drive", action="store_true", help="Refresh live file listings from the 3 Drive zones")
    p_upd.add_argument("--upload-drive", action="store_true", help="Mirror CONTEXT_SNAPSHOT.md in-place to 02_中间加工区")

    sub.add_parser("show", help="Print current CONTEXT_SNAPSHOT.md")
    sub.add_parser("check", help="Quickly verify snapshot, repo, and Drive readiness")

    args = parser.parse_args()

    if args.cmd == "show":
        if not SNAPSHOT_PATH.is_file():
            print("Snapshot not found. Run: python3 .agents/snapshot.py update", file=sys.stderr)
            return 1
        print(SNAPSHOT_PATH.read_text(encoding="utf-8"), end="")
        return 0

    if args.cmd == "check":
        git = _git_info()
        rc_gd, _, _ = _run(["gdrive", "auth", "status"])
        snap_ok = SNAPSHOT_PATH.is_file() and STATE_PATH.is_file()
        print(
            f"[CHECK] snapshot={'ok' if snap_ok else 'missing'} | "
            f"branch={git['branch']}@{git['head']} | "
            f"ppt-master=v{_ppt_master_version()} | "
            f"gdrive={'logged_in' if rc_gd == 0 else 'not_logged_in'}"
        )
        return 0 if snap_ok else 1

    # update (strict overwrite)
    state = _load_state()
    if args.task is not None:
        state["active_work"]["task"] = args.task
    if args.stage is not None:
        state["active_work"]["stage"] = args.stage
    if args.next_action is not None:
        state["active_work"]["next_action"] = args.next_action
    if args.blocker is not None:
        state["active_work"]["blockers"] = args.blocker
    if args.clear_decisions:
        state["settled_decisions"] = []
    for d in args.decision:
        if d not in state["settled_decisions"]:
            state["settled_decisions"].append(d)
    if args.sync_drive:
        state["drive_inventory"] = _sync_drive_inventory(state)

    _atomic_write(STATE_PATH, json.dumps(state, ensure_ascii=False, indent=2) + "\n")
    _atomic_write(SNAPSHOT_PATH, _render_snapshot(state))
    print(f"[SNAPSHOT] Overwrote {SNAPSHOT_PATH.relative_to(REPO_ROOT)}")

    if args.upload_drive:
        res = _upload_snapshot_to_drive(state)
        print(f"[DRIVE] 02_中间加工区/CONTEXT_SNAPSHOT.md -> {res}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
