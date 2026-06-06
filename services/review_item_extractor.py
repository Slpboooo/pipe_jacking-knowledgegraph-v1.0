# -*- coding: utf-8 -*-
import csv
import json
import uuid
from pathlib import Path
from typing import Any, Dict, List

ROOT = Path(__file__).resolve().parents[1]
V32_OUTPUT = ROOT.parent / 'v3_2_design_assistant_joint_test' / 'outputs' / 'joint_test_results.json'
PENDING_JSON = ROOT / 'review_cases' / 'review_items_pending.json'
PENDING_CSV = ROOT / 'review_cases' / 'review_items_pending.csv'


def _item_type_for(item: Dict) -> str:
    if item.get('candidate'):
        return 'CANDIDATE_RISK'
    return 'NEED_HUMAN_JUDGEMENT'


def _reason_for_review(item, item_type: str) -> str:
    if item_type == 'CANDIDATE_RISK':
        return 'CANDIDATE_KNOWLEDGE'
    content = item.get('content', '') if isinstance(item, dict) else str(item)
    if not content:
        return 'EVIDENCE_INSUFFICIENT'
    priority = item.get('priority', '') if isinstance(item, dict) else ''
    if priority == 'P1':
        return 'HIGH_PRIORITY_P1'
    confidence = item.get('confidence')
    if confidence is not None:
        try:
            if float(confidence) < 0.6:
                return 'LOW_CONFIDENCE'
        except (TypeError, ValueError):
            pass
    return 'MANUAL_CONFIRMATION_REQUIRED'


def extract_review_items(v32_file: Path = V32_OUTPUT) -> List[Dict]:
    results = json.loads(v32_file.read_text(encoding='utf-8'))
    review_items = []

    for case in results:
        case_id = case.get('case_id', '')
        case_name = case.get('case_name', '')
        task_type = case.get('design_parameter_completion', {}).get('missing_parameters', [{}])[0].get('parameter_name', '综合')

        # human_review_required items - these are strings from V3.2, not dicts
        for idx, hr in enumerate(case.get('human_review_required', [])):
            item_id = f"{case_id}-HR-{idx+1:03d}"
            hr_str = hr if isinstance(hr, str) else ''
            is_candidate = '候选' in hr_str or 'candidate' in hr_str.lower()
            item_type = 'CANDIDATE_RISK' if is_candidate else 'NEED_HUMAN_JUDGEMENT'
            review_items.append({
                'review_case_id': f'REVIEW-{case_id}',
                'source_case_id': case_id,
                'case_name': case_name,
                'task_type': task_type,
                'item_id': item_id,
                'item_type': item_type,
                'content': hr_str,
                'evidence_text': '',
                'source_file': '',
                'priority': '',
                'category': '',
                'confidence': None,
                'reason_for_review': _reason_for_review({}, item_type),
                'original_status': 'PENDING',
                'suggested_action': '人工复核',
            })

        # limitations
        for idx, lim in enumerate(case.get('limitations', [])):
            item_id = f"{case_id}-LIM-{idx+1:03d}"
            review_items.append({
                'review_case_id': f'REVIEW-{case_id}',
                'source_case_id': case_id,
                'case_name': case_name,
                'task_type': task_type,
                'item_id': item_id,
                'item_type': 'LIMITATION',
                'content': lim,
                'evidence_text': '',
                'source_file': '',
                'priority': '',
                'category': '',
                'confidence': None,
                'reason_for_review': 'EVIDENCE_INSUFFICIENT',
                'original_status': 'PENDING',
                'suggested_action': '需补充证据或人工确认',
            })

        # candidate_risks
        for idx, cr in enumerate(case.get('risk_analysis', {}).get('candidate_risks', [])):
            item_id = f"{case_id}-CR-{idx+1:03d}"
            summary = cr.get('summary', '')
            if isinstance(summary, dict):
                content_str = f"{cr.get('risk_category', '')}: {summary.get('summary', summary.get('risk_name', cr.get('risk_category', '')))}"
                ev_text = summary.get('evidence_text', '')
                src_file = summary.get('source_file', '')
                pri = summary.get('priority', 'P3')
            else:
                content_str = f"{cr.get('risk_category', '')}: {summary}"
                ev_text = ''
                src_file = ''
                pri = 'P3'
            review_items.append({
                'review_case_id': f'REVIEW-{case_id}',
                'source_case_id': case_id,
                'case_name': case_name,
                'task_type': task_type,
                'item_id': item_id,
                'item_type': 'CANDIDATE_RISK',
                'content': content_str,
                'evidence_text': ev_text,
                'source_file': src_file,
                'priority': pri,
                'category': '风险',
                'confidence': None,
                'reason_for_review': 'CANDIDATE_KNOWLEDGE',
                'original_status': 'CANDIDATE',
                'suggested_action': '确认风险或保留候选',
            })

        # missing design parameters
        for mp in case.get('design_parameter_completion', {}).get('missing_parameters', []):
            if mp.get('status') in ('需补充', '图谱未提供明确数值'):
                item_id = f"{case_id}-MP-{mp.get('parameter_key', 'param')}"
                review_items.append({
                    'review_case_id': f'REVIEW-{case_id}',
                    'source_case_id': case_id,
                    'case_name': case_name,
                    'task_type': task_type,
                    'item_id': item_id,
                    'item_type': 'PARAMETER_COMPLETION',
                    'content': f"{mp.get('parameter_name', '')} ({mp.get('parameter_key', '')}): {mp.get('note', mp.get('status', ''))}",
                    'evidence_text': '',
                    'source_file': '',
                    'priority': '',
                    'category': '设计参数',
                    'confidence': None,
                    'reason_for_review': 'PARAMETER_MISSING',
                    'original_status': 'MISSING',
                    'suggested_action': '需人工补充或确认',
                })

        # confirmed risks with safety keywords (escalation check)
        for idx, cr in enumerate(case.get('risk_analysis', {}).get('confirmed_risks', [])):
            category = cr.get('risk_category', '')
            if any(k in category for k in ['涌水', '涌砂', '支护', '失稳']):
                summary = cr.get('summary', {})
                item_id = f"{case_id}-ESC-{idx+1:03d}"
                review_items.append({
                    'review_case_id': f'REVIEW-{case_id}',
                    'source_case_id': case_id,
                    'case_name': case_name,
                    'task_type': task_type,
                    'item_id': item_id,
                    'item_type': 'RISK_ANALYSIS',
                    'content': f"安全关键风险: {category}",
                    'evidence_text': summary.get('evidence_text', ''),
                    'source_file': summary.get('source_file', ''),
                    'priority': summary.get('priority', 'P1'),
                    'category': '风险-安全关键',
                    'confidence': None,
                    'reason_for_review': 'HIGH_PRIORITY_P1',
                    'original_status': 'CONFIRMED',
                    'suggested_action': '建议审批确认',
                })

    return review_items


def save_pending(output_json: Path = PENDING_JSON, output_csv: Path = PENDING_CSV):
    items = extract_review_items()
    PENDING_JSON.parent.mkdir(parents=True, exist_ok=True)
    PENDING_JSON.write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding='utf-8')

    if items:
        with output_csv.open('w', newline='', encoding='utf-8-sig') as f:
            writer = csv.DictWriter(f, fieldnames=list(items[0].keys()))
            writer.writeheader()
            writer.writerows(items)

    return items


if __name__ == '__main__':
    count = len(save_pending())
    print(f"抽取待审查项: {count}")
