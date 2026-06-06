# -*- coding: utf-8 -*-
"""
Step 4: Check Neo4j relationship property completeness
"""
import json
from pathlib import Path
import os

ROOT = Path(__file__).resolve().parents[1]
REPORTS_DIR = ROOT / 'reports'
REPORTS_DIR.mkdir(parents=True, exist_ok=True)


def check_properties():
    password = os.environ.get('NEO4J_PASSWORD', '')
    uri = 'bolt://localhost:7687'
    user = 'neo4j'

    from neo4j import GraphDatabase
    driver = GraphDatabase.driver(uri, auth=(user, password))
    lines = ['# Neo4j 关系属性完整性检查报告', '']

    properties = ['source_unit_id', 'evidence_text', 'source_file',
                  'relation_cn', 'priority', 'category', 'confidence']

    completeness = {}
    with driver.session() as session:
        total = session.run("MATCH ()-[r:RELATES_TO]->() RETURN count(r) AS c").single()['c']
        lines.append(f'RELATES_TO 关系总数: {total}')
        lines.append('')

        for prop in properties:
            result = session.run(
                f"MATCH ()-[r:RELATES_TO]->() "
                f"WHERE r.{prop} IS NOT NULL AND r.{prop} <> '' "
                f"RETURN count(r) AS c"
            )
            count = result.single()['c']
            pct = round(count / total * 100, 1) if total else 0
            completeness[prop] = {'count': count, 'pct': pct}
            lines.append(f'- {prop}: {count}/{total} ({pct}%)')

        # Get sample values for key fields
        lines.extend(['', '## 示例 evidence_text 值（前 5 条）'])
        result = session.run(
            "MATCH ()-[r:RELATES_TO]->() "
            "WHERE r.evidence_text IS NOT NULL AND r.evidence_text <> '' "
            "RETURN r.evidence_text AS ev LIMIT 5"
        )
        for row in result:
            ev = str(row['ev'])[:80].replace('\n', ' ')
            lines.append(f'- `{ev}`')

        lines.extend(['', '## 示例 source_file 值（前 5 条）'])
        result2 = session.run(
            "MATCH ()-[r:RELATES_TO]->() "
            "WHERE r.source_file IS NOT NULL AND r.source_file <> '' "
            "RETURN r.source_file AS sf LIMIT 5"
        )
        for row in result2:
            lines.append(f'- `{row["sf"]}`')

        lines.extend(['', '## 示例 source_unit_id 值（前 5 条）'])
        result3 = session.run(
            "MATCH ()-[r:RELATES_TO]->() "
            "WHERE r.source_unit_id IS NOT NULL AND r.source_unit_id <> '' "
            "RETURN r.source_unit_id AS su LIMIT 5"
        )
        for row in result3:
            lines.append(f'- `{row["su"]}`')

        # Decision about matching strategy
        lines.extend(['', '## 匹配策略判断'])
        has_evidence = completeness.get('evidence_text', {}).get('count', 0) > 0
        has_source = completeness.get('source_file', {}).get('count', 0) > 0
        has_unit_id = completeness.get('source_unit_id', {}).get('count', 0) > 0
        has_relation_cn = completeness.get('relation_cn', {}).get('count', 0) > 0

        if has_evidence:
            lines.append('✓ evidence_text 可用于匹配（精确+模糊）')
        else:
            lines.append('✗ evidence_text 不可用')

        if has_source:
            lines.append('✓ source_file 可用于匹配')
        else:
            lines.append('✗ source_file 不可用')

        if has_unit_id:
            lines.append('✓ source_unit_id 可用于精确匹配')
        else:
            lines.append('✗ source_unit_id 不可用')

        if has_relation_cn:
            lines.append('✓ relation_cn 可用于匹配')
        else:
            lines.append('✗ relation_cn 不可用')

        strategy_lines = [
            '', '## 推荐匹配策略（按优先级）',
            '1. source_unit_id 精确匹配（权重 1.0）',
            '2. source_file + evidence_text 精确匹配（权重 0.9）',
            '3. evidence_text 精确匹配（权重 0.7）',
            '4. evidence_text 前50字模糊匹配（权重 0.5）',
            '5. head + relation_cn + tail 精确匹配（权重 0.4）',
            '6. head + tail 精确匹配（权重 0.3）',
        ]
        lines.extend(strategy_lines)

    driver.close()

    report = '\n'.join(lines)
    (REPORTS_DIR / 'relationship_property_check.md').write_text(report, encoding='utf-8')

    print(f"属性检查完成: {total} 条关系")
    for prop, info in completeness.items():
        print(f"  {prop}: {info['count']}/{total} ({info['pct']}%)")

    return completeness


if __name__ == '__main__':
    check_properties()
