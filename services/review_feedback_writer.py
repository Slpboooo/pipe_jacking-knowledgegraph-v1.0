# -*- coding: utf-8 -*-
"""
Review Feedback Writer - Writes review conclusions to Neo4j RELATES_TO relationships.
"""
import json
from pathlib import Path
from typing import Dict, List, Optional
from datetime import datetime

ROOT = Path(__file__).resolve().parents[1]
OUTPUTS_DIR = ROOT / 'outputs'
REPORTS_DIR = ROOT / 'reports'
BACKUPS_DIR = ROOT / 'backups'
LOGS_DIR = ROOT / 'logs'

WRITE_PROPERTIES = [
    'review_decision', 'final_status', 'review_comment',
    'reviewer_name', 'reviewer_id', 'review_time',
    'review_source', 'review_batch_id', 'review_item_id',
    'need_kg_update', 'need_llm_context_update',
    'need_design_parameter_update', 'reviewed',
    'match_confidence', 'match_strategy_used',
]


def _get_driver(uri: str, user: str, password: str):
    try:
        from neo4j import GraphDatabase
        return GraphDatabase.driver(uri, auth=(user, password))
    except ImportError:
        return None


def _generate_cypher_write_queries(matched_records: List[Dict]) -> List[str]:
    """Generate Cypher SET queries for matched records."""
    queries = []
    for record in matched_records:
        rel_id = record.get('matched_relationship_id', '')
        props = {}
        for prop in WRITE_PROPERTIES:
            val = record.get(prop)
            if val is not None and val != '':
                if isinstance(val, bool):
                    props[prop] = val
                elif isinstance(val, str):
                    props[prop] = val.replace('"', '\\"').replace("'", "\\'")
                else:
                    props[prop] = val

        if not rel_id.startswith('MOCK'):
            # Generate actual cypher query
            set_clause = ', '.join([f'r.{k} = "{v}"' for k, v in props.items() if isinstance(v, str)])
            if set_clause:
                queries.append(f"MATCH ()-[r:RELATES_TO]->() WHERE id(r) = {rel_id} SET {set_clause}")
        else:
            # Mock mode: just record what would be written
            queries.append(f"-- [MOCK] Would write to {rel_id}: {props}")
    return queries


