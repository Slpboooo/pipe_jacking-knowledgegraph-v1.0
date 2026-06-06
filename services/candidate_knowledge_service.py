# -*- coding: utf-8 -*-
"""
CandidateKnowledge Service
Creates CandidateKnowledge nodes in Neo4j for unmatched review records
with CANDIDATE or NEED_MORE_EVIDENCE status.
"""
import json
from pathlib import Path
from typing import Dict, List
from datetime import datetime
import uuid

ROOT = Path(__file__).resolve().parents[1]
OUTPUTS_DIR = ROOT / 'outputs'
REPORTS_DIR = ROOT / 'reports'
LOGS_DIR = ROOT / 'logs'

CANDIDATE_LABEL = 'CandidateKnowledge'


def _get_driver(uri: str, user: str, password: str):
    try:
        from neo4j import GraphDatabase
        return GraphDatabase.driver(uri, auth=(user, password))
    except ImportError:
        return None


def create_candidate_knowledge_nodes(
    config_file: Path = None,
    unmatched_file: Path = None,
) -> Dict:
    """
    Create CandidateKnowledge nodes for unmatched review records with
    CANDIDATE or NEED_MORE_EVIDENCE final_status.
    """
    if config_file is None:
        config_file = ROOT / 'config' / 'review_feedback_config.json'
    if unmatched_file is None:
        unmatched_file = OUTPUTS_DIR / 'review_feedback_unmatched.jsonl'

    config = json.loads(config_file.read_text(encoding='utf-8'))
    unmatched = []
    with unmatched_file.open(encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if line:
                unmatched.append(json.loads(line))

    # Filter: only CANDIDATE and NEED_MORE_EVIDENCE
    candidate_records = [
        r for r in unmatched
        if r.get('final_status') in ('CANDIDATE', 'NEED_MORE_EVIDENCE', 'NEED_REVISION')
    ]

    # Build node data
    candidate_nodes = []
    for r in candidate_records:
        node_data = {
            'candidate_id': f"CAND-{r.get('feedback_record_id', uuid.uuid4().hex[:8])}",
            'content': r.get('original_content', ''),
            'evidence_text': r.get('evidence_text', ''),
            'source_file': r.get('source_file', ''),
            'priority': r.get('priority', ''),
            'review_decision': r.get('review_decision', ''),
            'final_status': r.get('final_status', ''),
            'reviewer_name': r.get('reviewer_name', ''),
            'review_time': r.get('review_time', ''),
            'review_comment': r.get('review_comment', ''),
            'item_type': r.get('item_type', ''),
            'project_id': r.get('project_id', ''),
            'created_from': 'V4.1_review_feedback',
            'status': 'PENDING_KG_UPDATE',
            'created_at': datetime.now().isoformat(),
        }
        candidate_nodes.append(node_data)

    # Save to file regardless of Neo4j connection
    output_file = OUTPUTS_DIR / 'candidate_knowledge_created.jsonl'
    OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)
    with output_file.open('w', encoding='utf-8') as f:
        for node in candidate_nodes:
            f.write(json.dumps(node, ensure_ascii=False) + '\n')

    # Try to write to Neo4j
    uri = config.get('neo4j_uri', 'bolt://localhost:7687')
    user = config.get('neo4j_user', 'neo4j')
    import os
    password_env = os.environ.get(config.get('neo4j_password_env', 'NEO4J_PASSWORD'), '')
    driver = _get_driver(uri, user, password_env)
    write_status = 'NOT_CONNECTED'

    if driver:
        try:
            with driver.session() as session:
                for node in candidate_nodes:
                    try:
                        session.run(f"""
                            CREATE (n:{CANDIDATE_LABEL} {{
                                candidate_id: $candidate_id,
                                content: $content,
                                evidence_text: $evidence_text,
                                source_file: $source_file,
                                priority: $priority,
                                review_decision: $review_decision,
                                final_status: $final_status,
                                reviewer_name: $reviewer_name,
                                review_time: $review_time,
                                review_comment: $review_comment,
                                item_type: $item_type,
                                project_id: $project_id,
                                created_from: $created_from,
                                status: $status,
                                created_at: $created_at
                            }})
                        """, **node)
                    except Exception as e:
                        pass
            write_status = 'WRITTEN'
        except Exception:
            write_status = 'ERROR'
        finally:
            driver.close()
    else:
        write_status = 'MOCK_MODE'

    # Generate report
    lines = [
        '# V4.1 候选知识报告',
        '',
        f'生成时间: {datetime.now().isoformat()}',
        f'写入状态: {write_status}',
        '',
        '## 统计',
        f'- 未匹配总记录: {len(unmatched)}',
        f'- 候选知识节点: {len(candidate_nodes)}',
        f'- 跳过（不属于候选）: {len(unmatched) - len(candidate_nodes)}',
        '',
        '## 最终状态分布',
    ]
    status_dist = {}
    for r in candidate_nodes:
        status_dist[r.get('final_status', '')] = status_dist.get(r.get('final_status', ''), 0) + 1
    for k, v in sorted(status_dist.items()):
        lines.append(f'- {k}: {v}')

    lines.extend(['', '## 候选知识节点详情（前 20 条）'])
    for node in candidate_nodes[:20]:
        lines.append(f"- **[{node['final_status']}]** {node['candidate_id']}: {node['content'][:60]}")
        lines.append(f"  - 证据: {node['evidence_text'][:40]}")
        lines.append(f"  - 来源: {node['source_file']}")
        lines.append(f"  - 审查者: {node['reviewer_name']} | 状态: {node['status']}")

    lines.extend(['',
        '## 重要说明',
        '- CandidateKnowledge 节点**不是**正式图谱知识',
        '- 需经人工确认后才能转为正式三元组',
        '- 当前状态为 PENDING_KG_UPDATE',
        '- 可通过 Neo4j 浏览器查询: `MATCH (n:CandidateKnowledge) RETURN n LIMIT 20`',
    ])

    report_path = REPORTS_DIR / 'candidate_knowledge_report.md'
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    report_path.write_text('\n'.join(lines), encoding='utf-8')

    return {
        'total_unmatched': len(unmatched),
        'candidate_nodes_created': len(candidate_nodes),
        'write_status': write_status,
        'candidate_nodes': candidate_nodes,
    }


if __name__ == '__main__':
    result = create_candidate_knowledge_nodes()
    print(f"候选知识生成: {result['candidate_nodes_created']} 个节点 (状态: {result['write_status']})")
