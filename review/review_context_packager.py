# -*- coding: utf-8 -*-
"""
V4.0 - V3.3 Adapter: reviewed_context_packager
Adapted from v3_3_human_review_workflow/services/reviewed_context_packager.py
"""
import json
from pathlib import Path
from typing import Dict, List


def package_reviewed_context_for_project(
    analysis_result: Dict,
    review_results: List[Dict],
    output_dir: Path,
) -> Dict:
    case_id = analysis_result.get('case_id', analysis_result.get('project_id', ''))
    pkg = analysis_result.get('kg_augmented_design_package', {})

    confirmed = []
    candidate = []
    need_more = []

    for r in review_results:
        fs = r.get('final_status', '')
        item = {
            'item_id': r.get('item_id', ''),
            'item_type': r.get('item_type', ''),
            'content': r.get('content', ''),
            'evidence_text': r.get('evidence_text', ''),
            'source_file': r.get('source_file', ''),
            'priority': r.get('priority', ''),
            'review_decision': r.get('review_decision', ''),
            'final_status': fs,
            'reviewer_comment': r.get('review_comment', ''),
            'reviewer_name': r.get('reviewer', {}).get('reviewer_name', ''),
            'review_time': r.get('review_time', ''),
        }
        if fs == 'CONFIRMED':
            confirmed.append(item)
        elif fs == 'CANDIDATE':
            candidate.append(item)
        elif fs in ('NEED_MORE_EVIDENCE', 'NEED_REVISION'):
            need_more.append(item)

    # Build reviewed prompt text
    lines = [
        f'=== {case_id} 审查后上下文 ===',
        f'审查者: {review_results[0].get("reviewer", {}).get("reviewer_name", "未审查") if review_results else "未审查"}',
        f'审查时间: {review_results[0].get("review_time", "") if review_results else ""}',
        '',
        '【已确认知识】',
    ]
    for c in confirmed[:8]:
        lines.append(f"- [{c['final_status']}] {c['content']} | 来源: {c['source_file']} | 证据: {c['evidence_text']} | 意见: {c['reviewer_comment']}")
    lines.extend(['', '【候选知识（需进一步验证）】'])
    for c in candidate[:4]:
        lines.append(f"- [{c['final_status']}] {c['content']} | 来源: {c['source_file']}")
    lines.extend(['', '【需补充证据项（不得在设计报告中直接引用）】'])
    for n in need_more[:6]:
        lines.append(f"- [{n['final_status']}] {n['content']} | 意见: {n['reviewer_comment']}")
    lines.extend(['', '=== 使用限制 ===', '标注为 NEED_MORE_EVIDENCE 的内容不得在设计报告中直接引用。'])

    reviewed_text = '\n'.join(lines)

    output = {
        'project_id': case_id,
        'confirmed_knowledge': confirmed,
        'candidate_knowledge': candidate,
        'need_more_evidence_items': need_more,
        'reviewed_prompt_ready_text': reviewed_text,
        'review_summary': {
            'total_items': len(review_results),
            'confirmed_count': len(confirmed),
            'candidate_count': len(candidate),
            'need_more_count': len(need_more),
            'reviewer_name': review_results[0].get('reviewer', {}).get('reviewer_name', '') if review_results else '',
            'review_time': review_results[0].get('review_time', '') if review_results else '',
        },
    }

    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / 'reviewed_prompt_context.json').write_text(
        json.dumps(output, ensure_ascii=False, indent=2), encoding='utf-8')
    (output_dir / 'reviewed_prompt_context.md').write_text(reviewed_text, encoding='utf-8')

    return output
