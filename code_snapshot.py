# -*- coding: utf-8 -*-
"""
V2.0 代码快照模块

功能:
  - 记录本次运行所使用的核心代码文件副本
  - 便于事后追溯和复现
"""
from __future__ import annotations

import shutil
from pathlib import Path
from datetime import datetime


SNAPSHOT_FILES = [
    "modules/pipejacking/priority_engine.py",
    "modules/pipejacking/rule_triple_extractor.py",
    "modules/pipejacking/exporters.py",
    "modules/pipejacking/knowledge_unit_splitter.py",
    "modules/pipejacking/pipejacking_pipeline.py",
    "modules/knowledge_graph_builder.py",
    "main.py",
    "pipejacking_main.py",
]


def snapshot_code(output_root: Path) -> None:
    """复制核心代码到 code_snapshot 目录"""
    snapshot_dir = output_root / "code_snapshot"
    snapshot_dir.mkdir(parents=True, exist_ok=True)

    project_root = output_root.parent

    manifest = []
    for rel_path in SNAPSHOT_FILES:
        src = project_root / rel_path
        if src.exists():
            dst = snapshot_dir / rel_path
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
            manifest.append({
                "file": rel_path,
                "snapshot_at": datetime.now().isoformat(),
                "size_kb": round(src.stat().st_size / 1024, 1),
            })

    import json
    meta_path = snapshot_dir / "snapshot_manifest.json"
    meta_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"  代码快照已保存: {snapshot_dir}")
