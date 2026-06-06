# -*- coding: utf-8 -*-
import json
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any


def package_project_result(
    project: Dict,
    kg_result: Dict,
    joint_result: Dict,
    review_items: List[Dict],
    review_results: List[Dict],
    reviewed_context: Dict,
    errors: List[Dict],
    status: str,
    stages: Dict,
) -> Dict:
    pkg = joint_result.get('kg_augmented_design_package', {})
    hr_from_joint = joint_result.get('review_requirements', [])
    limitations = joint_result.get('limitations', [])

    # Flatten evidence summary
    evidence_summary = []
    for section in ['risk_context', 'measure_context', 'standard_constraint_context',
                    'monitoring_context', 'design_parameter_context']:
        rows = kg_result.get('kg_context', {}).get(section, [])
        for row in rows:
            if row.get('source_file') and row.get('evidence_text'):
                evidence_summary.append({
                    'section': section,
                    'head': row.get('head', ''),
                    'relation': row.get('relation', ''),
                    'tail': row.get('tail', ''),
                    'source_file': row.get('source_file', ''),
                    'priority': row.get('priority', ''),
                    'evidence_text': row.get('evidence_text', ''),
                })

    return {
        'project_id': project.get('project_id', ''),
        'project_name': project.get('project_name', ''),
        'task_type': project.get('task_type', ''),
        'status': status,
        'kg_context': kg_result.get('kg_context', {}),
        'joint_analysis_result': joint_result,
        'review_items': review_items,
        'review_results': review_results,
        'reviewed_prompt_ready_text': reviewed_context.get('reviewed_prompt_ready_text', ''),
        'limitations': limitations,
        'human_review_required': hr_from_joint,
        'evidence_summary': evidence_summary[:50],
        'stages': stages,
        'logs': [],
        'errors': errors,
        'finished_at': datetime.now().isoformat(),
    }


def package_batch_summary(batch_id: str, projects: List[Dict],
                          stage_times: Dict) -> Dict:
    total = len(projects)
    success = sum(1 for p in projects if p.get('status') == 'SUCCESS')
    failed = sum(1 for p in projects if p.get('status') == 'FAILED')
    partial = sum(1 for p in projects if p.get('status') == 'PARTIAL_SUCCESS')

    all_review_items = []
    all_confirmed = 0
    all_candidate = 0
    all_need_more = 0
    all_errors = []

    for p in projects:
        all_review_items.extend(p.get('review_results', []))
        for r in p.get('review_results', []):
            if r.get('final_status') == 'CONFIRMED':
                all_confirmed += 1
            elif r.get('final_status') == 'CANDIDATE':
                all_candidate += 1
            elif r.get('final_status') in ('NEED_MORE_EVIDENCE', 'NEED_REVISION'):
                all_need_more += 1
        all_errors.extend(p.get('errors', []))

    times = list(stage_times.values())
    avg_runtime = sum(times) / len(times) if times else 0

    return {
        'batch_id': batch_id,
        'total_projects': total,
        'success_count': success,
        'failed_count': failed,
        'partial_success_count': partial,
        'review_pending_count': sum(1 for p in projects if p.get('status') == 'REVIEW_PENDING'),
        'review_completed_count': sum(1 for p in projects if p.get('status') == 'REVIEW_COMPLETED'),
        'average_runtime_seconds': round(avg_runtime, 2),
        'total_review_items': len(all_review_items),
        'total_confirmed_items': all_confirmed,
        'total_candidate_items': all_candidate,
        'total_need_more_evidence_items': all_need_more,
        'total_errors': len(all_errors),
        'success_rate': round(success / total * 100, 1) if total else 0,
    }
