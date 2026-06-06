# -*- coding: utf-8 -*-
import json
import os
from collections import Counter
from pathlib import Path
from neo4j import GraphDatabase

ROOT = Path(__file__).resolve().parents[1]
MAPPING_PATH = ROOT / 'config' / 'source_type_mapping.json'
REPORT_PATH = ROOT / 'reports' / 'source_type_normalization_report.md'

NEO4J_URI = os.environ.get('NEO4J_URI', 'bolt://localhost:7687')
NEO4J_USER = os.environ.get('NEO4J_USER', 'neo4j')
NEO4J_PASSWORD = os.environ.get('NEO4J_PASSWORD', 'password')

with open(MAPPING_PATH, 'r', encoding='utf-8') as f:
    MAPPING = json.load(f)


def normalize_source_type(source_file: str) -> str:
    if not source_file:
        return 'UNKNOWN'
    for target, keywords in MAPPING.items():
        if target == 'UNKNOWN':
            continue
        if any(keyword in source_file for keyword in keywords):
            return target
    return 'UNKNOWN'


def main():
    driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))
    stats = Counter()
    total = 0
    no_source_file = 0
    with driver.session() as session:
        rows = session.run("MATCH ()-[r:RELATES_TO]->() RETURN id(r) AS rel_id, r.source_file AS source_file, r.source_type AS source_type").data()
        total = len(rows)
        for row in rows:
            rel_id = row['rel_id']
            source_file = row.get('source_file') or ''
            if not source_file:
                no_source_file += 1
            norm = normalize_source_type(source_file)
            stats[norm] += 1
            session.run("MATCH ()-[r:RELATES_TO]->() WHERE id(r) = $rel_id SET r.source_type_norm = $norm", rel_id=rel_id, norm=norm)
    driver.close()

    mapped_count = total - stats['UNKNOWN']
    unknown_count = stats['UNKNOWN']
    lines = [
        '# source_type 规范化报告',
        '',
        f'**总关系数**: {total}',
        f'**已映射数量**: {mapped_count}',
        f'**UNKNOWN 数量**: {unknown_count}',
        f'**无 source_file 数量**: {no_source_file}',
        '',
        '## source_type_norm 分布',
        '',
        '| source_type_norm | count |',
        '|------------------|-------|',
    ]
    for key, value in stats.most_common():
        lines.append(f'| {key} | {value} |')
    REPORT_PATH.write_text('\n'.join(lines), encoding='utf-8')
    print(json.dumps({'total': total, 'mapped_count': mapped_count, 'unknown_count': unknown_count, 'no_source_file': no_source_file, 'stats': dict(stats)}, ensure_ascii=False))


if __name__ == '__main__':
    main()
