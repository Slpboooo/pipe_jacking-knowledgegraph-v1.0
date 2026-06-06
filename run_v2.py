# -*- coding: utf-8 -*-
"""
V2.0 批量真实工程资料接入 - 入口脚本

用法:
  python v2_0_batch_real_project_ingestion/run_v2.py --input "D:\杂\顶管数据\顶管方案"

步骤:
  1. 扫描原始资料，生成 inventory
  2. 解析文档（Word/PDF/Excel/TXT/CSV），导出块级文本
  3. 抽取知识单元并质量检查
  4. 优先级预处理
  5. A27 图谱构建
  6. 规则三元组抽取 + 合并清洗
  7. 验收报告、统计表、图谱预览
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

# 确保项目根目录在 path 中
PROJECT_ROOT = Path(__file__).parent.parent.resolve()
sys.path.insert(0, str(PROJECT_ROOT))

from v2_0_batch_real_project_ingestion.scanner import scan_and_classify
from v2_0_batch_real_project_ingestion.inventory_report import generate_inventory_report
from v2_0_batch_real_project_ingestion.document_parser import parse_documents
from v2_0_batch_real_project_ingestion.unit_extractor import extract_units, quality_check
from v2_0_batch_real_project_ingestion.priority_preprocessor import preprocess_priority
from v2_0_batch_real_project_ingestion.triple_merger import run_rule_extraction, merge_and_clean
from v2_0_batch_real_project_ingestion.reporting import generate_final_reports
from v2_0_batch_real_project_ingestion.code_snapshot import snapshot_code


def parse_args():
    parser = argparse.ArgumentParser(description="V2.0 批量真实工程资料接入")
    parser.add_argument(
        "--input",
        default=r"D:\杂\顶管数据\顶管方案",
        help="原始资料根目录",
    )
    parser.add_argument(
        "--output",
        default=None,
        help="V2.0 工作区目录（默认: 项目根目录/v2_0_batch_real_project_ingestion）",
    )
    parser.add_argument(
        "--min-level",
        default="P3",
        choices=["P1", "P2", "P3", "P4"],
        help="最低优先级（默认 P3）",
    )
    parser.add_argument(
        "--skip-a27",
        action="store_true",
        help="跳过 A27 图谱构建（仅运行规则抽取）",
    )
    parser.add_argument(
        "--skip-rule",
        action="store_true",
        help="跳过规则三元组抽取",
    )
    return parser.parse_args()


def main():
    args = parse_args()

    input_path = Path(args.input)
    if not input_path.exists():
        print(f"[ERROR] 输入目录不存在: {input_path}")
        sys.exit(1)

    output_root = Path(args.output) if args.output else PROJECT_ROOT / "v2_0_batch_real_project_ingestion"
    output_root.mkdir(parents=True, exist_ok=True)

    print("=" * 60)
    print("  V2.0 批量真实工程资料接入")
    print(f"  输入: {input_path}")
    print(f"  输出: {output_root}")
    print("=" * 60)

    # Step 1: 扫描与分类
    print("\n[Step 1/7] 扫描原始资料 ...")
    scan_and_classify(input_path, output_root)

    print("\n[Step 2/7] 生成 inventory 报告 ...")
    generate_inventory_report(output_root)

    # Step 2: 文档解析
    print("\n[Step 3/7] 解析文档（Word/PDF/Excel/TXT/CSV）...")
    parse_documents(output_root)

    # Step 3: 知识单元抽取 + 质量检查
    print("\n[Step 4/7] 抽取知识单元 ...")
    extract_units(output_root)

    print("\n  质量检查 ...")
    quality_check(output_root)

    # Step 4: 优先级预处理
    print("\n[Step 5/7] 优先级预处理 ...")
    preprocess_priority(output_root, args.min_level)

    # Step 5: A27 图谱构建
    if not args.skip_a27:
        print("\n[Step 6/7] A27 图谱构建（请确保 GPU 环境可用）...")
        print("  [INFO] A27 构建需要 CUDA 环境，首次运行耗时较长")
        print("  如需跳过，请使用 --skip-a27")
        # 复用 main.py 入口，切换 raw_data.txt 路径后调用
        from v2_0_batch_real_project_ingestion.a27_builder import run_a27
        run_a27(output_root, args.min_level)
    else:
        print("\n[Step 6/7] 跳过 A27 图谱构建")

    # Step 6: 规则三元组 + 合并清洗
    if not args.skip_rule:
        print("\n[Step 7/7] 规则三元组抽取 + 合并清洗 ...")
        run_rule_extraction(output_root)
        merge_and_clean(output_root)
    else:
        print("\n[Step 7/7] 跳过规则抽取")

    # 代码快照
    print("\n  代码快照 ...")
    snapshot_code(output_root)

    # Step 7: 验收报告
    print("\n[Reporting] 生成验收报告 ...")
    generate_final_reports(output_root)

    print("\n" + "=" * 60)
    print("  V2.0 接入完成！")
    print(f"  结果目录: {output_root}")
    print("=" * 60)


if __name__ == "__main__":
    main()
