# -*- coding: utf-8 -*-
"""
V4.0 - V3.1 Adapter: kg_design_integration_api
Copied from v3_1_design_system_integration/api/kg_design_integration_api.py
"""
from adapters.v3_1_design_system_adapter import build_kg_augmented_design_context


def get_kg_context(design_input):
    return build_kg_augmented_design_context(design_input)


def get_risk_context(design_input):
    return build_kg_augmented_design_context(design_input).get('kg_context', {}).get('risk_context', [])


def get_measure_context(design_input):
    return build_kg_augmented_design_context(design_input).get('kg_context', {}).get('measure_context', [])


def get_standard_constraint_context(design_input):
    return build_kg_augmented_design_context(design_input).get('kg_context', {}).get('standard_constraint_context', [])


def get_monitoring_context(design_input):
    return build_kg_augmented_design_context(design_input).get('kg_context', {}).get('monitoring_context', [])


def get_llm_prompt_context(design_input):
    return build_kg_augmented_design_context(design_input).get('prompt_ready_text', '')
