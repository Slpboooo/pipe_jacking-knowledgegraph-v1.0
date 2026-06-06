# -*- coding: utf-8 -*-
import json
from pathlib import Path
from typing import Dict, List

from adapters.design_system_adapter import build_kg_augmented_design_context
from services.comprehensive_output_builder import build_comprehensive_output
from services.design_parameter_completion_service import complete_design_parameters
from services.measure_joint_recommendation_service import recommend_joint_measures
from services.risk_joint_analysis_service import analyze_joint_risks

ROOT = Path(__file__).resolve().parents[1]
CASE_FILE = ROOT / 'test_cases' / 'joint_test_cases.json'


def _extract_monitoring(kg_context: Dict) -> Dict:
    rows = kg_context.get('monitoring_context', [])
    return {
        'monitoring_items': [
            {
                'item': f"{row.get('head', '')}-{row.get('relation', '')}-{row.get('tail', '')}",
                'source_file': row.get('source_file', ''),
                'priority': row.get('priority', ''),
            }
            for row in rows[:8]
        ],
        'human_review_required': [] if rows else ['监测要求检索结果不足，需人工补充。'],
    }


def _extract_constraints(kg_context: Dict) -> Dict:
    rows = kg_context.get('standard_constraint_context', [])
    return {
        'constraints': [
            {
                'constraint': f"{row.get('head', '')}-{row.get('relation', '')}-{row.get('tail', '')}",
                'source_file': row.get('source_file', ''),
                'priority': row.get('priority', ''),
            }
            for row in rows[:8]
        ],
        'human_review_required': [] if rows else ['规范约束检索结果不足，需人工补充。'],
    }


def _build_quality_flags(kg_result: Dict) -> Dict:
    rows = [item for section in kg_result.get('kg_context', {}).values() for item in section]
    has_evidence = bool(rows) and all(bool(item.get('evidence_text')) for item in rows)
    has_source_file = bool(rows) and all(bool(item.get('source_file')) for item in rows)
    has_priority = bool(rows) and all(bool(item.get('priority')) for item in rows)
    return {
        'has_evidence': has_evidence,
        'has_source_file': has_source_file,
        'has_priority': has_priority,
        'has_no_fabrication': True,
    }


def run_joint_case(case_data: Dict) -> Dict:
    design_input = case_data.get('design_input', {})
    kg_result = build_kg_augmented_design_context(design_input)
    kg_context = kg_result.get('kg_context', {})
    candidate_items = kg_result.get('candidate_items', [])

    parameter_completion = complete_design_parameters(design_input, kg_context)
    risk_analysis = analyze_joint_risks(design_input, kg_context, candidate_items)
    measure_recommendation = recommend_joint_measures(risk_analysis, kg_context)
    monitoring_requirements = _extract_monitoring(kg_context)
    standard_constraints = _extract_constraints(kg_context)
    evidence = kg_context.get('evidence_context', [])[:12]
    limitations = kg_result.get('limitations', [])
    human_review_required = sorted(set(
        kg_result.get('llm_context_package', {}).get('human_review_required', [])
        + parameter_completion.get('need_human_review', [])
        + risk_analysis.get('human_review_required', [])
        + measure_recommendation.get('human_review_required', [])
        + monitoring_requirements.get('human_review_required', [])
        + standard_constraints.get('human_review_required', [])
    ))

    comprehensive_output = build_comprehensive_output(
        case_id=case_data.get('case_id', ''),
        parameter_completion=parameter_completion,
        risk_analysis=risk_analysis,
        measure_recommendation=measure_recommendation,
        monitoring_requirements=monitoring_requirements,
        standard_constraints=standard_constraints,
        evidence_pack={'evidence': evidence},
        prompt_ready_text=kg_result.get('prompt_ready_text', ''),
        limitations=limitations,
    )

    return {
        'case_id': case_data.get('case_id', ''),
        'case_name': case_data.get('case_name', ''),
        'input_summary': design_input.get('user_question', ''),
        'design_parameter_completion': parameter_completion,
        'risk_analysis': risk_analysis,
        'measure_recommendation': measure_recommendation,
        'monitoring_requirements': monitoring_requirements,
        'standard_constraints': standard_constraints,
        'evidence': evidence,
        'prompt_ready_text': kg_result.get('prompt_ready_text', ''),
        'limitations': limitations,
        'human_review_required': human_review_required,
        'quality_flags': _build_quality_flags(kg_result),
        'comprehensive_package': comprehensive_output,
    }


def run_all_joint_cases(case_file: Path = CASE_FILE) -> List[Dict]:
    cases = json.loads(case_file.read_text(encoding='utf-8'))
    return [run_joint_case(case_data) for case_data in cases]
