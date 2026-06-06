# -*- coding: utf-8 -*-
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from adapters.design_system_adapter import build_kg_augmented_design_context

examples = json.loads((ROOT / 'examples' / 'design_system_inputs.json').read_text(encoding='utf-8'))
result = build_kg_augmented_design_context(examples[0])
print(json.dumps({
    'project_id': result.get('project_id'),
    'task_type': result.get('task_type'),
    'risk_count': len(result.get('kg_context', {}).get('risk_context', [])),
    'measure_count': len(result.get('kg_context', {}).get('measure_context', [])),
    'evidence_count': len(result.get('kg_context', {}).get('evidence_context', [])),
    'prompt_ready_text': bool(result.get('prompt_ready_text')),
    'limitations_count': len(result.get('limitations', []))
}, ensure_ascii=False))
