# -*- coding: utf-8 -*-
import csv
import json
from pathlib import Path
from datetime import datetime
from typing import List, Dict

ROOT = Path(__file__).resolve().parents[1]
INITIALIZED_CSV = ROOT / 'outputs' / 'review_tasks_initialized.csv'
INITIALIZED_JSON = ROOT / 'outputs' / 'review_tasks_initialized.json'
COMPLETED_JSON = ROOT / 'outputs' / 'review_results_completed.json'
COMPLETED_CSV = ROOT / 'outputs' / 'review_results_completed.csv'

MOCK_REVIEWER = {
    'reviewer_id': 'MOCK-REVIEWER-001',
    'reviewer_name': '模拟专家',
    'role': '知识图谱专家（模拟）',
}


def _decide(item: Dict) -> Dict:
    item_type = item.get('item_type', '')
    priority = item.get('priority', '')
    has_evidence = bool(item.get('evidence_text'))
    has_source = bool(item.get('source_file'))
    reason = item.get('reason_for_review', '')
    content = item.get('content', '')

    if item_type == 'LIMITATION':
        decision = 'REQUIRE_MORE_EVIDENCE'
        final_status = 'NEED_MORE_EVIDENCE'
        comment = '图谱局限性说明，需补充证据或由人工确认。'
        evidence_status = 'INSUFFICIENT'
    elif item_type == 'CANDIDATE_RISK':
        decision = 'KEEP_AS_CANDIDATE'
        final_status = 'CANDIDATE'
        comment = '候选风险，需进一步工程验证后确认。'
        evidence_status = 'NOT_APPLICABLE'
    elif item_type == 'PARAMETER_COMPLETION':
        decision = 'REQUIRE_MORE_EVIDENCE'
        final_status = 'NEED_MORE_EVIDENCE'
        comment = '参数缺失，需人工补充或参考规范补充。'
        evidence_status = 'INSUFFICIENT'
    elif priority in ('P1', 'P2') and has_evidence and has_source:
        decision = 'APPROVE'
        final_status = 'CONFIRMED'
        comment = '高优先级项，证据充分，通过审查。'
        evidence_status = 'SUFFICIENT'
    elif reason == 'HIGH_PRIORITY_P1':
        decision = 'APPROVE'
        final_status = 'CONFIRMED'
        comment = '安全关键风险，已确认。'
        evidence_status = 'SUFFICIENT'
    elif reason == 'SAFETY_CRITICAL' or any(k in content for k in ['涌水', '涌砂', '失稳']):
        decision = 'ESCALATE'
        final_status = 'NEED_MORE_EVIDENCE'
        comment = '安全关键项，需上报专家会审。'
        evidence_status = 'INSUFFICIENT'
    elif reason == 'LOW_CONFIDENCE' or reason == 'CONFLICTING_EVIDENCE':
        decision = 'REQUIRE_MORE_EVIDENCE'
        final_status = 'NEED_MORE_EVIDENCE'
        comment = '置信度低或证据冲突，需补充证据。'
        evidence_status = 'CONFLICTING'
    elif reason == 'EVIDENCE_INSUFFICIENT':
        decision = 'REQUIRE_MORE_EVIDENCE'
        final_status = 'NEED_MORE_EVIDENCE'
        comment = '证据不足，需人工补充。'
        evidence_status = 'INSUFFICIENT'
    else:
        decision = 'APPROVE'
        final_status = 'CONFIRMED'
        comment = '内容合理，通过审查。'
        evidence_status = 'SUFFICIENT'

    return {
        'review_decision': decision,
        'review_comment': comment,
        'evidence_status': evidence_status,
        'final_status': final_status,
    }


def run_mock_review(csv_file: Path = INITIALIZED_CSV,
                   json_file: Path = INITIALIZED_JSON,
                   output_json: Path = COMPLETED_JSON,
                   output_csv: Path = COMPLETED_CSV) -> List[Dict]:
    tasks = json.loads(json_file.read_text(encoding='utf-8'))
    completed = []
    review_time = datetime.now().isoformat()

    for task in tasks:
        task_result = {
            **task,
            'review_status': 'COMPLETED',
            'reviewer': MOCK_REVIEWER,
            'review_time': review_time,
            'case_level_comment': '本审查结果为模拟输出，仅用于流程验证，不代表真实专家意见。',
            'case_final_decision': 'MOCK_COMPLETED',
            'review_results': [],
        }

        for item in task.get('items', []):
            decision = _decide(item)
            task_result['review_results'].append({
                'item_id': item.get('item_id', ''),
                'item_type': item.get('item_type', ''),
                'content': item.get('content', ''),
                'evidence_text': item.get('evidence_text', ''),
                'source_file': item.get('source_file', ''),
                'priority': item.get('priority', ''),
                'reason_for_review': item.get('reason_for_review', ''),
                'original_status': item.get('original_status', ''),
                'review_decision': decision['review_decision'],
                'review_comment': decision['review_comment'],
                'evidence_status': decision['evidence_status'],
                'final_status': decision['final_status'],
                'revised_content': '',
                'need_kg_update': decision['review_decision'] in ('REVISE', 'APPROVE'),
                'need_llm_context_update': decision['review_decision'] in ('APPROVE', 'REVISE', 'KEEP_AS_CANDIDATE'),
                'need_design_parameter_update': item.get('item_type') == 'PARAMETER_COMPLETION',
                'risk_level_after_review': 'HIGH' if decision['review_decision'] == 'ESCALATE' else 'NORMAL',
                'reviewer': MOCK_REVIEWER,
                'review_time': review_time,
            })

        completed.append(task_result)

    COMPLETED_JSON.parent.mkdir(parents=True, exist_ok=True)
    COMPLETED_JSON.write_text(json.dumps(completed, ensure_ascii=False, indent=2), encoding='utf-8')

    # CSV
    flat_rows = []
    for task in completed:
        for result in task.get('review_results', []):
            flat_rows.append({
                'review_case_id': task['review_case_id'],
                'source_case_id': task['source_case_id'],
                'case_name': task['case_name'],
                'item_id': result['item_id'],
                'item_type': result['item_type'],
                'content': result['content'],
                'evidence_text': result['evidence_text'],
                'source_file': result['source_file'],
                'priority': result['priority'],
                'reason_for_review': result['reason_for_review'],
                'original_status': result['original_status'],
                'review_decision': result['review_decision'],
                'review_comment': result['review_comment'],
                'evidence_status': result['evidence_status'],
                'final_status': result['final_status'],
                'reviewer_name': result['reviewer']['reviewer_name'],
                'role': result['reviewer']['role'],
                'review_time': result['review_time'],
            })
    if flat_rows:
        with COMPLETED_CSV.open('w', newline='', encoding='utf-8-sig') as f:
            writer = csv.DictWriter(f, fieldnames=list(flat_rows[0].keys()))
            writer.writeheader()
            writer.writerows(flat_rows)

    return completed


if __name__ == '__main__':
    results = run_mock_review()
    print(f"模拟审查完成: {len(results)} 个案例")
