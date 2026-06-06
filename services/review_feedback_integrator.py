# -*- coding: utf-8 -*-
import json
from pathlib import Path
from typing import Any, Dict, List

ROOT = Path(__file__).resolve().parents[1]
V32_FILE = ROOT.parent / 'v3_2_design_assistant_joint_test' / 'outputs' / 'joint_test_results.json'
REVIEWED_JSON = ROOT / 'outputs' / 'reviewed_kg_augmented_context.json'
REVIEWED_MD = ROOT / 'outputs' / 'reviewed_kg_augmented_context.md'

FINAL_STATUS_MAP = {
    'APPROVE': 'CONFIRMED',
    'CONFIRMED': 'CONFIRMED',
    'REJECT': 'REJECTED',
    'REVISE': 'NEED_REVISION',
    'KEEP_AS_CANDIDATE': 'CANDIDATE',
    'REQUIRE_MORE_EVIDENCE': 'NEED_MORE_EVIDENCE',
    'ESCALATE': 'NEED_MORE_EVIDENCE',
}

ITEM_TYPE_MAP = {
    'PARAMETER_COMPLETION': '设计参数补全',
    'RISK_ANALYSIS': '风险分析',
    'MEASURE_RECOMMENDATION': '措施推荐',
    'MONITORING_REQUIREMENT': '监测要求',
    'STANDARD_CONSTRAINT': '规范约束',
    'CANDIDATE_RISK': '候选风险',
    'LIMITATION': '局限性说明',
    'EVIDENCE_INSUFFICIENT': '证据不足',
    'NEED_HUMAN_JUDGEMENT': '需人工判断',
}


def _build_review_result_map(review_results: List[Dict]) -> Dict[str, Dict]:
    return {r.get('item_id', ''): r for r in review_results}


def _update_item(item: Dict, result: Dict) -> Dict:
    final_status = FINAL_STATUS_MAP.get(result.get('review_decision', ''), result.get('final_status', ''))
    return {
        'original_content': item.get('content', ''),
        'reviewed_content': result.get('revised_content') or item.get('content', ''),
        'review_decision': result.get('review_decision', ''),
        'final_status': final_status,
        'reviewer_comment': result.get('review_comment', ''),
        'reviewer_name': result.get('reviewer', {}).get('reviewer_name', ''),
        'review_time': result.get('review_time', ''),
        'evidence_text': item.get('evidence_text', ''),
        'source_file': item.get('source_file', ''),
        'priority': item.get('priority', ''),
        'item_type': item.get('item_type', ''),
        'evidence_status': result.get('evidence_status', ''),
    }


