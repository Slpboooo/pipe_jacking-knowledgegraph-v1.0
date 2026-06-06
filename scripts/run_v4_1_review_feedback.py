# -*- coding: utf-8 -*-
"""
V4.1 审查结论回写 Neo4j 主运行脚本
Usage:
    python run_v4_1_review_feedback.py --mode dry-run   # Dry-run only
    python run_v4_1_review_feedback.py --mode write     # Execute write
    python run_v4_1_review_feedback.py --mode validate   # Validate
    python run_v4_1_review_feedback.py --mode rollback  # Rollback
    python run_v4_1_review_feedback.py --mode all       # Run all steps
"""
import argparse
import sys
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from services.neo4j_backup_service import export_relationships_snapshot, load_backup_snapshot
from services.review_result_parser import parse_review_feedback_records
from services.neo4j_review_matcher import match_feedback_to_relationships
from services.review_feedback_dry_run import generate_dry_run_report
from services.review_feedback_writer import execute_feedback_write
from services.candidate_knowledge_service import create_candidate_knowledge_nodes
from services.review_feedback_rollback import generate_rollback_script


def step1_backup(config_file: Path) -> dict:
    print("[Step 1/7] 执行 Neo4j 回写前备份...")
    jsonl = ROOT / 'backups' / 'neo4j_relationship_backup_before_review_write.jsonl'
    csv_f = ROOT / 'backups' / 'neo4j_relationship_backup_before_review_write.csv'
    records = export_relationships_snapshot(
        output_jsonl=jsonl, output_csv=csv_f
    )
    print(f"  备份完成: {len(records)} 条关系")
    return {'backup_count': len(records)}


def step2_parse() -> dict:
    print("[Step 2/7] 解析 V4.0 审查结果...")
    records = parse_review_feedback_records()
    print(f"  解析完成: {len(records)} 条审查结论")
    return {'parsed_count': len(records)}


def step3_match() -> dict:
    print("[Step 3/7] 匹配 Neo4j 关系...")
    result = match_feedback_to_relationships()
    print(f"  匹配完成: {result['total']} 条反馈")
    print(f"    - 匹配成功: {result['matched']}")
    print(f"    - 未匹配: {result['unmatched']}")
    return result


def step4_dry_run() -> dict:
    print("[Step 4/7] 生成 Dry-Run 报告...")
    report = generate_dry_run_report()
    print(f"  Dry-Run 报告生成: {report['matched']} 条将写入, {report['unmatched']} 条未匹配")
    return report


def step5_write(dry_run: bool, config_file: Path) -> dict:
    print(f"[Step 5/7] {'Dry-Run' if dry_run else '正式'}回写 Neo4j...")
    result = execute_feedback_write(dry_run=dry_run)
    print(f"  回写{'模拟' if dry_run else '执行'}完成: {result['high_confidence']} 条")
    return result


def step6_candidate() -> dict:
    print("[Step 6/7] 创建候选知识节点...")
    result = create_candidate_knowledge_nodes()
    print(f"  候选知识生成: {result['candidate_nodes_created']} 个节点 (写入状态: {result['write_status']})")
    return result


def step7_rollback(execute: bool) -> dict:
    print(f"[Step 7/7] 生成{'并执行' if execute else '回滚脚本'}...")
    result = generate_rollback_script(execute=execute)
    print(f"  回滚{'已执行' if result['executed'] else '脚本已生成'}: {result['rollback_queries']} 条查询")
    return result


def run_mode(mode: str):
    config_file = ROOT / 'config' / 'review_feedback_config.json'
    config = json.loads(config_file.read_text(encoding='utf-8'))

    if mode == 'all':
        step1_backup(config_file)
        step2_parse()
        step3_match()
        step4_dry_run()
        if not config.get('dry_run', True):
            step5_write(dry_run=False, config_file=config_file)
        step6_candidate()

    elif mode == 'dry-run':
        step1_backup(config_file)
        step2_parse()
        step3_match()
        step4_dry_run()
        step6_candidate()

    elif mode == 'write':
        step1_backup(config_file)
        step2_parse()
        step3_match()
        step4_dry_run()
        step5_write(dry_run=False, config_file=config_file)
        step6_candidate()

    elif mode == 'validate':
        print("[Validate Mode] 生成验证报告...")
        step4_dry_run()
        step7_rollback(execute=False)

    elif mode == 'rollback':
        step7_rollback(execute=True)

    else:
        print(f"Unknown mode: {mode}")
        print("Usage: python run_v4_1_review_feedback.py --mode [dry-run|write|validate|rollback|all]")


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='V4.1 Review Feedback to Neo4j')
    parser.add_argument('--mode', default='dry-run',
                        choices=['dry-run', 'write', 'validate', 'rollback', 'all'],
                        help='运行模式')
    args = parser.parse_args()
    run_mode(args.mode)
