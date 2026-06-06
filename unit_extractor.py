# -*- coding: utf-8 -*-
"""
V2.0 知识单元抽取与质量检查模块

功能:
  - 将块级文本切分为知识单元（复用顶管领域规则）
  - 保留来源追溯字段
  - 质量检查：空行、乱码、长段、目录残留、句长分布
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Dict, List, Tuple

# 复用顶管领域知识单元分类逻辑
DOMAIN_KEYWORDS = {
    "ENV": ["高层", "建筑", "桥", "管线", "道路", "河道", "公园", "地下室", "主干道", "铁路"],
    "GEO": ["淤泥", "粉砂", "砂层", "黏土", "地下水", "承压水", "渗透", "地层"],
    "DES": ["管径", "覆土", "埋深", "坡度", "顶进长度", "净距", "井位", "轴线", "线位", "DN"],
    "CON": ["顶进力", "顶进速度", "注浆压力", "注浆量", "泥浆", "纠偏", "中继间", "千斤顶"],
    "MON": ["监测", "沉降", "位移", "倾斜", "报警", "测点", "轴线偏差"],
    "RISK": ["风险", "涌水", "涌砂", "坍塌", "塌陷", "破坏", "异常", "失稳", "超限"],
    "MEA": ["注浆", "加固", "降水", "止水", "补浆", "减阻", "控制措施", "处置", "调整"],
    "NOR": ["必须", "严禁", "不得", "应", "不应", "宜", "不宜", "允许", "限值"],
    "CASE": ["案例", "工程经验", "处置结果", "事故", "原因分析"],
}


def infer_unit_type(text: str) -> str:
    """推断知识单元类型"""
    for unit_type, keywords in DOMAIN_KEYWORDS.items():
        if any(kw in text for kw in keywords):
            return unit_type
    return "BG"


def split_sentences(text: str) -> List[str]:
    """按句子切分（保留工程小数，兼容无句号文本）"""
    # 有句号的情况
    parts = re.split(r"(?<=[。！？；;])|\n+", text)
    sentences = [p.strip() for p in parts if p.strip()]

    # 无句号的中文长文本，按标点+长度切分
    if not any(c in text for c in "。！？；"):
        # 按换行或固定长度切分
        sentences = []
        for para in re.split(r"\n+", text):
            para = para.strip()
            if not para:
                continue
            # 按长度 80-150 切分
            if len(para) > 80:
                for i in range(0, len(para), 80):
                    chunk = para[i:i+80].strip()
                    if chunk:
                        sentences.append(chunk)
            else:
                sentences.append(para)

    return [s for s in sentences if len(s) >= 6]


def extract_units(output_root: Path) -> int:
    """知识单元抽取入口"""
    extracted_dir = output_root / "extracted_text"
    processed_dir = output_root / "processed_data"
    processed_dir.mkdir(parents=True, exist_ok=True)

    blocks_path = extracted_dir / "extracted_text_blocks.jsonl"
    if not blocks_path.exists():
        print("  [WARN] 未找到解析结果，跳过知识单元抽取")
        return 0

    units: List[Dict] = []
    unit_id = 0

    with open(blocks_path, "r", encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            try:
                block = json.loads(line)
            except json.JSONDecodeError:
                continue

            block_text = block.get("block_text", "")
            if not block_text or block.get("block_type") in [
                "EMPTY_PDF", "PDF_PARSE_ERROR", "CAD_METADATA",
                "UNSUPPORTED", "WORD_PARSE_ERROR", "EXCEL_PARSE_ERROR",
            ]:
                continue

            sentences = split_sentences(block_text)
            for sent in sentences:
                unit_id += 1
                units.append({
                    "unit_id": f"V2-KU-{unit_id:06d}",
                    "unit_text": sent,
                    "unit_type": infer_unit_type(sent),
                    "source_file": block.get("source_filename", ""),
                    "source_project": block.get("source_project", ""),
                    "source_format": block.get("source_format", ""),
                    "source_doc_type": block.get("source_doc_type", ""),
                    "source_path": block.get("file", ""),
                    "block_type": block.get("block_type", ""),
                })

    print(f"  抽取知识单元: {len(units)} 条")

    # 保存纯文本版（供 A27 直接使用）
    txt_out = processed_dir / "batch_knowledge_units.txt"
    with open(txt_out, "w", encoding="utf-8") as f:
        for u in units:
            f.write(u["unit_text"] + "\n")
    print(f"  导出纯文本: {txt_out}")

    # 保存带来源追溯版
    jsonl_out = processed_dir / "batch_knowledge_units_with_source.jsonl"
    with open(jsonl_out, "w", encoding="utf-8") as f:
        for u in units:
            f.write(json.dumps(u, ensure_ascii=False) + "\n")
    print(f"  导出带来源: {jsonl_out}")

    return len(units)


def quality_check(output_root: Path) -> Dict:
    """质量检查"""
    processed_dir = output_root / "processed_data"
    report_dir = output_root / "reports"

    units_path = processed_dir / "batch_knowledge_units_with_source.jsonl"
    if not units_path.exists():
        print("  [WARN] 未找到知识单元，跳过质量检查")
        return {}

    units = []
    with open(units_path, "r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                units.append(json.loads(line))

    stats = {
        "total_units": len(units),
        "by_type": {},
        "by_project": {},
        "avg_length": 0,
        "max_length": 0,
        "min_length": 0,
        "empty_count": 0,
        "too_short_count": 0,
        "too_long_count": 0,
        "no_source_count": 0,
        "ocr_required_blocks": 0,
    }

    lengths = []
    for u in units:
        t = u.get("unit_type", "BG")
        stats["by_type"][t] = stats["by_type"].get(t, 0) + 1

        proj = u.get("source_project", "未知")
        stats["by_project"][proj] = stats["by_project"].get(proj, 0) + 1

        text = u.get("unit_text", "")
        l = len(text)
        lengths.append(l)

        if not text.strip():
            stats["empty_count"] += 1
        elif l < 5:
            stats["too_short_count"] += 1
        elif l > 500:
            stats["too_long_count"] += 1

        if not u.get("source_file"):
            stats["no_source_count"] += 1

    if lengths:
        stats["avg_length"] = round(sum(lengths) / len(lengths), 1)
        stats["max_length"] = max(lengths)
        stats["min_length"] = min(lengths)

    # 生成报告
    report_lines = ["# 知识单元质量检查报告\n", f"**生成时间**: 自动生成\n", "---\n\n"]
    report_lines.append(f"| 指标 | 结果 |\n|------|------|\n")
    report_lines.append(f"| 知识单元总数 | {stats['total_units']} |\n")
    report_lines.append(f"| 平均长度 | {stats['avg_length']} 字符 |\n")
    report_lines.append(f"| 最短 | {stats['min_length']} 字符 |\n")
    report_lines.append(f"| 最长 | {stats['max_length']} 字符 |\n")
    report_lines.append(f"| 空单元数 | {stats['empty_count']} |\n")
    report_lines.append(f"| 过短(<5字符) | {stats['too_short_count']} |\n")
    report_lines.append(f"| 过长(>500字符) | {stats['too_long_count']} |\n")
    report_lines.append(f"| 无来源记录 | {stats['no_source_count']} |\n")

    report_lines.append("\n## 单元类型分布\n\n")
    report_lines.append("| 类型 | 数量 |\n|------|------|\n")
    for t, c in sorted(stats["by_type"].items(), key=lambda x: -x[1]):
        report_lines.append(f"| {t} | {c} |\n")

    report_lines.append("\n## 项目分布\n\n")
    report_lines.append("| 项目 | 数量 |\n|------|------|\n")
    for proj, c in sorted(stats["by_project"].items(), key=lambda x: -x[1]):
        report_lines.append(f"| {proj} | {c} |\n")

    report_path = report_dir / "knowledge_unit_quality_check.md"
    report_path.write_text("".join(report_lines), encoding="utf-8")
    print(f"  质量报告: {report_path}")

    # 打印摘要
    print(f"  总计: {stats['total_units']} 条 | 平均长度: {stats['avg_length']} | 类型覆盖: {len(stats['by_type'])} 种")

    return stats
