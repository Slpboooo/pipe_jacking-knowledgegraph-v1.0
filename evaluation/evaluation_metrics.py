# -*- coding: utf-8 -*-
from typing import Dict, List


def _safe_rate(numerator: float, denominator: float) -> float:
    if denominator == 0:
        return 0.0
    return round(numerator / denominator, 4)


def calculate_metrics(results: List[Dict]) -> Dict:
    case_count = len(results)
    success_count = sum(1 for item in results if item.get('prompt_ready_text'))
    prompt_count = sum(1 for item in results if item.get('prompt_ready_text'))

    all_evidence = [e for item in results for e in item.get('evidence', [])]
    evidence_with_text = sum(1 for e in all_evidence if e.get('evidence_text'))
    evidence_with_source = sum(1 for e in all_evidence if e.get('source_file'))
    evidence_with_priority = sum(1 for e in all_evidence if e.get('priority'))

    parameter_ok = sum(1 for item in results if item.get('design_parameter_completion', {}).get('missing_parameters') is not None)
    risk_ok = sum(1 for item in results if item.get('risk_analysis', {}).get('confirmed_risks') is not None)
    measure_ok = sum(1 for item in results if item.get('measure_recommendation', {}).get('recommended_measures') is not None)
    monitoring_ok = sum(1 for item in results if item.get('monitoring_requirements', {}).get('monitoring_items') is not None)
    constraint_ok = sum(1 for item in results if item.get('standard_constraints', {}).get('constraints') is not None)

    no_fabrication_ok = sum(1 for item in results if item.get('quality_flags', {}).get('has_no_fabrication'))
    human_review_ok = sum(1 for item in results if item.get('human_review_required'))
    limitations_ok = sum(1 for item in results if item.get('limitations') or item.get('human_review_required'))

    return {
        'case_success_rate': _safe_rate(success_count, case_count),
        'evidence_coverage_rate': _safe_rate(evidence_with_text, len(all_evidence)),
        'source_file_coverage_rate': _safe_rate(evidence_with_source, len(all_evidence)),
        'priority_coverage_rate': _safe_rate(evidence_with_priority, len(all_evidence)),
        'parameter_completion_coverage': _safe_rate(parameter_ok, case_count),
        'risk_recall_coverage': _safe_rate(risk_ok, case_count),
        'measure_recommendation_coverage': _safe_rate(measure_ok, case_count),
        'monitoring_coverage': _safe_rate(monitoring_ok, case_count),
        'standard_constraint_coverage': _safe_rate(constraint_ok, case_count),
        'no_fabrication_rate': _safe_rate(no_fabrication_ok, case_count),
        'human_review_flag_rate': _safe_rate(human_review_ok, case_count),
        'limitation_generation_rate': _safe_rate(limitations_ok, case_count),
        'case_count': case_count,
        'success_count': success_count,
        'prompt_count': prompt_count,
    }
