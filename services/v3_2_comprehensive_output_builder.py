# -*- coding: utf-8 -*-
"""
V4.0 - V3.2 Adapter: comprehensive_output_builder
Copied from v3_2_design_assistant_joint_test/services/comprehensive_output_builder.py
"""
from typing import Dict, List


def build_comprehensive_output(
    case_id: str,
    parameter_completion: Dict,
    risk_analysis: Dict,
    measure_recommendation: Dict,
    monitoring_requirements: Dict,
    standard_constraints: Dict,
    evidence_pack: Dict,
    prompt_ready_text: str,
    limitations: List,
):
    review_requirements = sorted(set(
        parameter_completion.get('need_human_review', [])
        + risk_analysis.get('human_review_required', [])
        + measure_recommendation.get('human_review_required', [])
        + monitoring_requirements.get('human_review_required', [])
        + standard_constraints.get('human_review_required', [])
    ))
    return {
        'case_id': case_id,
        'kg_augmented_design_package': {
            'parameter_completion': parameter_completion,
            'risk_analysis': risk_analysis,
            'measure_recommendation': measure_recommendation,
            'monitoring_requirements': monitoring_requirements,
            'standard_constraints': standard_constraints,
            'evidence_pack': evidence_pack,
            'prompt_ready_text': prompt_ready_text,
        },
        'review_requirements': review_requirements,
        'limitations': limitations,
    }
