# -*- coding: utf-8 -*-
"""
V2.0 优先级预处理模块

功能:
  - 复用 modules/pipejacking/priority_engine.py 的评分逻辑
  - 对 V2.0 知识单元进行 P1-P4 优先级打分
  - 输出 pipejacking_priority_units.jsonl
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Dict, List

# 复用现有优先级引擎
PROJECT_ROOT = Path(__file__).parent.parent.resolve()
sys.path.insert(0, str(PROJECT_ROOT))

try:
    from modules.pipejacking.priority_engine import PipeJackingPriorityEngine, KnowledgeUnit
    HAS_PRIORITY_ENGINE = True
except ImportError:
    HAS_PRIORITY_ENGINE = False


def preprocess_priority(output_root: Path, min_level: str = "P3") -> int:
    """优先级预处理入口"""
    processed_dir = output_root / "processed_data"
    priority_dir = output_root / "priority_results"
    priority_dir.mkdir(parents=True, exist_ok=True)

    units_path = processed_dir / "batch_knowledge_units_with_source.jsonl"
    if not units_path.exists():
        print("  [WARN] 未找到知识单元，跳过优先级预处理")
        return 0

    units = []
    with open(units_path, "r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                units.append(json.loads(line))

    print(f"  加载知识单元: {len(units)} 条")

    scored_units: List[Dict] = []

    if HAS_PRIORITY_ENGINE:
        print("  使用 PipeJackingPriorityEngine 评分 ...")
        engine = PipeJackingPriorityEngine()

        for u in units:
            unit = KnowledgeUnit(
                unit_id=str(u.get("unit_id", "")),
                text=u.get("unit_text", ""),
                unit_type=u.get("unit_type", "BG"),
                source=u.get("source_file", u.get("source", "")),
                page=u.get("page"),
            )

            result = engine.score_unit(unit)

            scored = {**u, **{
                "score": round(result.score, 4),
                "level": result.level,
                "triggered_rules": result.triggered_rules,
                "env_constraint_score": round(result.env_constraint_score, 4),
                "design_relevance_score": round(result.design_relevance_score, 4),
                "risk_score": round(result.risk_score, 4),
                "construction_score": round(result.construction_score, 4),
                "norm_score": round(result.norm_score, 4),
            }}
            scored_units.append(scored)
    else:
        print("  [WARN] 未找到优先级引擎，使用关键词规则替代 ...")
        from modules.pipejacking.priority_engine import (
            ENVIRONMENT_TYPES, DESIGN_PARAMETER_TYPES,
            RISK_KEYWORDS, NORMATIVE_KEYWORDS, CONSTRUCTION_KEYWORDS,
        )

        P1_KEYWORDS = ["燃气", "沉降", "涌水", "涌砂", "塌陷", "报警值",
                        "严禁", "必须", "桥墩", "桩基", "重要建筑"]
        P2_KEYWORDS = ["管径", "覆土", "埋深", "顶进长度", "坡度",
                        "工作井", "接收井", "中继间", "管节"]
        P3_KEYWORDS = ["顶进速度", "注浆压力", "注浆量", "泥浆", "纠偏", "轴线偏差"]

        for u in units:
            text = u.get("unit_text", "")
            text_combined = u.get("unit_text", "")

            if any(kw in text for kw in P1_KEYWORDS):
                level = "P1"
            elif any(kw in text for kw in P2_KEYWORDS):
                level = "P2"
            elif any(kw in text for kw in P3_KEYWORDS):
                level = "P3"
            else:
                level = "P4"

            scored = {**u, **{
                "score": 0.5,
                "level": level,
                "triggered_rules": [],
                "env_constraint_score": 0.0,
                "design_relevance_score": 0.0,
                "risk_score": 0.0,
                "construction_score": 0.0,
                "norm_score": 0.0,
            }}
            scored_units.append(scored)

    # 按 min_level 筛选
    LEVEL_ORDER = {"P1": 1, "P2": 2, "P3": 3, "P4": 4}
    limit = LEVEL_ORDER.get(min_level, 3)

    selected_units = [u for u in scored_units if LEVEL_ORDER.get(u.get("level", "P4"), 4) <= limit]

    # 统计
    level_counts = {"P1": 0, "P2": 0, "P3": 0, "P4": 0}
    for u in scored_units:
        lvl = u.get("level", "P4")
        level_counts[lvl] = level_counts.get(lvl, 0) + 1

    print("\n  优先级分布（全部）:")
    for lvl in ["P1", "P2", "P3", "P4"]:
        cnt = level_counts.get(lvl, 0)
        pct = round(cnt / len(scored_units) * 100, 1) if scored_units else 0
        print(f"    {lvl}: {cnt} 条 ({pct}%)")

    print(f"\n  筛选后（>= {min_level}）: {len(selected_units)} 条")

    # 保存全部评分结果
    all_out = priority_dir / "pipejacking_priority_units.jsonl"
    with open(all_out, "w", encoding="utf-8") as f:
        for u in scored_units:
            f.write(json.dumps(u, ensure_ascii=False) + "\n")
    print(f"  全量优先级结果: {all_out}")

    # 导出 raw_data.txt（供 A27 使用，仅纯文本）
    raw_data_dir = PROJECT_ROOT / "data" / "raw_data"
    raw_data_dir.mkdir(parents=True, exist_ok=True)
    raw_data_txt = raw_data_dir / "raw_data.txt"

    with open(raw_data_txt, "w", encoding="utf-8") as f:
        for u in selected_units:
            f.write(u.get("unit_text", "") + "\n")
    print(f"  导出 A27 raw_data.txt: {raw_data_txt} ({len(selected_units)} 条)")

    return len(scored_units)