def execute_feedback_write(
    config_file: Path = None,
    matched_file: Path = None,
    dry_run: bool = True,
) -> Dict:
    """
    Write review feedback to Neo4j RELATES_TO relationships.
    Only writes MATCHED records with confidence >= 0.4.
    """
    if config_file is None:
        config_file = ROOT / 'config' / 'review_feedback_config.json'
    if matched_file is None:
        matched_file = OUTPUTS_DIR / 'review_feedback_matched.jsonl'

    config = json.loads(config_file.read_text(encoding='utf-8'))
    if dry_run or config.get('dry_run', True):
        return _write_dry_run(matched_file)

    # Check backup exists
    backup = BACKUPS_DIR / 'neo4j_relationship_backup_before_review_write.jsonl'
    if not backup.exists():
        raise RuntimeError(f"回写前备份不存在: {backup}，请先运行备份服务")

    # Load matched records
    matched = []
    with matched_file.open(encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if line:
                matched.append(json.loads(line))

    # Filter: only high-confidence matches
    high_conf = [r for r in matched if r.get('match_confidence', 0) >= 0.4]
    low_conf = [r for r in matched if r.get('match_confidence', 0) < 0.4]

    # Generate queries
    queries = _generate_cypher_write_queries(high_conf)

    # Try to connect and write
    uri = config.get('neo4j_uri', 'bolt://localhost:7687')
    user = config.get('neo4j_user', 'neo4j')
    import os
    password = os.environ.get(config.get('neo4j_password_env', 'NEO4J_PASSWORD'), '')

    driver = _get_driver(uri, user, password)
    write_results = []

    if driver is None:
        # Mock mode - record what would be written
        for q in queries:
            write_results.append({'query': q, 'status': 'MOCK_MODE'})
        for r in low_conf:
            write_results.append({'record_id': r.get('feedback_record_id'), 'status': 'SKIPPED_LOW_CONFIDENCE'})
    else:
        try:
            with driver.session() as session:
                for q in queries:
                    if q.startswith('--'):
                        write_results.append({'query': q, 'status': 'MOCK_MODE'})
                    else:
                        try:
                            session.run(q)
                            write_results.append({'query': q[:100], 'status': 'SUCCESS'})
                        except Exception as e:
                            write_results.append({'query': q[:100], 'status': f'ERROR: {e}'})
        finally:
            driver.close()

    # Save write results
    results_file = OUTPUTS_DIR / 'review_feedback_write_results.jsonl'
    results_file.parent.mkdir(parents=True, exist_ok=True)
    with results_file.open('w', encoding='utf-8') as f:
        for r in write_results:
            f.write(json.dumps(r, ensure_ascii=False) + '\n')

    # Generate report
    lines = [
        '# V4.1 审查结论回写报告',
        '',
        f'生成时间: {datetime.now().isoformat()}',
        f'运行模式: {"DRY-RUN" if dry_run else "正式回写"}',
        '',
        '## 统计',
        f'- 高置信匹配（尝试写入）: {len(high_conf)}',
        f'- 低置信跳过（需人工复核）: {len(low_conf)}',
        f'- 执行查询数: {len(queries)}',
        f'- 成功写入: {sum(1 for r in write_results if r.get("status") == "SUCCESS")}',
        f'- Mock 模式: {sum(1 for r in write_results if r.get("status") == "MOCK_MODE")}',
        f'- 错误: {sum(1 for r in write_results if "ERROR" in str(r.get("status", "")))}',
        '',
        '## 查询示例（前 5 条）',
    ]
    for q in queries[:5]:
        lines.append(f'```cypher\n{q[:150]}\n```')
    lines.append('')
    lines.append('## 低置信跳过项')
    for r in low_conf[:10]:
        lines.append(f"- {r.get('feedback_record_id')}: {r.get('original_content', '')[:60]}")

    report_path = REPORTS_DIR / 'review_feedback_write_report.md'
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    report_path.write_text('\n'.join(lines), encoding='utf-8')

    return {
        'mode': 'DRY-RUN' if dry_run else 'WRITE',
        'high_confidence': len(high_conf),
        'low_confidence_skipped': len(low_conf),
        'queries_generated': len(queries),
        'write_results': write_results,
    }


def _write_dry_run(matched_file: Path) -> Dict:
    matched = []
    with matched_file.open(encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if line:
                matched.append(json.loads(line))

    high_conf = [r for r in matched if r.get('match_confidence', 0) >= 0.4]
    low_conf = [r for r in matched if r.get('match_confidence', 0) < 0.4]
    queries = _generate_cypher_write_queries(high_conf)

    write_results = [{'query': q, 'status': 'DRY_RUN'} for q in queries]
    for r in low_conf:
        write_results.append({'record_id': r.get('feedback_record_id'), 'status': 'WOULD_BE_SKIPPED_LOW_CONF'})

    results_file = OUTPUTS_DIR / 'review_feedback_write_results.jsonl'
    with results_file.open('w', encoding='utf-8') as f:
        for r in write_results:
            f.write(json.dumps(r, ensure_ascii=False) + '\n')

    lines = [
        '# V4.1 审查结论回写报告 (DRY-RUN)',
        '',
        f'生成时间: {datetime.now().isoformat()}',
        '运行模式: DRY-RUN（未写入 Neo4j）',
        '',
        f'- 高置信匹配（将写入）: {len(high_conf)}',
        f'- 低置信跳过: {len(low_conf)}',
        f'- 将生成查询数: {len(queries)}',
        '',
        '## 查询示例（前 5 条）',
    ]
    for q in queries[:5]:
        lines.append(f'```cypher\n{q[:150]}\n```')

    report_path = REPORTS_DIR / 'review_feedback_write_report.md'
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    report_path.write_text('\n'.join(lines), encoding='utf-8')

    return {
        'mode': 'DRY-RUN',
        'high_confidence': len(high_conf),
        'low_confidence_skipped': len(low_conf),
        'queries_generated': len(queries),
        'write_results': write_results,
    }


if __name__ == '__main__':
    result = execute_feedback_write(dry_run=True)
    print(f"回写报告生成: {result['mode']}, 高置信 {result['high_confidence']} 条")
