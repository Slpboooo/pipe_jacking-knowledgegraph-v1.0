# -*- coding: utf-8 -*-
"""
V2.0 资料扫描与分类模块

功能:
  - 递归扫描输入目录下的所有文件
  - 按格式（pdf/word/excel/cad/txt/csv）分类
  - 按项目子文件夹识别顶管工程项目
  - 输出文件清单 JSON
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Dict, List

# 支持的文件格式
SUPPORTED_EXTENSIONS = {
    ".pdf": "PDF",
    ".doc": "Word",
    ".docx": "Word",
    ".xls": "Excel",
    ".xlsx": "Excel",
    ".dwg": "CAD",
    ".dxf": "CAD",
    ".txt": "TXT",
    ".csv": "CSV",
}

# 顶管工程资料关键词（用于识别单个项目）
PROJECT_KEYWORDS = [
    "专项施工方案", "施工方案", "设计方案", "监测方案",
    "技术标", "技术方案", "作业指导书",
    "穿越", "顶管", "顶进",
]


def infer_doc_type(filename: str, parent_dirs: List[str]) -> str:
    """根据文件名和路径推断文档类型"""
    fname_lower = filename.lower()
    parent_str = "/".join(parent_dirs).lower()

    # 按文件名关键词
    if "监测" in filename and ("方案" in filename or "报告" in filename):
        return "监测方案"
    if "施工" in filename and "方案" in filename:
        return "施工方案"
    if "设计" in filename and "方案" in filename:
        return "设计方案"
    if "地勘" in filename or "勘察" in filename:
        return "地勘报告"
    if "监测" in filename and "报告" in filename:
        return "监测报告"
    if "质量" in filename and "计划" in filename:
        return "质量计划"
    if "安全" in filename and ("方案" in filename or "计划" in filename):
        return "安全方案"
    if "监理" in filename:
        return "监理文件"
    if "竣工" in filename:
        return "竣工资料"
    if "清单" in filename or "预算" in filename:
        return "造价文件"
    if re.search(r"管节|顶管|中继间|工作井|接收井", filename):
        return "专项图纸"
    if "cad" in fname_lower or ".dwg" in fname_lower or ".dxf" in fname_lower:
        return "CAD图纸"
    return "一般资料"


def infer_project_name(file_path: Path, root_path: Path) -> str:
    """从路径中提取项目名称（顶管工程通常以子文件夹为项目单位）"""
    rel = file_path.relative_to(root_path)
    parts = rel.parts
    if len(parts) <= 1:
        return "未分类项目"
    # 找最近的包含项目关键词的父目录
    for part in reversed(parts[:-1]):
        if any(kw in part for kw in PROJECT_KEYWORDS):
            return part
    # 否则取第一个非叶目录
    for part in parts[:-1]:
        if part not in ["raw_materials", "data", "results"]:
            return part
    return "未分类项目"


def scan_directory(root_path: Path) -> List[Dict]:
    """递归扫描目录，返回所有文件记录"""
    files: List[Dict] = []

    for file_path in root_path.rglob("*"):
        if not file_path.is_file():
            continue

        ext = file_path.suffix.lower()
        if ext not in SUPPORTED_EXTENSIONS:
            continue

        parent_dirs = [p for p in file_path.parent.relative_to(root_path).parts]
        project_name = infer_project_name(file_path, root_path)
        doc_type = infer_doc_type(file_path.name, parent_dirs)

        file_record = {
            "relative_path": str(file_path.relative_to(root_path)),
            "absolute_path": str(file_path.resolve()),
            "filename": file_path.name,
            "extension": ext,
            "format": SUPPORTED_EXTENSIONS.get(ext, "Unknown"),
            "project_name": project_name,
            "doc_type": doc_type,
            "file_size_kb": round(file_path.stat().st_size / 1024, 1),
            "ocr_required": False,  # PDF 暂不自动判断，后续解析时补充
        }
        files.append(file_record)

    return files


def group_by_project(files: List[Dict]) -> Dict[str, List[Dict]]:
    """按项目分组"""
    groups: Dict[str, List[Dict]] = {}
    for f in files:
        proj = f["project_name"]
        groups.setdefault(proj, []).append(f)
    return groups


def scan_and_classify(input_path: Path, output_root: Path) -> Dict:
    """扫描入口函数"""
    raw_dir = output_root / "raw_materials"
    raw_dir.mkdir(parents=True, exist_ok=True)

    print(f"  扫描目录: {input_path}")

    # 如果输入目录不在 raw_materials 下，复制进去
    if input_path.resolve() != raw_dir.resolve():
        import shutil
        dest = raw_dir / input_path.name
        if dest.exists():
            shutil.rmtree(dest)
        print(f"  复制原始资料到: {dest}")
        shutil.copytree(input_path, dest)
        scan_root = dest
    else:
        scan_root = input_path

    # 扫描文件
    files = scan_directory(scan_root)
    print(f"  发现文件: {len(files)} 个")

    # 按项目分组
    groups = group_by_project(files)

    # 统计
    stats = {
        "total_files": len(files),
        "by_format": {},
        "by_project": {},
        "by_doc_type": {},
    }

    for f in files:
        stats["by_format"][f["format"]] = stats["by_format"].get(f["format"], 0) + 1
        stats["by_doc_type"][f["doc_type"]] = stats["by_doc_type"].get(f["doc_type"], 0) + 1

    for proj, proj_files in groups.items():
        stats["by_project"][proj] = {
            "count": len(proj_files),
            "formats": list(set(f["format"] for f in proj_files)),
        }

    # 保存扫描结果
    scan_result = {
        "scan_root": str(scan_root),
        "files": files,
        "groups": groups,
        "stats": stats,
    }

    report_dir = output_root / "reports"
    report_dir.mkdir(parents=True, exist_ok=True)

    scan_out = report_dir / "file_scan_result.json"
    with open(scan_out, "w", encoding="utf-8") as f:
        json.dump(scan_result, f, ensure_ascii=False, indent=2)
    print(f"  扫描结果: {scan_out}")

    return scan_result
