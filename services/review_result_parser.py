# -*- coding: utf-8 -*-
import csv
import json
from pathlib import Path
from typing import List, Dict, Optional


ROOT = Path(__file__).resolve().parents[1]
INPUTS_DIR = ROOT / 'inputs'
OUTPUTS_DIR = ROOT / 'outputs'
BACKUPS_DIR = ROOT / 'backups'
V40_RESULTS = INPUTS_DIR / 'batch_results.json'


def parse_review_feedback_records(results_file: Path = V40_RESULTS) -> List[Dict]:
    """Parse review_results from V4.0 batch results into standardized feedback records."""
    OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)

    results = json.loads(results_file.read_text(encoding='utf-8'))
    records = []

    for project in results:
        project_id = project.get('project_id', '')
        project_name = project.get('project_name', '')
        case_id = project.get('case_id', project_id)

        for result in project.get('review_results', []):
            record = {
                'feedback_record_id': f"REC-{project_id}-{result.get('item_id', '')}",
                'project_id': project_id,
                'project_name': project_name,
                'case_id': case_id,
                'item_id': result.get('item_id', ''),
                'item_type': result.get('item_type', ''),
                'original_content': result.get('content', ''),
                'reviewed_content': result.get('revised_content') or result.get('content', ''),
                'evidence_text': result.get('evidence_text', ''),
                'source_file': result.get('source_file', ''),
                'priority': result.get('priority', ''),
                'review_decision': result.get('review_decision', ''),
                'final_status': result.get('final_status', ''),
                'reviewer_name': result.get('reviewer', {}).get('reviewer_name', ''),
                'reviewer_id': result.get('reviewer', {}).get('reviewer_id', ''),
                'review_time': result.get('review_time', ''),
                'review_comment': result.get('review_comment', ''),
                'evidence_status': result.get('evidence_status', ''),
                'risk_level_after_review': result.get('risk_level_after_review', ''),
                'need_kg_update': result.get('need_kg_update', False),
                'need_llm_context_update': result.get('need_llm_context_update', False),
                'need_design_parameter_update': result.get('need_design_parameter_update', False),
                'reviewed': True,
                'review_source': 'V4.0_offline_batch_review',
                'review_batch_id': 'V4-BATCH-001',
            }
            records.append(record)

    jsonl_path = OUTPUTS_DIR / 'review_feedback_records.jsonl'
    with jsonl_path.open('w', encoding='utf-8') as f:
        for r in records:
            f.write(json.dumps(r, ensure_ascii=False) + '\n')

    if records:
        csv_path = OUTPUTS_DIR / 'review_feedback_records.csv'
        with csv_path.open('w', newline='', encoding='utf-8-sig') as f:
            writer = csv.DictWriter(f, fieldnames=list(records[0].keys()))
            writer.writeheader()
            writer.writerows(records)

    return records


if __name__ == '__main__':
    count = len(parse_review_feedback_records())
    print(f"解析审查结果记录: {count} 条")
