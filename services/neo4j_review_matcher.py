# -*- coding: utf-8 -*-
"""
Neo4j Review Feedback Matcher
Matches review feedback records to existing RELATES_TO relationships in Neo4j.
"""
import csv
import json
from pathlib import Path
from typing import List, Dict, Optional

ROOT = Path(__file__).resolve().parents[1]
OUTPUTS_DIR = ROOT / 'outputs'


def _match_score(record: Dict, rel: Dict) -> float:
    """Calculate match confidence score between a feedback record and a relationship."""
    score = 0.0
    reasons = []

    # Strategy 1: source_unit_id exact match (weight: 1.0)
    if record.get('item_id') and rel.get('source_unit_id'):
        if record['item_id'] == rel['source_unit_id']:
            score += 1.0
            reasons.append('source_unit_id_exact')

    # Strategy 2: source_file + evidence_text exact match (weight: 0.9)
    rec_ev = (record.get('evidence_text') or '').strip()
    rec_src = (record.get('source_file') or '').strip()
    rel_ev = (rel.get('evidence_text') or '').strip()
    rel_src = (rel.get('source_file') or '').strip()
    if rec_ev and rec_src and rec_ev == rel_ev and rec_src == rel_src:
        score += 0.9
        reasons.append('source_file+evidence_exact')

    # Strategy 3: evidence_text exact match (weight: 0.7)
    elif rec_ev and rec_ev == rel_ev:
        score += 0.7
        reasons.append('evidence_text_exact')

    # Strategy 4: content/head+relation+tail match (weight: 0.5)
    rec_content = (record.get('original_content') or '').strip()
    rel_head = (rel.get('head') or '').strip()
    rel_rel = (rel.get('relation_cn') or '').strip()
    rel_tail = (rel.get('tail') or '').strip()
    rec_priority = record.get('priority', '').strip()
    rel_priority = rel.get('priority', '').strip()
    if rec_content:
        # Check if key parts appear in the content
        content_lower = rec_content.lower()
        if rel_head and rel_head in content_lower:
            score += 0.2
            reasons.append('head_in_content')
        if rel_rel and rel_rel in content_lower:
            score += 0.2
            reasons.append('relation_in_content')
        if rel_tail and rel_tail in content_lower:
            score += 0.2
            reasons.append('tail_in_content')
    if rec_priority and rel_priority and rec_priority == rel_priority:
        score += 0.1
        reasons.append('priority_match')

    return min(score, 1.0), reasons


def match_feedback_to_relationships(
    feedback_file: Path = None,
    snapshot_file: Path = None,
) -> Dict:
    """
    Match feedback records to Neo4j relationships using multi-strategy matching.
    Returns matched, unmatched, and multiple-matched records.
    """
    if feedback_file is None:
        feedback_file = OUTPUTS_DIR / 'review_feedback_records.jsonl'
    if snapshot_file is None:
        snapshot_file = ROOT / 'backups' / 'neo4j_relationship_backup_before_review_write.jsonl'

    # Load feedback records
    feedback_records = []
    with feedback_file.open(encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if line:
                feedback_records.append(json.loads(line))

    # Load relationship snapshot
    relationships = []
    if snapshot_file.exists():
        with snapshot_file.open(encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if line:
                    relationships.append(json.loads(line))

    matched = []
    unmatched = []
    multiple_matched = []
    low_confidence = []
    all_results = []

    for record in feedback_records:
        candidates = []
        for rel in relationships:
            score, reasons = _match_score(record, rel)
            if score > 0:
                candidates.append({
                    'relationship_id': str(rel.get('relationship_id', '')),
                    'score': score,
                    'reasons': reasons,
                    'relationship': rel,
                })

        if not candidates:
            unmatched.append({**record, 'match_status': 'UNMATCHED', 'match_strategy_used': 'none'})
            all_results.append({
                **record,
                'match_status': 'UNMATCHED',
                'match_strategy_used': 'none',
                'matched_relationship_id': '',
                'match_confidence': 0.0,
                'unmatched_reason': 'No relationship matched',
            })
        elif len(candidates) == 1:
            best = candidates[0]
            result = {
                **record,
                'match_status': 'MATCHED',
                'matched_relationship_id': best['relationship_id'],
                'match_strategy_used': '+'.join(best['reasons']),
                'match_confidence': best['score'],
            }
            if best['score'] < 0.4:
                low_confidence.append(result)
            matched.append(result)
            all_results.append(result)
        else:
            # Multiple candidates - take the best one
            candidates.sort(key=lambda x: x['score'], reverse=True)
            best = candidates[0]
            multiple_matched.append({
                **record,
                'match_status': 'MULTIPLE_MATCHED',
                'matched_relationship_id': best['relationship_id'],
                'match_strategy_used': '+'.join(best['reasons']),
                'match_confidence': best['score'],
                'alternate_matches': [c['relationship_id'] for c in candidates[1:]],
            })
            all_results.append({
                **record,
                'match_status': 'MULTIPLE_MATCHED',
                'matched_relationship_id': best['relationship_id'],
                'match_strategy_used': best['reasons'][0] if best['reasons'] else 'multiple',
                'match_confidence': best['score'],
            })

    # Save results
    OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)

    matched_path = OUTPUTS_DIR / 'review_feedback_matched.jsonl'
    with matched_path.open('w', encoding='utf-8') as f:
        for r in matched + low_confidence:
            f.write(json.dumps(r, ensure_ascii=False) + '\n')

    unmatched_path = OUTPUTS_DIR / 'review_feedback_unmatched.jsonl'
    with unmatched_path.open('w', encoding='utf-8') as f:
        for r in unmatched + multiple_matched:
            f.write(json.dumps(r, ensure_ascii=False) + '\n')

    return {
        'total': len(feedback_records),
        'matched': len(matched),
        'low_confidence': len(low_confidence),
        'multiple_matched': len(multiple_matched),
        'unmatched': len(unmatched),
        'matched_records': matched + low_confidence,
        'unmatched_records': unmatched + multiple_matched,
    }


if __name__ == '__main__':
    result = match_feedback_to_relationships()
    print(f"匹配完成: {result['total']} 条反馈, 匹配 {result['matched']} 条, 未匹配 {result['unmatched']} 条")
