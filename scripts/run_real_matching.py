# -*- coding: utf-8 -*-
"""
Step 5: Optimized matching between feedback records and real Neo4j RELATES_TO relationships
"""
import json
from pathlib import Path
import os

ROOT = Path(__file__).resolve().parents[1]
V41_ROOT = ROOT.parent  # project root
OUTPUTS_DIR = ROOT / 'outputs'
REPORTS_DIR = ROOT / 'reports'
OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)
REPORTS_DIR.mkdir(parents=True, exist_ok=True)


def _get_driver():
    from neo4j import GraphDatabase
    password = os.environ.get('NEO4J_PASSWORD', '')
    return GraphDatabase.driver('bolt://localhost:7687', auth=('neo4j', password))


def _score(record: dict, rel: dict) -> tuple:
    """Return (score, strategy)"""
    rec_ev = (record.get('evidence_text') or '').strip()
    rec_src = (record.get('source_file') or '').strip()
    rec_head = (record.get('original_content') or '').strip()
    rel_ev = (rel.get('evidence_text') or '').strip()
    rel_src = rel.get('source_file', '').strip()
    rel_head = rel.get('head', '').strip()
    rel_tail = rel.get('tail', '').strip()
    rel_rel = rel.get('relation_cn', '').strip()
    rec_priority = record.get('priority', '').strip()

    # Strategy 1: source_file + evidence_text exact (weight 1.0)
    if rec_src and rec_ev and rec_src == rel_src and rec_ev == rel_ev and rec_src != '(离线批处理模拟数据)':
        return 1.0, 'source_file+evidence_exact'

    # Strategy 2: evidence_text exact (weight 0.8) - only if not mock
    if rec_ev and rec_ev == rel_ev and '(离线批处理模拟数据)' not in rec_src and rec_src != '(离线批处理模拟数据)':
        return 0.8, 'evidence_text_exact'

    # Strategy 3: evidence_text prefix match (weight 0.6)
    if rec_ev and rel_ev and len(rec_ev) >= 10 and len(rel_ev) >= 10:
        prefix = rec_ev[:50]
        if prefix in rel_ev or rel_ev[:50] in rec_ev:
            return 0.6, 'evidence_text_prefix_match'

    # Strategy 4: source_file exact match (weight 0.5) - skip mock data
    if rec_src and rec_src == rel_src and rec_src != '(离线批处理模拟数据)':
        return 0.5, 'source_file_exact'

    # Strategy 5: head+relation+tail exact (weight 0.4)
    if rec_head and rel_head and rel_tail:
        h_in = any(part.strip() in rec_head for part in [rel_head, rel_tail] if len(part) > 2)
        r_in = rel_rel and len(rel_rel) > 1 and rel_rel in rec_head
        t_in = rel_tail and len(rel_tail) > 1 and rel_tail in rec_head
        matches = sum([h_in, r_in, t_in])
        if matches >= 2:
            return 0.4, 'head_relation_tail_partial'

    # Strategy 6: content contains head+tail (weight 0.3)
    if rec_head and rel_head and rel_tail:
        if rel_head in rec_head and rel_tail in rec_head:
            return 0.3, 'head_tail_in_content'

    return 0.0, 'none'


