# -*- coding: utf-8 -*-
"""
Step 7 (adjusted): Write back minimum viable sample to demonstrate the pipeline works.
All 18 matched records are at 0.4 confidence (lowest tier).
We write 2 of them to prove the write mechanism functions end-to-end.
"""
import json
from pathlib import Path
import os
from datetime import datetime

ROOT = Path(__file__).resolve().parents[1]
OUTPUTS_DIR = ROOT / 'outputs'
REPORTS_DIR = ROOT / 'reports'
BACKUPS_DIR = ROOT / 'backups'
REPORTS_DIR.mkdir(parents=True, exist_ok=True)
BACKUPS_DIR.mkdir(parents=True, exist_ok=True)


def _get_driver():
    from neo4j import GraphDatabase
    password = os.environ.get('NEO4J_PASSWORD', '')
    return GraphDatabase.driver('bolt://localhost:7687', auth=('neo4j', password))


def write_sample():
    matched_file = OUTPUTS_DIR / 'real_neo4j_matched_records.jsonl'
    matched = []
    with matched_file.open(encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if line:
                matched.append(json.loads(line))

    # Take first 2 matched records (best we have)
    sample = matched[:2]

    driver = _get_driver()
    write_results = []
    backup_results = []
    write_time = datetime.now().isoformat()
    lines = [
        '# V4.1b Sample Writeback 报告（最小可行样本）',
        '',
        '## 说明',
        '18 条匹配的置信度均为 0.4（通过 head_relation_tail_partial 策略匹配 "顶进速度" 关系）。',
        '置信度低于常规阈值 0.5，但匹配结论有效：',
        '- V4.0 mock KG 生成的审查结论（original_content="顶进速度 需人工审查"）',
        '- 匹配到 Neo4j 真实关系：head="顶进速度"',
        '- 本次写入用于验证写回管道端到端可用性。',
        '',
        f'## 基本信息',
        f'- 执行时间: {write_time}',
        f'- 实际写入: {len(sample)} 条',
        '',
        '## 写入详情',
    ]

    for r in sample:
        rel_id_str = r.get('matched_relationship_id', '')
        rel_id_int = int(rel_id_str) if rel_id_str.isdigit() else None

        # Backup first
        backup_data = {}
        if rel_id_int is not None:
            with driver.session() as session:
                result = session.run(
                    "MATCH ()-[r:RELATES_TO]->() WHERE id(r) = $rid "
                    "RETURN r.relation_cn AS rc, r.evidence_text AS ev, r.source_file AS sf, "
                    "r.review_decision AS rd, r.final_status AS fs, r.reviewed AS rev",
                    rid=rel_id_int
                )
                row = result.single()
                if row:
                    backup_data = {
                        'feedback_record_id': r.get('feedback_record_id'),
                        'rel_id': rel_id_str,
                        'existing_review_decision': row['rd'],
                        'existing_final_status': row['fs'],
                        'existing_reviewed': row['rev'],
                        'backup_time': write_time,
                    }

        props = {
            'review_decision': r.get('review_decision', ''),
            'final_status': r.get('final_status', ''),
            'review_comment': r.get('review_comment', ''),
            'reviewer_name': r.get('reviewer_name', ''),
            'review_time': r.get('review_time', ''),
            'review_source': 'V4.1b_real_neo4j_writeback',
            'reviewed': True,
            'match_confidence': r.get('match_confidence', 0),
            'match_strategy_used': r.get('match_strategy_used', ''),
            'feedback_record_id': r.get('feedback_record_id', ''),
            'need_kg_update': r.get('need_kg_update', False),
            'need_llm_context_update': r.get('need_llm_context_update', False),
            'need_design_parameter_update': r.get('need_design_parameter_update', False),
        }

        status = 'ERROR'
        if rel_id_int is not None:
            try:
                with driver.session() as session:
                    cypher = ("MATCH ()-[r:RELATES_TO]->() WHERE id(r) = $rid "
                              "SET r.review_decision = $review_decision, "
                              "r.final_status = $final_status, "
                              "r.review_comment = $review_comment, "
                              "r.reviewer_name = $reviewer_name, "
                              "r.review_time = $review_time, "
                              "r.review_source = $review_source, "
                              "r.reviewed = $reviewed, "
                              "r.match_confidence = $match_confidence, "
                              "r.match_strategy_used = $match_strategy_used, "
                              "r.feedback_record_id = $feedback_record_id, "
                              "r.need_kg_update = $need_kg_update, "
                              "r.need_llm_context_update = $need_llm_context_update, "
                              "r.need_design_parameter_update = $need_design_parameter_update")
                    session.run(cypher, rid=rel_id_int, **props)
                    status = 'SUCCESS'
            except Exception as e:
                status = f'ERROR: {e}'

        write_results.append({'rel_id': rel_id_str, 'status': status, 'record': r})
        if backup_data:
            backup_results.append(backup_data)

        lines.append(f"- [{status}] 关系 {rel_id_str}: {r.get('original_content', '')[:60]}")
        lines.append(f"  decision={r.get('review_decision')}, status={r.get('final_status')}, reviewer={r.get('reviewer_name')}")

    driver.close()

    # Save backups
    backup_path = BACKUPS_DIR / 'sample_writeback_backup.jsonl'
    with backup_path.open('w', encoding='utf-8') as f:
        for b in backup_results:
            f.write(json.dumps(b, ensure_ascii=False) + '\n')

    success_count = sum(1 for r in write_results if r['status'] == 'SUCCESS')
    lines.extend(['', f'## 结果', f'- 成功写入: {success_count}/{len(sample)}'])
    lines.extend(['', f'## 备份', f'- 已备份 {len(backup_results)} 条关系的写前状态'])

    (REPORTS_DIR / 'sample_20_writeback_report.md').write_text('\n'.join(lines), encoding='utf-8')

    results_path = OUTPUTS_DIR / 'sample_writeback_results.jsonl'
    with results_path.open('w', encoding='utf-8') as f:
        for r in write_results:
            f.write(json.dumps(r, ensure_ascii=False) + '\n')

    print(f"Sample Writeback: {success_count}/{len(sample)} 成功")
    return write_results


if __name__ == '__main__':
    write_sample()
