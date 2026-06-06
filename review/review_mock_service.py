# -*- coding: utf-8 -*-
"""
V4.0 - V3.3 Adapter: mock_human_review_service
Adapted from v3_3_human_review_workflow/services/mock_human_review_service.py
"""
import csv
import json
from pathlib import Path
from datetime import datetime
from typing import List, Dict

MOCK_REVIEWER = {
    'reviewer_id': 'BATCH-MOCK-001',
    'reviewer_name': '离线批处理模拟专家',
    'role': 'V4.0 批处理模拟审查员',
}


def _decide(item: Dict) -> Dict:
    item_type = item.get('item_type', '')
    priority = item.get('priority', '')
    has_evidence = bool(item.get('evidence_text'))
    has_source = bool(item.get('source_file'))
    reason = item.get('reason_for_review', '')
    content = item.get('content', '')

    if item_type == 'LIMITATION':
        return {'decision': 'REQUIRE_MORE_EVIDENCE', 'final': 'NEED_MORE_EVIDENCE',
                'comment': '局限性说明，需补充证据或由人工确认。', 'ev_status': 'INSUFFICIENT'}
    if item_type == 'CANDIDATE_RISK':
        return {'decision': 'KEEP_AS_CANDIDATE', 'final': 'CANDIDATE',
                'comment': '候选知识，需进一步工程验证后确认。', 'ev_status': 'NOT_APPLICABLE'}
    if item_type == 'PARAMETER_COMPLETION':
        return {'decision': 'REQUIRE_MORE_EVIDENCE', 'final': 'NEED_MORE_EVIDENCE',
                'comment': '参数缺失，需人工补充或参考规范。', 'ev_status': 'INSUFFICIENT'}
    if priority in ('P1', 'P2') and has_evidence and has_source:
        return {'decision': 'APPROVE', 'final': 'CONFIRMED',
                'comment': '高优先级项，证据充分，通过审查。', 'ev_status': 'SUFFICIENT'}
    if reason == 'HIGH_PRIORITY_P1':
        return {'decision': 'APPROVE', 'final': 'CONFIRMED',
                'comment': '安全关键风险，已确认。', 'ev_status': 'SUFFICIENT'}
    if reason == 'SAFETY_CRITICAL' or any(k in content for k in ['涌水', '涌砂', '失稳']):
        return {'decision': 'ESCALATE', 'final': 'NEED_MORE_EVIDENCE',
                'comment': '安全关键项，需上报专家会审。', 'ev_status': 'INSUFFICIENT'}
    if reason in ('LOW_CONFIDENCE', 'CONFLICTING_EVIDENCE'):
        return {'decision': 'REQUIRE_MORE_EVIDENCE', 'final': 'NEED_MORE_EVIDENCE',
                'comment': '置信度低或证据冲突，需补充证据。', 'ev_status': 'CONFLICTING'}
    if reason == 'EVIDENCE_INSUFFICIENT':
        return {'decision': 'REQUIRE_MORE_EVIDENCE', 'final': 'NEED_MORE_EVIDENCE',
                'comment': '证据不足，需人工补充。', 'ev_status': 'INSUFFICIENT'}
    return {'decision': 'APPROVE', 'final': 'CONFIRMED',
            'comment': '内容合理，通过审查。', 'ev_status': 'SUFFICIENT'}


def run_mock_review_for_items(items: List[Dict]) -> List[Dict]:
    review_time = datetime.now().isoformat()
    results = []
    for item in items:
        decision = _decide(item)
        results.append({
            'item_id': item.get('item_id', ''),
            'item_type': item.get('item_type', ''),
            'content': item.get('content', ''),
            'evidence_text': item.get('evidence_text', ''),
            'source_file': item.get('source_file', ''),
            'priority': item.get('priority', ''),
            'reason_for_review': item.get('reason_for_review', ''),
            'original_status': item.get('original_status', ''),
            'review_decision': decision['decision'],
            'review_comment': decision['comment'],
            'evidence_status': decision['ev_status'],
            'final_status': decision['final'],
            'revised_content': '',
            'need_kg_update': decision['decision'] in ('REVISE', 'APPROVE'),
            'need_llm_context_update': decision['decision'] in ('APPROVE', 'REVISE', 'KEEP_AS_CANDIDATE'),
            'need_design_parameter_update': item.get('item_type') == 'PARAMETER_COMPLETION',
            'risk_level_after_review': 'HIGH' if decision['decision'] == 'ESCALATE' else 'NORMAL',
            'reviewer': MOCK_REVIEWER,
            'review_time': review_time,
        })
    return results


def save_mock_review_results(results: List[Dict], output_dir: Path, review_case_id: str,
                             source_case_id: str, case_name: str) -> Dict:
    output_dir.mkdir(parents=True, exist_ok=True)
    review_time = datetime.now().isoformat()
    task = {
        'review_case_id': review_case_id,
        'source_case_id': source_case_id,
        'case_name': case_name,
        'review_status': 'COMPLETED',
        'reviewer': MOCK_REVIEWER,
        'review_time': review_time,
        'case_level_comment': '本审查结果为模拟输出，仅用于V4.0流程验证，不代表真实专家意见。',
        'case_final_decision': 'MOCK_COMPLETED',
        'review_results': results,
    }
    json_path = output_dir / 'review_results_completed.json'
    csv_path = output_dir / 'review_results_completed.csv'

    # Append to existing or create new
    existing = []
    if json_path.exists():
        try:
            existing = json.loads(json_path.read_text(encoding='utf-8'))
        except Exception:
            existing = []
    if not isinstance(existing, list):
        existing = [existing]
    existing.append(task)
    json_path.write_text(json.dumps(existing, ensure_ascii=False, indent=2), encoding='utf-8')

    # CSV
    flat_rows = []
    for t in existing:
        for r in t.get('review_results', []):
            flat_rows.append({
                'review_case_id': t['review_case_id'],
                'source_case_id': t['source_case_id'],
                'case_name': t['case_name'],
                'item_id': r['item_id'],
                'item_type': r['item_type'],
                'content': r['content'],
                'evidence_text': r['evidence_text'],
                'source_file': r['source_file'],
                'priority': r['priority'],
                'reason_for_review': r['reason_for_review'],
                'original_status': r['original_status'],
                'review_decision': r['review_decision'],
                'review_comment': r['review_comment'],
                'evidence_status': r['evidence_status'],
                'final_status': r['final_status'],
                'reviewer_name': r['reviewer']['reviewer_name'],
                'review_time': r['review_time'],
            })
    if flat_rows:
        with csv_path.open('w', newline='', encoding='utf-8-sig') as f:
            writer = csv.DictWriter(f, fieldnames=list(flat_rows[0].keys()))
            writer.writeheader()
            writer.writerows(flat_rows)

    return task
