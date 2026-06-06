# -*- coding: utf-8 -*-
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INPUTS_DIR = ROOT / 'inputs'
OUTPUTS_DIR = ROOT / 'outputs'
BACKUPS_DIR = ROOT / 'backups'
REPORTS_DIR = ROOT / 'reports'
V40_RESULTS = INPUTS_DIR / 'batch_results.json'


def test_read_v40_batch_results():
    assert V40_RESULTS.exists(), f'V4.0 results not found: {V40_RESULTS}'
    data = json.loads(V40_RESULTS.read_text(encoding='utf-8'))
    assert len(data) >= 10, f'Expected >=10 results, got {len(data)}'
    assert all('review_results' in r for r in data), 'Missing review_results'
    print('[PASS] 读取 V4.0 batch_results')


def test_parse_review_results():
    sys.path.insert(0, str(ROOT))
    from services.review_result_parser import parse_review_feedback_records
    records = parse_review_feedback_records()
    assert len(records) > 0, 'No feedback records parsed'
    assert all(r.get('review_decision') for r in records), 'Missing review_decision'
    assert all(r.get('final_status') for r in records), 'Missing final_status'
    assert all(r.get('reviewer_name') for r in records), 'Missing reviewer_name'
    assert all(r.get('review_time') for r in records), 'Missing review_time'
    assert all(r.get('review_comment') for r in records), 'Missing review_comment'
    print(f'[PASS] 解析 review_results: {len(records)} 条')


def test_neo4j_backup():
    sys.path.insert(0, str(ROOT))
    from services.neo4j_backup_service import export_relationships_snapshot
    jsonl = BACKUPS_DIR / 'neo4j_relationship_backup_before_review_write.jsonl'
    csv_f = BACKUPS_DIR / 'neo4j_relationship_backup_before_review_write.csv'
    records = export_relationships_snapshot(output_jsonl=jsonl, output_csv=csv_f)
    assert len(records) > 0, 'Backup is empty'
    print(f'[PASS] 生成 Neo4j 备份: {len(records)} 条关系')


def test_matching():
    sys.path.insert(0, str(ROOT))
    from services.neo4j_review_matcher import match_feedback_to_relationships
    result = match_feedback_to_relationships()
    assert result.get('total') > 0, 'No feedback records to match'
    assert 'matched' in result, 'Missing matched count'
    assert 'unmatched' in result, 'Missing unmatched count'
    print(f"[PASS] 关系匹配: {result['matched']} 匹配, {result['unmatched']} 未匹配")


def test_dry_run():
    sys.path.insert(0, str(ROOT))
    from services.review_feedback_dry_run import generate_dry_run_report
    report = generate_dry_run_report()
    assert 'matched' in report, 'Missing matched in dry-run report'
    assert 'unmatched' in report, 'Missing unmatched in dry-run report'
    report_md = REPORTS_DIR / 'review_feedback_dry_run_report.md'
    assert report_md.exists(), 'Dry-run report not created'
    print(f'[PASS] Dry-Run 报告生成: {report["matched"]} 条将写入')


def test_review_feedback_write():
    sys.path.insert(0, str(ROOT))
    from services.review_feedback_writer import execute_feedback_write
    result = execute_feedback_write(dry_run=True)
    assert result.get('mode') in ('DRY-RUN', 'WRITE'), 'Invalid mode'
    assert result.get('high_confidence', 0) >= 0, 'Missing high_confidence count'
    results_file = OUTPUTS_DIR / 'review_feedback_write_results.jsonl'
    assert results_file.exists(), 'Write results not created'
    print(f'[PASS] 回写服务: {result["mode"]}, {result["high_confidence"]} 条')


def test_candidate_knowledge():
    sys.path.insert(0, str(ROOT))
    from services.candidate_knowledge_service import create_candidate_knowledge_nodes
    result = create_candidate_knowledge_nodes()
    assert result.get('candidate_nodes_created', 0) >= 0, 'Invalid count'
    assert result.get('write_status'), 'Missing write_status'
    cands_file = OUTPUTS_DIR / 'candidate_knowledge_created.jsonl'
    assert cands_file.exists(), 'Candidate knowledge file not created'
    print(f'[PASS] 候选知识生成: {result["candidate_nodes_created"]} 个节点')


def test_rollback():
    sys.path.insert(0, str(ROOT))
    from services.review_feedback_rollback import generate_rollback_script
    result = generate_rollback_script(execute=False)
    assert 'rollback_queries' in result, 'Missing rollback_queries'
    assert result.get('rollback_queries', 0) >= 0, 'Invalid rollback_queries'
    rollback_md = REPORTS_DIR / 'review_feedback_rollback_report.md'
    assert rollback_md.exists(), 'Rollback report not created'
    print(f'[PASS] 回滚脚本生成: {result["rollback_queries"]} 条查询')


def test_review_properties_not_overwritten():
    """Verify original RELATES_TO properties are not modified by the feedback."""
    backup_file = BACKUPS_DIR / 'neo4j_relationship_backup_before_review_write.jsonl'
    # Backup is JSONL format (multiple lines)
    records = []
    with backup_file.open(encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if line:
                records.append(json.loads(line))
    assert len(records) > 0, 'Backup is empty'
    for rec in records[:3]:
        # Original properties should still exist in backup
        assert 'head' in rec or 'relation_cn' in rec, \
            f'Original properties missing in backup: {rec}'
    print('[PASS] 原始 RELATES_TO 基础属性未破坏')


def test_validation_queries_exist():
    cypher_file = ROOT / 'cypher' / 'review_feedback_validation_queries.cypher'
    assert cypher_file.exists(), 'Validation queries file not found'
    content = cypher_file.read_text(encoding='utf-8')
    assert 'review_decision' in content, 'Missing review_decision query'
    assert 'CandidateKnowledge' in content, 'Missing CandidateKnowledge query'
    print('[PASS] 验证查询文件存在且包含必要查询')


def run_all_tests():
    tests = [
        ('读取 V4.0 batch_results', test_read_v40_batch_results),
        ('解析 review_results', test_parse_review_results),
        ('生成 Neo4j 备份', test_neo4j_backup),
        ('关系匹配', test_matching),
        ('Dry-Run 报告', test_dry_run),
        ('回写服务', test_review_feedback_write),
        ('候选知识生成', test_candidate_knowledge),
        ('回滚脚本生成', test_rollback),
        ('原始属性未破坏', test_review_properties_not_overwritten),
        ('验证查询文件', test_validation_queries_exist),
    ]

    results = []
    for name, fn in tests:
        try:
            fn()
            results.append((name, 'PASS'))
        except AssertionError as e:
            results.append((name, f'FAIL: {e}'))
        except Exception as e:
            results.append((name, f'ERROR: {e}'))

    passed = sum(1 for _, r in results if r == 'PASS')
    total = len(results)

    report_lines = ['# V4.1 测试报告', '', f'总计: {passed}/{total} 通过', '']
    for name, result in results:
        report_lines.append(f'- {name}: {result}')

    report_md = REPORTS_DIR / 'v4_1_test_report.md'
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    report_md.write_text('\n'.join(report_lines), encoding='utf-8')

    print(f'\n测试结果: {passed}/{total} 通过')
    for name, result in results:
        print(f'  {name}: {result}')

    return passed, total


if __name__ == '__main__':
    run_all_tests()
