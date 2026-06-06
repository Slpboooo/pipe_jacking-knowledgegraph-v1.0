# -*- coding: utf-8 -*-
"""
Step 3: Check Neo4j connection
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORTS_DIR = ROOT / 'reports'
REPORTS_DIR.mkdir(parents=True, exist_ok=True)


def check_neo4j_connection():
    import os
    password = os.environ.get('NEO4J_PASSWORD', '')
    uri = 'bolt://localhost:7687'
    user = 'neo4j'

    lines = ['# Neo4j 连接检查报告', '', f'URI: {uri}', f'User: {user}', f'密码来源: 环境变量 NEO4J_PASSWORD']

    if not password:
        lines.extend(['', '## 结果: 失败', '未设置 NEO4J_PASSWORD 环境变量', ''])
        (REPORTS_DIR / 'neo4j_connection_check.md').write_text('\n'.join(lines), encoding='utf-8')
        print('NEO4J_PASSWORD not set')
        return None

    lines.append(f'密码长度: {len(password)} 字符')

    try:
        from neo4j import GraphDatabase
        driver = GraphDatabase.driver(uri, auth=(user, password))
        with driver.session() as session:
            # Query node count
            result = session.run("MATCH (n) RETURN count(n) AS count")
            node_count = result.single()['count']
            lines.extend(['', f'## 结果: 成功', f'节点总数: {node_count}'])

            # Query relationship count
            result2 = session.run("MATCH ()-[r:RELATES_TO]->() RETURN count(r) AS count")
            rel_count = result2.single()['count']
            lines.extend(['', f'RELATES_TO 关系总数: {rel_count}'])

            # With source_unit_id
            result3 = session.run(
                "MATCH ()-[r:RELATES_TO]->() WHERE r.source_unit_id IS NOT NULL RETURN count(r) AS count"
            )
            with_unit_id = result3.single()['count']
            lines.append(f'带 source_unit_id 的关系: {with_unit_id}')

            # With evidence_text
            result4 = session.run(
                "MATCH ()-[r:RELATES_TO]->() WHERE r.evidence_text IS NOT NULL AND r.evidence_text <> '' RETURN count(r) AS count"
            )
            with_evidence = result4.single()['count']
            lines.append(f'带 evidence_text 的关系: {with_evidence}')

            # With source_file
            result5 = session.run(
                "MATCH ()-[r:RELATES_TO]->() WHERE r.source_file IS NOT NULL AND r.source_file <> '' RETURN count(r) AS count"
            )
            with_source = result5.single()['count']
            lines.append(f'带 source_file 的关系: {with_source}')

            # Sample 3 relationships
            result6 = session.run(
                "MATCH ()-[r:RELATES_TO]->() RETURN r.source_unit_id AS su, r.source_file AS sf, r.evidence_text AS ev LIMIT 3"
            )
            lines.extend(['', '## 示例关系（前3条）'])
            for row in result6:
                lines.append(f"- source_unit_id: `{row['su']}`, source_file: `{row['sf']}`, evidence_text: `{str(row['ev'])[:60]}`")

        driver.close()
        lines.extend(['', '## 结论', 'Neo4j 连接正常，可以继续执行回写验证。'])
        (REPORTS_DIR / 'neo4j_connection_check.md').write_text('\n'.join(lines), encoding='utf-8')
        print(f'Neo4j connected: {node_count} nodes, {rel_count} rels')
        return {
            'connected': True,
            'node_count': node_count,
            'rel_count': rel_count,
            'with_unit_id': with_unit_id,
            'with_evidence': with_evidence,
            'with_source': with_source,
        }
    except Exception as e:
        err_msg = str(e)
        lines.extend(['', '## 结果: 失败', f'错误: {err_msg}', ''])
        (REPORTS_DIR / 'neo4j_connection_check.md').write_text('\n'.join(lines), encoding='utf-8')
        print(f'Neo4j connection failed: {err_msg}')
        return None


if __name__ == '__main__':
    result = check_neo4j_connection()
    if result:
        print(f"Node count: {result['node_count']}")
        print(f"Relationship count: {result['rel_count']}")
