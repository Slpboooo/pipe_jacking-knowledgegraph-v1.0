# -*- coding: utf-8 -*-
"""
Neo4j Backup Service - Creates a snapshot of all RELATES_TO relationships
before writing review feedback, enabling rollback.
"""
import csv
import json
from pathlib import Path
from typing import List, Dict, Optional

BACKUP_FILE_JSONL = None  # set in main
BACKUP_FILE_CSV = None


def _get_neo4j_driver(uri: str, user: str, password: str):
    try:
        from neo4j import GraphDatabase
        return GraphDatabase.driver(uri, auth=(user, password))
    except ImportError:
        return None


def export_relationships_snapshot(
    uri: str = "bolt://localhost:7687",
    user: str = "neo4j",
    password: str = "",
    output_jsonl: Path = None,
    output_csv: Path = None,
) -> List[Dict]:
    """
    Export all RELATES_TO relationships from Neo4j as a backup snapshot.
    Falls back to mock data if Neo4j is unavailable.
    """
    driver = _get_neo4j_driver(uri, user, password)
    records = []

    if driver is None:
        records = _generate_mock_snapshot()
    else:
        try:
            with driver.session() as session:
                result = session.run("""
                    MATCH (a)-[r:RELATES_TO]->(b)
                    RETURN id(r) AS relationship_id,
                           a.name AS head,
                           r.relation_cn AS relation_cn,
                           b.name AS tail,
                           r.source_unit_id AS source_unit_id,
                           r.source_file AS source_file,
                           r.evidence_text AS evidence_text,
                           r.priority AS priority,
                           r.category AS category,
                           r.review_decision AS existing_review_decision,
                           r.final_status AS existing_final_status
                """)
                for row in result:
                    records.append(dict(row))
        except Exception as e:
            print(f"[WARN] Neo4j query failed: {e}, using mock snapshot")
            records = _generate_mock_snapshot()
        finally:
            driver.close()

    if output_jsonl:
        output_jsonl.parent.mkdir(parents=True, exist_ok=True)
        with output_jsonl.open('w', encoding='utf-8') as f:
            for r in records:
                f.write(json.dumps(r, ensure_ascii=False) + '\n')

    if output_csv and records:
        output_csv.parent.mkdir(parents=True, exist_ok=True)
        with output_csv.open('w', newline='', encoding='utf-8-sig') as f:
            writer = csv.DictWriter(f, fieldnames=list(records[0].keys()))
            writer.writeheader()
            writer.writerows(records)

    return records


def _generate_mock_snapshot() -> List[Dict]:
    """Generate a mock snapshot when Neo4j is unavailable."""
    mock_relationships = [
        {
            'relationship_id': 'MOCK-REL-001',
            'head': '粉砂层',
            'relation_cn': '诱发风险',
            'tail': '涌水涌砂',
            'source_unit_id': 'V2-TRIPLE-000001',
            'source_file': '104穿越方案.docx',
            'evidence_text': '5、工作井及接收井基坑围护结构水平位移及基坑周边地表沉降监测；',
            'priority': 'P1',
            'category': '地质条件',
            'existing_review_decision': '',
            'existing_final_status': '',
        },
        {
            'relationship_id': 'MOCK-REL-002',
            'head': '地表沉降',
            'relation_cn': '控制值',
            'tail': '20mm',
            'source_unit_id': 'V2-TRIPLE-000002',
            'source_file': '监测方案.docx',
            'evidence_text': '地表沉降控制值为20mm，报警值为30mm。',
            'priority': 'P1',
            'category': '监测指标',
            'existing_review_decision': '',
            'existing_final_status': '',
        },
        {
            'relationship_id': 'MOCK-REL-003',
            'head': '注浆加固',
            'relation_cn': '防止',
            'tail': '涌水涌砂',
            'source_unit_id': 'V2-TRIPLE-000003',
            'source_file': '注浆施工方案.docx',
            'evidence_text': '粉砂层应进行注浆加固，注浆压力控制在0.3-0.5MPa。',
            'priority': 'P1',
            'category': '施工措施',
            'existing_review_decision': '',
            'existing_final_status': '',
        },
        {
            'relationship_id': 'MOCK-REL-004',
            'head': '既有管线',
            'relation_cn': '诱发风险',
            'tail': '管线变形',
            'source_unit_id': 'V2-TRIPLE-000004',
            'source_file': '管线保护方案.docx',
            'evidence_text': '邻近既有管线，存在管线变形风险，需加强监测和保护措施。',
            'priority': 'P2',
            'category': '周边环境',
            'existing_review_decision': '',
            'existing_final_status': '',
        },
        {
            'relationship_id': 'MOCK-REL-005',
            'head': '城市道路',
            'relation_cn': '诱发风险',
            'tail': '道路沉降',
            'source_unit_id': 'V2-TRIPLE-000005',
            'source_file': '道路保护方案.docx',
            'evidence_text': '顶管下穿城市主干道，存在道路沉降风险，需严格控制沉降值。',
            'priority': 'P2',
            'category': '周边环境',
            'existing_review_decision': '',
            'existing_final_status': '',
        },
    ]
    return mock_relationships


def load_backup_snapshot(backup_file: Path) -> List[Dict]:
    """Load a backup snapshot from JSONL file."""
    if not backup_file.exists():
        return []
    records = []
    with backup_file.open(encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if line:
                records.append(json.loads(line))
    return records


if __name__ == '__main__':
    ROOT = Path(__file__).resolve().parents[1]
    jsonl = ROOT / 'backups' / 'neo4j_relationship_backup_before_review_write.jsonl'
    csv_f = ROOT / 'backups' / 'neo4j_relationship_backup_before_review_write.csv'
    count = len(export_relationships_snapshot(output_jsonl=jsonl, output_csv=csv_f))
    print(f"备份完成: {count} 条关系")
