# -*- coding: utf-8 -*-
"""
V4.0 - V3.3 Adapter: review_item_extractor
Adapted from v3_3_human_review_workflow/services/review_item_extractor.py
Extracts review items from joint analysis results without requiring V3.2 file reads.
"""
import csv
import json
from pathlib import Path
from typing import Any, Dict, List
from datetime import datetime


def _reason_for(item_type: str, priority: str, content: str) -> str:
    if item_type == 'CANDIDATE_RISK':
        return 'CANDIDATE_KNOWLEDGE'
    if item_type == 'PARAMETER_COMPLETION':
        return 'PARAMETER_MISSING'
    if priority in ('P1', 'P2'):
        return 'HIGH_PRIORITY_P1'
    if 'candidate' in content.lower() or '候选' in content:
        return 'CANDIDATE_KNOWLEDGE'
    if not content or len(content) < 5:
        return 'EVIDENCE_INSUFFICIENT'
    return 'MANUAL_CONFIRMATION_REQUIRED'


def _original_status(item_type: str, content: str) -> str:
    if item_type == 'CANDIDATE_RISK':
        return 'CANDIDATE'
    if item_type == 'PARAMETER_COMPLETION':
        return 'MISSING'
    if 'candidate' in content.lower() or '候选' in content:
        return 'CANDIDATE'
    return 'PENDING'


def extract_review_items_from_analysis(analysis_result: Dict) -> List[Dict]:
    """Extract review items from a single project's joint analysis result."""
    case_id = analysis_result.get('case_id', analysis_result.get('project_id', 'UNKNOWN'))
    case_name = analysis_result.get('case_name', analysis_result.get('project_name', ''))
    task_type = analysis_result.get('task_type', '综合')

    items = []

    # 1. human_review_required items (from review_requirements)
    for idx, hr in enumerate(analysis_result.get('review_requirements', [])):
        hr_str = hr if isinstance(hr, str) else ''
        is_candidate = '候选' in hr_str or 'candidate' in hr_str.lower()
        items.append({
            'review_case_id': f'REVIEW-{case_id}',
            'source_case_id': case_id,
            'case_name': case_name,
            'task_type': task_type,
            'item_id': f'{case_id}-HR-{idx+1:03d}',
            'item_type': 'CANDIDATE_RISK' if is_candidate else 'NEED_HUMAN_JUDGEMENT',
            'content': hr_str,
            'evidence_text': '',
            'source_file': '',
            'priority': '',
            'category': '人工复核项',
            'confidence': None,
            'reason_for_review': _reason_for('NEED_HUMAN_JUDGEMENT', '', hr_str),
            'original_status': _original_status('NEED_HUMAN_JUDGEMENT', hr_str),
            'suggested_action': '人工复核',
        })

    # 2. limitations
    for idx, lim in enumerate(analysis_result.get('limitations', [])):
        lim_str = lim if isinstance(lim, str) else ''
        items.append({
            'review_case_id': f'REVIEW-{case_id}',
            'source_case_id': case_id,
            'case_name': case_name,
            'task_type': task_type,
            'item_id': f'{case_id}-LIM-{idx+1:03d}',
            'item_type': 'LIMITATION',
            'content': lim_str,
            'evidence_text': '',
            'source_file': '',
            'priority': '',
            'category': '局限性说明',
            'confidence': None,
            'reason_for_review': 'EVIDENCE_INSUFFICIENT',
            'original_status': 'PENDING',
            'suggested_action': '需补充证据或人工确认',
        })

    # 3. candidate_risks from risk_analysis
    pkg = analysis_result.get('kg_augmented_design_package', {})
    risk_analysis = pkg.get('risk_analysis', {})
    for idx, cr in enumerate(risk_analysis.get('candidate_risks', [])):
        summary = cr.get('summary', '')
        if isinstance(summary, dict):
            content_str = f"{cr.get('risk_category', '')}: {summary.get('summary', '')}"
            ev = summary.get('evidence_text', '')
            src = summary.get('source_file', '')
            pri = summary.get('priority', 'P3')
        else:
            content_str = f"{cr.get('risk_category', '')}: {summary}"
            ev, src, pri = '', '', 'P3'
        items.append({
            'review_case_id': f'REVIEW-{case_id}',
            'source_case_id': case_id,
            'case_name': case_name,
            'task_type': task_type,
            'item_id': f'{case_id}-CR-{idx+1:03d}',
            'item_type': 'CANDIDATE_RISK',
            'content': content_str,
            'evidence_text': ev,
            'source_file': src,
            'priority': pri,
            'category': '风险',
            'confidence': None,
            'reason_for_review': 'CANDIDATE_KNOWLEDGE',
            'original_status': 'CANDIDATE',
            'suggested_action': '确认风险或保留候选',
        })

    # 4. missing design parameters
    param_comp = pkg.get('parameter_completion', {})
    for mp in param_comp.get('missing_parameters', []):
        if mp.get('status') in ('需补充', '图谱未提供明确数值', 'MISSING'):
            items.append({
                'review_case_id': f'REVIEW-{case_id}',
                'source_case_id': case_id,
                'case_name': case_name,
                'task_type': task_type,
                'item_id': f"{case_id}-MP-{mp.get('parameter_key', 'param')}",
                'item_type': 'PARAMETER_COMPLETION',
                'content': f"{mp.get('parameter_name', '')} ({mp.get('parameter_key', '')}): {mp.get('note', '')}",
                'evidence_text': '',
                'source_file': '',
                'priority': '',
                'category': '设计参数',
                'confidence': None,
                'reason_for_review': 'PARAMETER_MISSING',
                'original_status': 'MISSING',
                'suggested_action': '需人工补充或确认',
            })

    # 5. confirmed safety-critical risks (escalation check)
    for idx, cr in enumerate(risk_analysis.get('confirmed_risks', [])):
        cat = cr.get('risk_category', '')
        if any(k in cat for k in ['涌水', '涌砂', '支护', '失稳']):
            summary = cr.get('summary', {})
            items.append({
                'review_case_id': f'REVIEW-{case_id}',
                'source_case_id': case_id,
                'case_name': case_name,
                'task_type': task_type,
                'item_id': f'{case_id}-ESC-{idx+1:03d}',
                'item_type': 'RISK_ANALYSIS',
                'content': f"安全关键风险: {cat}",
                'evidence_text': summary.get('evidence_text', ''),
                'source_file': summary.get('source_file', ''),
                'priority': summary.get('priority', 'P1'),
                'category': '风险-安全关键',
                'confidence': None,
                'reason_for_review': 'HIGH_PRIORITY_P1',
                'original_status': 'CONFIRMED',
                'suggested_action': '建议审批确认',
            })

    return items


def save_pending_review_items(items: List[Dict], output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    json_path = output_dir / 'review_items_pending.json'
    csv_path = output_dir / 'review_items_pending.csv'
    json_path.write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding='utf-8')
    if items:
        with csv_path.open('w', newline='', encoding='utf-8-sig') as f:
            writer = csv.DictWriter(f, fieldnames=list(items[0].keys()))
            writer.writeheader()
            writer.writerows(items)
