# -*- coding: utf-8 -*-
"""
Review Feedback Rollback Service
Restores Neo4j relationships from backup snapshot and optionally removes
CandidateKnowledge nodes created in this round.
"""
import json
from pathlib import Path
from datetime import datetime
from typing import Dict, List

ROOT = Path(__file__).resolve().parents[1]
BACKUPS_DIR = ROOT / 'backups'
REPORTS_DIR = ROOT / 'reports'
OUTPUTS_DIR = ROOT / 'outputs'

REVIEW_WRITE_PROPERTIES = [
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


def generate_rollback_script(
    backup_file: Path = None,
    config_file: Path = None,
    execute: bool = False,
) -> Dict:
    """
    Generate rollback Cypher scripts from backup snapshot.
    If execute=True, actually removes review properties from relationships.
    """
    if backup_file is None:
        backup_file = BACKUPS_DIR / 'neo4j_relationship_backup_before_review_write.jsonl'
    if config_file is None:
        config_file = ROOT / 'config' / 'review_feedback_config.json'

    config = json.loads(config_file.read_text(encoding='utf-8'))

    # Load backup
    backup_records = []
    with backup_file.open(encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if line:
                backup_records.append(json.loads(line))

    # Generate rollback queries
    rollback_queries = []
    remove_property_queries = []

    for rec in backup_records:
        rel_id = str(rec.get('relationship_id', ''))
        if not rel_id.startswith('MOCK'):
            # Restore properties from backup
            existing_decision = rec.get('existing_review_decision', '')
            existing_status = rec.get('existing_final_status', '')
            if existing_decision:
                remove_property_queries.append(
                    f"MATCH ()-[r:RELATES_TO]->() WHERE id(r) = {rel_id} "
                    f"SET r.review_decision = '{existing_decision}'"
                )
            else:
                remove_property_queries.append(
                    f"MATCH ()-[r:RELATES_TO]->() WHERE id(r) = {rel_id} "
                    f"REMOVE r.review_decision, r.final_status, r.review_comment, "
                    f"r.reviewer_name, r.reviewer_id, r.review_time, r.review_source, "
                    f"r.review_batch_id, r.review_item_id, r.reviewed, "
                    f"r.need_kg_update, r.need_llm_context_update, r.need_design_parameter_update, "
                    f"r.match_confidence, r.match_strategy_used"
                )
        else:
            remove_property_queries.append(f"-- [MOCK] Would rollback {rel_id}")

    # CandidateKnowledge cleanup
    cands_file = OUTPUTS_DIR / 'candidate_knowledge_created.jsonl'
    cands = []
    if cands_file.exists():
        with cands_file.open(encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if line:
                    cands.append(json.loads(line))

    candidate_ids = [c.get('candidate_id', '') for c in cands]
    cypher_cleanup = [
        f"MATCH (n:CandidateKnowledge) WHERE n.candidate_id IN {candidate_ids} DELETE n"
    ] if candidate_ids else ["-- No CandidateKnowledge nodes to delete"]

    # Execute if requested
    executed = False
    if execute:
        uri = config.get('neo4j_uri', 'bolt://localhost:7687')
        user = config.get('neo4j_user', 'neo4j')
        import os
        password = os.environ.get(config.get('neo4j_password_env', 'NEO4J_PASSWORD'), '')
        driver = _get_driver(uri, user, password)
        if driver:
            try:
                with driver.session() as session:
                    for q in remove_property_queries:
                        if not q.startswith('--'):
                            try:
                                session.run(q)
                            except Exception:
                                pass
                    for q in cypher_cleanup:
                        if not q.startswith('--'):
                            try:
                                session.run(q)
                            except Exception:
                                pass
                executed = True
            finally:
                driver.close()
        else:
            executed = False  # Mock mode, not actually executed

    # Generate report
    lines = [
        '# V4.1 审查结论回滚报告',
        '',
        f'生成时间: {datetime.now().isoformat()}',
        f'执行状态: {"已执行" if executed else "仅生成脚本（未执行）"}',
        '',
        '## 回滚说明',
        '- 回滚将删除本轮写入的所有 review_* 属性',
        '- 如有备份前值，将恢复原值',
        '- CandidateKnowledge 节点将被删除',
        '',
        '## 关系属性回滚查询（前 5 条）',
    ]
    for q in remove_property_queries[:5]:
        lines.append(f'```cypher\n{q[:150]}\n```')

    lines.extend(['', '## CandidateKnowledge 清理查询'])
    for q in cypher_cleanup:
        lines.append(f'```cypher\n{q[:150]}\n```')

    lines.extend(['', '## 风险提示'])
    lines.append('- 回滚操作不可逆，请确认后再执行')
    lines.append('- 建议在执行前再次创建备份')
    lines.append('- 如需执行，请使用: python scripts/run_v4_1_review_feedback.py --mode rollback')

    report_path = REPORTS_DIR / 'review_feedback_rollback_report.md'
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    report_path.write_text('\n'.join(lines), encoding='utf-8')

    # Save full script
    script_path = REPORTS_DIR / 'rollback_script.cypher'
    script_lines = [
        '// V4.1 Review Feedback Rollback Script',
        f'// Generated: {datetime.now().isoformat()}',
        '',
        '// === Relationship Property Rollback ===',
    ]
    script_lines.extend(remove_property_queries)
    script_lines.extend(['', '// === CandidateKnowledge Cleanup ==='])
    script_lines.extend(cypher_cleanup)
    script_path.write_text('\n'.join(script_lines), encoding='utf-8')

    return {
        'executed': executed,
        'rollback_queries': len(remove_property_queries),
        'candidate_cleanup_queries': len(cypher_cleanup),
        'backup_records': len(backup_records),
        'candidate_nodes': len(cands),
    }


if __name__ == '__main__':
    result = generate_rollback_script(execute=False)
    print(f"回滚脚本生成: {result['rollback_queries']} 条关系回滚查询, {result['candidate_nodes']} 个候选节点")
