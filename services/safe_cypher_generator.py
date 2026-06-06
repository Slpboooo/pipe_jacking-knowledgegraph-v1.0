#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
V4.2b 第十一步：生成安全候选 Cypher
只生成 VALID 和 NEED_MANUAL_REVIEW 候选的 Cypher
"""

import os
import sys
import csv
import logging
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class SafeCypherGenerator:
    def __init__(self, outputs_dir, cypher_dir):
        self.outputs_dir = outputs_dir
        self.cypher_dir = cypher_dir
        os.makedirs(cypher_dir, exist_ok=True)
        
    def load_reviewed(self, filename):
        path = os.path.join(self.outputs_dir, filename)
        if not os.path.exists(path):
            return []
        candidates = []
        with open(path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                if row.get('candidate_validity') in ['VALID', 'NEED_MANUAL_REVIEW']:
                    candidates.append(row)
        return candidates
        
    def generate_alias_cypher(self):
        candidates = self.load_reviewed('alias_of_candidates_reviewed.csv')
        if not candidates:
            logger.warning("没有 VALID/NEED_MANUAL_REVIEW 的 ALIAS_OF 候选")
            return
            
        header = f"""// WARNING: Candidate Cypher only.
// Human review required before execution.
// This file was generated from real Neo4j candidate review.

// V4.2b reviewed ALIAS_OF 候选关系 Cypher
// 生成时间: {datetime.now().isoformat()}
// 候选数量: {len(candidates)}
// 状态: VALID 或 NEED_MANUAL_REVIEW

"""
        
        statements = []
        for c in candidates:
            source = c.get('source_entity', '').replace("'", "\\'")
            target = c.get('target_entity', '').replace("'", "\\'")
            confidence = c.get('confidence', 'MEDIUM')
            validity = c.get('candidate_validity', '')
            
            statements.append(f"""// {source} -> {target}
// Validity: {validity}, Confidence: {confidence}
MATCH (s:Entity {{name: '{source}'}})
MATCH (t:Entity {{name: '{target}'}})
WHERE s IS NOT NULL AND t IS NOT NULL
CREATE (s)-[:ALIAS_OF {{
    source: 'v42b_reviewed',
    confidence: '{confidence}',
    validity: '{validity}',
    created_at: '{datetime.now().isoformat()}',
    review_status: 'PENDING'
}}]->(t);
""")
            
        content = header + '\n\n'.join(statements)
        path = os.path.join(self.cypher_dir, 'reviewed_proposed_alias_of.cypher')
        with open(path, 'w', encoding='utf-8') as f:
            f.write(content)
        logger.info(f"Reviewed ALIAS_OF Cypher 已生成: {path}")
        
    def generate_belongs_to_cypher(self):
        candidates = self.load_reviewed('topic_attachment_candidates_reviewed.csv')
        if not candidates:
            logger.warning("没有 VALID/NEED_MANUAL_REVIEW 的 BELONGS_TO 候选")
            return
            
        header = f"""// WARNING: Candidate Cypher only.
// Human review required before execution.
// This file was generated from real Neo4j candidate review.

// V4.2b reviewed BELONGS_TO 候选关系 Cypher
// 生成时间: {datetime.now().isoformat()}
// 候选数量: {len(candidates)}

"""
        
        statements = []
        for c in candidates:
            entity = c.get('entity_name', '').replace("'", "\\'")
            topic_id = c.get('topic_id', '').replace("'", "\\'")
            topic_name = c.get('topic_name', '').replace("'", "\\'")
            confidence = c.get('confidence', 'MEDIUM')
            validity = c.get('candidate_validity', '')
            
            statements.append(f"""// {entity} -> {topic_name}
// Validity: {validity}, Confidence: {confidence}
MATCH (e:Entity {{name: '{entity}'}})
MERGE (t:Topic {{topic_id: '{topic_id}', name: '{topic_name}'}})
WHERE e IS NOT NULL
CREATE (e)-[:BELONGS_TO {{
    source: 'v42b_reviewed',
    confidence: '{confidence}',
    validity: '{validity}',
    topic_id: '{topic_id}',
    created_at: '{datetime.now().isoformat()}',
    review_status: 'PENDING'
}}]->(t);
""")
            
        content = header + '\n\n'.join(statements)
        path = os.path.join(self.cypher_dir, 'reviewed_proposed_belongs_to.cypher')
        with open(path, 'w', encoding='utf-8') as f:
            f.write(content)
        logger.info(f"Reviewed BELONGS_TO Cypher 已生成: {path}")
        
    def generate_risk_chain_cypher(self):
        candidates = self.load_reviewed('risk_chain_candidates_reviewed.csv')
        if not candidates:
            logger.warning("没有 VALID/NEED_MANUAL_REVIEW 的风险链候选")
            return
            
        header = f"""// WARNING: Candidate Cypher only.
// Human review required before execution.
// This file was generated from real Neo4j candidate review.

// V4.2b reviewed 风险链补强候选 Cypher
// 生成时间: {datetime.now().isoformat()}
// 候选数量: {len(candidates)}

"""
        
        statements = []
        for c in candidates:
            head = c.get('head_entity', '').replace("'", "\\'")
            relation = c.get('suggested_relation', '').replace("'", "\\'")
            tail = c.get('tail_entity', '').replace("'", "\\'")
            priority = c.get('priority', 'P3')
            confidence = c.get('confidence', 'MEDIUM')
            validity = c.get('candidate_validity', '')
            
            statements.append(f"""// {head} -[{relation}]-> {tail}
// Priority: {priority}, Validity: {validity}
MATCH (h:Entity {{name: '{head}'}})
MATCH (t:Entity {{name: '{tail}'}})
WHERE h IS NOT NULL AND t IS NOT NULL
CREATE (h)-[:RELATES_TO {{
    relation_cn: '{relation}',
    source: 'v42b_risk_chain',
    priority: '{priority}',
    confidence: '{confidence}',
    validity: '{validity}',
    created_at: '{datetime.now().isoformat()}',
    review_status: 'PENDING'
}}]->(t);
""")
            
        content = header + '\n\n'.join(statements)
        path = os.path.join(self.cypher_dir, 'reviewed_proposed_risk_chain.cypher')
        with open(path, 'w', encoding='utf-8') as f:
            f.write(content)
        logger.info(f"Reviewed 风险链 Cypher 已生成: {path}")
        
    def generate_all(self):
        self.generate_alias_cypher()
        self.generate_belongs_to_cypher()
        self.generate_risk_chain_cypher()
        logger.info("所有 reviewed Cypher 生成完成")


if __name__ == '__main__':
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    outputs_dir = os.path.join(base_dir, 'outputs')
    cypher_dir = os.path.join(base_dir, 'cypher')
    
    generator = SafeCypherGenerator(outputs_dir, cypher_dir)
    generator.generate_all()