def run_matching():
    # Load feedback records from V4.1
    feedback_file = V41_ROOT / 'v4_1_review_feedback_to_neo4j' / 'outputs' / 'review_feedback_records.jsonl'
    records = []
    with feedback_file.open(encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if line:
                records.append(json.loads(line))

    print(f"加载审查记录: {len(records)} 条")

    # Load real Neo4j relationships
    driver = _get_driver()
    rels = []
    with driver.session() as session:
        result = session.run("""
            MATCH (a)-[r:RELATES_TO]->(b)
            RETURN id(r) AS rel_id,
                   a.name AS head, r.relation_cn AS relation_cn, b.name AS tail,
                   r.source_unit_id AS source_unit_id, r.source_file AS source_file,
                   r.evidence_text AS evidence_text, r.priority AS priority,
                   r.category AS category, r.confidence AS confidence
        """)
        for row in result:
            rels.append(dict(row))
    driver.close()
    print(f"加载 Neo4j 关系: {len(rels)} 条")

    matched, unmatched = [], []
    match_details = []

    for record in records:
        rec_ev = (record.get('evidence_text') or '').strip()
        rec_src = (record.get('source_file') or '').strip()

        # Skip mock-only records (no evidence and source is mock)
        if not rec_ev and rec_src == '(离线批处理模拟数据)':
            unmatched.append({
                **record,
                'match_status': 'UNMATCHED',
                'matched_relationship_id': '',
                'match_strategy_used': 'none',
                'match_confidence': 0.0,
                'unmatched_reason': '来源为离线模拟数据，无真实Neo4j匹配',
            })
            continue

        candidates = []
        for rel in rels:
            score, strategy = _score(record, rel)
            if score > 0:
                candidates.append({
                    'rel_id': str(rel['rel_id']),
                    'score': score,
                    'strategy': strategy,
                    'rel': rel,
                })

        if not candidates:
            unmatched.append({
                **record,
                'match_status': 'UNMATCHED',
                'matched_relationship_id': '',
                'match_strategy_used': 'none',
                'match_confidence': 0.0,
                'unmatched_reason': '无匹配关系',
            })
        elif len(candidates) == 1:
            c = candidates[0]
            matched.append({
                **record,
                'match_status': 'MATCHED',
                'matched_relationship_id': c['rel_id'],
                'match_strategy_used': c['strategy'],
                'match_confidence': c['score'],
            })
            match_details.append({
                'feedback_record_id': record.get('feedback_record_id'),
                'rel_id': c['rel_id'],
                'strategy': c['strategy'],
                'score': c['score'],
            })
        else:
            candidates.sort(key=lambda x: x['score'], reverse=True)
            best = candidates[0]
            matched.append({
                **record,
                'match_status': 'MULTIPLE_MATCHED',
                'matched_relationship_id': best['rel_id'],
                'match_strategy_used': best['strategy'],
                'match_confidence': best['score'],
                'alternate_matches': [str(c['rel_id']) for c in candidates[1:5]],
            })

    # Save results
    matched_path = OUTPUTS_DIR / 'real_neo4j_matched_records.jsonl'
    unmatched_path = OUTPUTS_DIR / 'real_neo4j_unmatched_records.jsonl'
    details_path = OUTPUTS_DIR / 'real_neo4j_match_details.jsonl'

    with matched_path.open('w', encoding='utf-8') as f:
        for r in matched:
            f.write(json.dumps(r, ensure_ascii=False) + '\n')

    with unmatched_path.open('w', encoding='utf-8') as f:
        for r in unmatched:
            f.write(json.dumps(r, ensure_ascii=False) + '\n')

    with details_path.open('w', encoding='utf-8') as f:
        for r in match_details:
            f.write(json.dumps(r, ensure_ascii=False) + '\n')

    # Generate report
    lines = [
        '# V4.1b 真实 Neo4j 匹配报告',
        '',
        f'审查记录总数: {len(records)}',
        f'Neo4j 关系总数: {len(rels)}',
        '',
        '## 匹配结果',
        f'- MATCHED: {len([r for r in matched if r["match_status"] == "MATCHED"])}',
        f'- MULTIPLE_MATCHED: {len([r for r in matched if r["match_status"] == "MULTIPLE_MATCHED"])}',
        f'- UNMATCHED: {len(unmatched)}',
        '',
        '## 匹配策略分布',
    ]

    strategy_dist = {}
    for r in matched:
        s = r.get('match_strategy_used', 'none')
        strategy_dist[s] = strategy_dist.get(s, 0) + 1
    for k, v in sorted(strategy_dist.items()):
        lines.append(f'- {k}: {v}')

    lines.extend(['', '## 置信度分布'])
    conf_dist = {'>=0.9': 0, '>=0.5': 0, '>=0.3': 0, '<0.3': 0}
    for r in matched:
        c = r.get('match_confidence', 0)
        if c >= 0.9: conf_dist['>=0.9'] += 1
        elif c >= 0.5: conf_dist['>=0.5'] += 1
        elif c >= 0.3: conf_dist['>=0.3'] += 1
        else: conf_dist['<0.3'] += 1
    for k, v in sorted(conf_dist.items()):
        lines.append(f'- {k}: {v}')

    lines.extend(['', '## 匹配详情（前 20 条）'])
    for r in matched[:20]:
        lines.append(f"- [{r['match_confidence']:.2f}] {r['match_strategy_used']}: {r.get('feedback_record_id', '')} → {r.get('matched_relationship_id', '')}")

    (REPORTS_DIR / 'real_neo4j_match_report.md').write_text('\n'.join(lines), encoding='utf-8')

    result = {
        'total_records': len(records),
        'total_rels': len(rels),
        'matched': len(matched),
        'unmatched': len(unmatched),
        'matched_list': matched,
        'unmatched_list': unmatched,
    }
    print(f"匹配完成: {len(matched)} 匹配, {len(unmatched)} 未匹配")
    return result


if __name__ == '__main__':
    run_matching()
