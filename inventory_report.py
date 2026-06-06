# -*- coding: utf-8 -*-
"""
V2.0 inventory 报告生成模块

功能:
  - 基于扫描结果生成 Markdown inventory 报告
  - 按格式、项目、文档类型分组统计
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Dict


def generate_inventory_report(output_root: Path) -> str:
    """生成 inventory Markdown 报告"""
    report_dir = output_root / "reports"
    scan_path = report_dir / "file_scan_result.json"

    if not scan_path.exists():
        print("  [WARN] 未找到扫描结果，跳过 inventory 报告")
        return ""

    with open(scan_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    stats = data.get("stats", {})
    files = data.get("files", [])
    groups = data.get("groups", {})

    lines = ["# V2.0 原始资料 Inventory 报告\n\n"]
    lines.append(f"**扫描目录**: {data.get('scan_root', 'N/A')}\n\n")
    lines.append(f"**生成时间**: 自动生成\n\n")
    lines.append("---\n\n")
    lines.append("## 总体统计\n\n")
    lines.append(f"- **文件总数**: {stats.get('total_files', 0)}\n")
    lines.append(f"- **工程项目数**: {len(groups)}\n")

    lines.append("\n## 按文件格式统计\n\n")
    lines.append("| 格式 | 数量 | 占比 |\n|------|------|------|\n")
    total = stats.get("total_files", 1)
    for fmt, count in sorted(stats.get("by_format", {}).items(), key=lambda x: -x[1]):
        pct = round(count / total * 100, 1)
        lines.append(f"| {fmt} | {count} | {pct}% |\n")

    lines.append("\n## 按文档类型统计\n\n")
    lines.append("| 文档类型 | 数量 |\n|------|------|\n")
    for dtype, count in sorted(stats.get("by_doc_type", {}).items(), key=lambda x: -x[1]):
        lines.append(f"| {dtype} | {count} |\n")

    lines.append("\n## 按工程项目统计\n\n")
    lines.append("| 工程项目 | 文件数 | 格式 |\n|------|------|------|\n")
    for proj, info in sorted(stats.get("by_project", {}).items(), key=lambda x: -x[1]["count"]):
        fmts = ", ".join(info.get("formats", []))
        lines.append(f"| {proj} | {info['count']} | {fmts} |\n")

    lines.append("\n## 文件清单（按项目分组）\n\n")
    for proj, proj_files in sorted(groups.items(), key=lambda x: -len(x[1])):
        lines.append(f"### {proj} ({len(proj_files)} 个文件)\n\n")
        for f in proj_files:
            size = f.get("file_size_kb", 0)
            fmt = f.get("format", "")
            doc_type = f.get("doc_type", "")
            ocr = " [OCR待处理]" if fmt == "PDF" else ""
            lines.append(f"- `{f['filename']}` ({fmt}, {size}KB, {doc_type}){ocr}\n")
        lines.append("\n")

    report_path = report_dir / "raw_file_inventory.md"
    report_path.write_text("".join(lines), encoding="utf-8")
    print(f"  Inventory 报告: {report_path}")
    return str(report_path)
