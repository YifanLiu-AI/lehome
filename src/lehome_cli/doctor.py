from __future__ import annotations

import hashlib
from importlib import metadata
from pathlib import Path
from typing import Mapping, Optional, Tuple, List

from . import __version__
from .commands import COMMANDS, build_env, resolve_script_path
from .runtime import (
    bundle_root,
    data_root_from_env,
    ensure_runtime,
    find_work_repo,
    packaged_manifest,
    runtime_current_dir,
    runtime_is_current,
    sha256_path,
)


def package_version() -> str:
    try:
        return metadata.version("lehome")
    except metadata.PackageNotFoundError:
        return __version__


def _source_truth_status(
    env: Mapping[str, str], manifest: dict
) -> Tuple[Path, str, List[str]]:
    source_root = Path(
        env.get("LEHOME_CLI_SOURCE", "/root/data/lehome_cli")
    ).expanduser()
    if not source_root.exists():
        return source_root, "unavailable", []

    mismatches: list[str] = []
    for entry in manifest.get("files", []):
        source_path = source_root / entry["source_relpath"]
        if not source_path.is_file():
            mismatches.append(f"missing:{entry['source_relpath']}")
            continue
        if sha256_path(source_path) != entry["sha256"]:
            mismatches.append(entry["source_relpath"])

    return source_root, ("ok" if not mismatches else "mismatch"), mismatches


def format_version_report() -> str:
    manifest = packaged_manifest()
    lines = [
        f"package_version: {package_version()}",
        f"bundle_version: {manifest.get('bundle_version', 'unknown')}",
        f"imported_at: {manifest.get('imported_at', 'unknown')}",
    ]
    return "\n".join(lines)


def format_doctor_report() -> str:
    env = build_env()
    manifest = packaged_manifest()
    runtime_dir = ensure_runtime(env)
    work_repo = find_work_repo(env)
    source_root, source_status, mismatches = _source_truth_status(env, manifest)

    lines = [
        "LeHome CLI Doctor",
        f"package_version: {package_version()}",
        f"bundle_version: {manifest.get('bundle_version', 'unknown')}",
        f"imported_at: {manifest.get('imported_at', 'unknown')}",
        f"data_root: {data_root_from_env(env)}",
        f"runtime_dir: {runtime_dir}",
        f"runtime_current: {'yes' if runtime_is_current(env) else 'no'}",
        f"work_repo: {work_repo if work_repo else '<missing>'}",
        f"source_root: {source_root}",
        f"source_sync: {source_status}",
    ]

    if mismatches:
        lines.append("source_mismatches:")
        for item in mismatches:
            lines.append(f"  - {item}")

    lines.append("command_targets:")
    for name in COMMANDS:
        lines.append(f"  - {name}: {resolve_script_path(name, runtime_dir)}")

    return "\n".join(lines)


def format_status() -> tuple[str, int]:
    """Describe the installed files and competition checkout without writing anything."""
    manifest = packaged_manifest()
    bundled = bundle_root()
    bad = []
    entries = manifest["files"]
    for entry in entries:
        name = entry["bundle_relpath"]
        item = bundled.joinpath(*name.split("/"))
        if (
            not item.is_file()
            or hashlib.sha256(item.read_bytes()).hexdigest() != entry["sha256"]
        ):
            bad.append(name)
    count = len(entries)
    lines = [
        f"LeHome CLI {package_version()}",
        f"脚本检查  {count - len(bad)}/{count} 个文件与清单一致",
    ]
    if bad:
        lines.append("请重新安装工具，以下脚本缺失或已改变  " + ", ".join(bad))
    work = find_work_repo()
    if work is None:
        lines.extend(
            [
                "比赛目录  还没找到 lehome-challenge",
                "下一步    进入比赛仓库根目录，再运行 lehome status。",
            ]
        )
    else:
        lines.append(f"比赛目录  {work}")
        recipes = [
            name
            for name in ("act", "dp", "smolvla")
            if (work / "configs" / f"train_{name}.yaml").is_file()
        ]
        lines.append("训练配置  " + (", ".join(recipes) or "未找到内置配置"))
        if (work / "robotrace" / "trace_plan.py").is_file():
            lines.append(
                "下一步    在比赛目录中进入 robotrace，运行 uv run --locked python trace_plan.py check。"
            )
        else:
            lines.append("下一步    打开比赛仓库中的 README.md 查看训练说明。")
    return "\n".join(lines), int(bool(bad))
