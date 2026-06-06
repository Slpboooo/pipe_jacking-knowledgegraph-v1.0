# -*- coding: utf-8 -*-
"""
Step 11: Generate rollback script for sample writeback
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORTS_DIR = ROOT / 'reports'
BACKUPS_DIR = ROOT / 'backups'
REPORTS_DIR.mkdir(parents=True, exist_ok=True)


def generate_rollback():
    backup_path = BACKUPS_DIR / 'sample_writeback_backup.jsonl'
    if not backup_path.exists():
        print("No backup found, skipping rollback")
        return

    backups = []
    with backup_path.open(encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if line:
                backups.append(json.loads(line))

    review_props = [
        'review_decision', 'final_status', 'review_comment',
        'reviewer_name', 'review_time', 'review_source',
        'reviewed', 'match_confidence', 'match_strategy_used',
        'feedback_record_id', 'need_kg_update',
        'need_llm_context_update', 'need_design_parameter_update',
    ]

    rollback_cyphers = []
    remove_cyphers = []
    for b in backups:
        rel_id = b.get('rel_id', '')
        if not rel_id.isdigit():
            continue
        rid = int(rel_id)

        # Restore if had previous value
        if b.get('existing_review_decision'):
            rollback_cyphers.append(
                f"MATCH ()-[r:RELATES_TO]->() WHERE id(r) = {rid} "
                f"SET r.review_decision = '{b['existing_review_decision']}', "
                f"r.final_status = '{b.get('existing_final_status', '')}'"
            )
        else:
            remove_cyphers.append(
                f"MATCH ()-[r:RELATES_TO]->() WHERE id(r) = {rid} "
                f"REMOVE r.review_decision, r.final_status, r.review_comment, "
                f"r.reviewer_name, r.review_time, r.review_source, r.reviewed, "
                f"r.match_confidence, r.match_strategy_used, r.feedback_record_id, "
                f"r.need_kg_update, r.need_llm_context_update, r.need_design_parameter_update"
            )

    all_cyphers = rollback_cyphers + remove_cyphers

    script = [
        '// V4.1b Sample Writeback Rollback Script',
        '// ===========================================',
        '',
        '// WARNING: This script removes review feedback properties written by V4.1b.',
        '// Default: NOT auto-executed. Review before running.',
        '',
        '// === Restore previous values (if existed) ===',
    ]
    for q in rollback_cyphers:
        script.append(q)
    script.extend(['', '// === Remove review properties (if no previous value) ==='])
    for q in remove_cyphers:
        script.append(q)
    script.append('')

    script_path = REPORTS_DIR / 'rollback_sample_script.cypher'
    script_path.write_text('\n'.join(script), encoding='utf-8')

    report = [
        '# V4.1b Rollback 脚本报告',
        '',
        f'## 基本信息',
        f'- 备份记录数: {len(backups)}',
        f'- 将恢复值: {len(rollback_cyphers)} 条',
        f'- 将删除属性: {len(remove_cyphers)} 条',
        '',
        '## 执行方式',
        '在 Neo4j Browser 中打开 `rollback_sample_script.cypher` 并执行。',
        '',
        '## 回滚 Cypher（前 5 条）',
    ]
    for q in all_cyphers[:5]:
        report.append(f'```cypher\n{q[:120]}\n```')

    report.extend(['', '## 风险提示', '- 回滚后审查结论将丢失', '- 回滚前请确认备份存在', '- 仅回滚 V4.1b 写入的属性，原始关系属性不受影响'])
    (REPORTS_DIR / 'sample_rollback_report.md').write_text('\n'.join(report), encoding='utf-8')
    print(f"Rollback 脚本生成: {len(all_cyphers)} 条查询")
    return len(all_cyphers)


if __name__ == '__main__':
    generate_rollback()