def integrate_review_feedback(
    v32_file: Path = V32_FILE,
    completed_file: Path = None,
    output_json: Path = REVIEWED_JSON,
    output_md: Path = REVIEWED_MD,
) -> List[Dict]:
    if completed_file is None:
        completed_file = ROOT / 'outputs' / 'review_results_completed.json'

    v32_results = json.loads(v32_file.read_text(encoding='utf-8'))
    completed_tasks = json.loads(completed_file.read_text(encoding='utf-8'))

    task_map = {t['source_case_id']: t for t in completed_tasks}
    reviewed_cases = []

    for case in v32_results:
        case_id = case.get('case_id', '')
        task = task_map.get(case_id, {})

        # Build review result map from task's review_results
        result_map = _build_review_result_map(task.get('review_results', []))

        def find_result_for(item_content, items_list):
            for it in items_list:
                if it.get('content', '') == item_content or it.get('item_id', '') in item_content:
                    return result_map.get(it.get('item_id', ''), {})
            return {}

        # Update design_parameter_completion
        updated_params = []
        for mp in case.get('design_parameter_completion', {}).get('missing_parameters', []):
            item_id = f"{case_id}-MP-{mp.get('parameter_key', 'param')}"
            result = result_map.get(item_id, {})
            updated_params.append({
                **_update_item({'content': mp.get('note', ''), 'evidence_text': '', 'source_file': '', 'priority': '', 'item_type': 'PARAMETER_COMPLETION'}, result),
                'parameter_name': mp.get('parameter_name', ''),
                'parameter_key': mp.get('parameter_key', ''),
                'status': mp.get('status', ''),
            })

        # Update risk_analysis
        updated_confirmed_risks = []
        for cr in case.get('risk_analysis', {}).get('confirmed_risks', []):
            item_id = f"{case_id}-ESC-001"
            result = result_map.get(item_id, {})
            summary = cr.get('summary', {})
            updated_confirmed_risks.append({
                **_update_item({'content': cr.get('risk_category', ''), 'item_type': 'RISK_ANALYSIS',
                               'evidence_text': summary.get('evidence_text', ''),
                               'source_file': summary.get('source_file', ''),
                               'priority': summary.get('priority', '')}, result),
                'risk_category': cr.get('risk_category', ''),
            })
        updated_candidate_risks = []
        for cr in case.get('risk_analysis', {}).get('candidate_risks', []):
            item_id = f"{case_id}-CR-001"
            result = result_map.get(item_id, {})
            summary = cr.get('summary', '')
            if isinstance(summary, dict):
                ev_text = summary.get('evidence_text', '')
                src_file = summary.get('source_file', '')
                pri = summary.get('priority', '')
            else:
                ev_text = ''
                src_file = ''
                pri = ''
            updated_candidate_risks.append({
                **_update_item({'content': cr.get('risk_category', ''), 'item_type': 'CANDIDATE_RISK',
                               'evidence_text': ev_text,
                               'source_file': src_file,
                               'priority': pri}, result),
                'risk_category': cr.get('risk_category', ''),
            })

        # Update measure_recommendation
        updated_measures = []
        for mr in case.get('measure_recommendation', {}).get('recommended_measures', []):
            item_id = f"{case_id}-MR-{mr.get('measure_type', 'measure')}"
            result = result_map.get(item_id, {})
            updated_measures.append({
                **_update_item({'content': mr.get('measure', ''), 'evidence_text': mr.get('source_file', ''), 'source_file': mr.get('source_file', ''), 'priority': mr.get('priority', ''), 'item_type': 'MEASURE_RECOMMENDATION'}, result),
                'measure_type': mr.get('measure_type', ''),
                'measure': mr.get('measure', ''),
            })

        # Update limitations with review
        updated_limitations = []
        for lim in case.get('limitations', []):
            item_id_prefix = next((i.get('item_id', '') for i in result_map.keys() if lim in i), '')
            result = result_map.get(item_id_prefix, {})
            updated_limitations.append({
                **_update_item({'content': lim, 'evidence_text': '', 'source_file': '', 'priority': '', 'item_type': 'LIMITATION'}, result),
                'original_limitation': lim,
            })

        # Update human_review_required with review
        updated_hr = []
        for hr in case.get('human_review_required', []):
            item_id_prefix = next((i.get('item_id', '') for i in result_map.keys() if hr in i), '')
            result = result_map.get(item_id_prefix, {})
            updated_hr.append({
                **_update_item({'content': hr, 'evidence_text': '', 'source_file': '', 'priority': '', 'item_type': 'NEED_HUMAN_JUDGEMENT'}, result),
                'original_hr': hr,
            })

        reviewer_info = task.get('reviewer', {})
        review_time = task.get('review_time', '')

        reviewed_case = {
            **case,
            'review_info': {
                'review_case_id': task.get('review_case_id', ''),
                'reviewer_id': reviewer_info.get('reviewer_id', ''),
                'reviewer_name': reviewer_info.get('reviewer_name', ''),
                'role': reviewer_info.get('role', ''),
                'review_time': review_time,
                'case_level_comment': task.get('case_level_comment', ''),
                'case_final_decision': task.get('case_final_decision', ''),
            },
            'design_parameter_completion_reviewed': {
                'missing_parameters_reviewed': updated_params,
            },
            'risk_analysis_reviewed': {
                'confirmed_risks_reviewed': updated_confirmed_risks,
                'candidate_risks_reviewed': updated_candidate_risks,
            },
            'measure_recommendation_reviewed': {
                'recommended_measures_reviewed': updated_measures,
            },
            'limitations_reviewed': updated_limitations,
            'human_review_required_reviewed': updated_hr,
        }
        reviewed_cases.append(reviewed_case)

    REVIEWED_JSON.parent.mkdir(parents=True, exist_ok=True)
    REVIEWED_JSON.write_text(json.dumps(reviewed_cases, ensure_ascii=False, indent=2), encoding='utf-8')

    # Markdown version
    md_lines = ['# 审查后知识增强上下文', '']
    for c in reviewed_cases:
        ri = c.get('review_info', {})
        md_lines.extend([
            f"## {c['case_id']} - {c['case_name']}",
            '',
            f"- 审查者: {ri.get('reviewer_name', '未审查')}",
            f"- 审查时间: {ri.get('review_time', '待审查')}",
            f"- 审查意见: {ri.get('case_level_comment', '')}",
            '',
            '### 设计参数补全（审查后）',
        ])
        for p in c.get('design_parameter_completion_reviewed', {}).get('missing_parameters_reviewed', []):
            md_lines.append(f"- [{p.get('final_status', '')}] {p.get('parameter_name', '')}: {p.get('original_content', '')}")
            if p.get('reviewer_comment'):
                md_lines.append(f"  - 审查意见: {p.get('reviewer_comment', '')}")
        md_lines.extend(['', '### 风险分析（审查后）'])
        for r in c.get('risk_analysis_reviewed', {}).get('confirmed_risks_reviewed', []):
            md_lines.append(f"- [{r.get('final_status', '')}] {r.get('risk_category', '')}")
        md_lines.extend(['', '### 候选风险（审查后）'])
        for r in c.get('risk_analysis_reviewed', {}).get('candidate_risks_reviewed', []):
            md_lines.append(f"- [{r.get('final_status', '')}] {r.get('risk_category', '')}")
        md_lines.extend(['', '### 局限性（审查后）'])
        for lim in c.get('limitations_reviewed', []):
            md_lines.append(f"- [{lim.get('final_status', '')}] {lim.get('original_limitation', '')}")
            if lim.get('reviewer_comment'):
                md_lines.append(f"  - 审查意见: {lim.get('reviewer_comment', '')}")
        md_lines.append('')

    REVIEWED_MD.write_text('\n'.join(md_lines), encoding='utf-8')
    return reviewed_cases


if __name__ == '__main__':
    count = len(integrate_review_feedback())
    print(f"审查结果回写完成: {count} 个案例")
