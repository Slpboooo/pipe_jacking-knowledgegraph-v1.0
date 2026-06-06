#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
V4.2b 第八步：风险链候选复核服务
"""

import os
import sys
import csv
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class RiskChainReviewer:
    def __init__(self, inputs_dir, outputs_dir):
        self.inputs_dir = inputs_dir
        self.outputs_dir = outputs_dir
        os.makedirs(outputs_dir, exist_ok=True)
        
        self.uri = os.environ.get('NEO4J_URI', 'bolt://localhost:7687')
        self.user = os.environ.get('NEO4J_USER', 'neo4j')
        self.password = os.environ.get('NEO4J_PASSWORD', '')
        self.driver = None
        
    def connect(self):
        if not self.password:
            logger.warning("NEO4J_PASSWORD 未设置")
            return False
        try:
            from neo4j import GraphDatabase
            self.driver = GraphDatabase.driver(self.uri, auth=(self.user, self.password))
            self.driver.verify_connectivity()
            return True
        except Exception as e:
            logger.warning(f"Neo4j 连接失败: {e}")
            return False
            
    def close(self):
        if self.driver:
            self.driver.close()
            
    def check_entity_exists(self, name):
        if not self.driver:
            return None
        with self.driver.session() as session:
            query = "MATCH (n:Entity {name: $name}) RETURN n IS NOT NULL as exists"
            result = session.run(query, name=name)
            record = result.single()
            return record['exists'] if record else False
            
    def load_candidates(self):
        path = os.path.join(self.inputs_dir, 'risk_chain_candidates.csv')
        if not os.path.exists(path):
            return []
        candidates = []
        with open(path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                candidates.append(row)
        return candidates
        
    def review_candidates(self):
        candidates = self.load_candidates()
        reviewed = []
        
        for c in candidates:
            head = c.get('head_entity', '')
            tail = c.get('tail_entity', '')
            evidence = c.get('evidence_text', '')
            
            head_exists = self.check_entity_exists(head)
            tail_exists = self.check_entity_exists(tail)
            
            head_exists_text = str(head_exists) if head_exists is not None else "N/A"
            tail_exists_text = str(tail_exists) if tail_exists is not None else "N/A"
            
            validity, reason = self.determine_validity(head_exists, tail_exists, evidence, c)
            
            reviewed.append({
                'chain_id': c.get('chain_id', ''),
                'head_entity': head,
                'tail_entity': tail,
                'suggested_relation': c.get('suggested_relation', ''),
                'priority': c.get('priority', ''),
                'confidence': c.get('confidence', ''),
                'head_exists': head_exists_text,
                'tail_exists': tail_exists_text,
                'has_evidence': 'Yes' if evidence else 'No',
                'candidate_validity': validity,
                'review_reason': reason,
                'review_status': 'REVIEWED'
            })
            
        return reviewed
        
    def determine_validity(self, head_exists, tail_exists, evidence, candidate):
        if head_exists is None and tail_exists is None:
            return "WEAK", "无法验证实体存在性"
        if head_exists is False:
            return "INVALID", f"头实体 '{candidate.get('head_entity', '')}' 不存在"
        if tail_exists is False:
            return "INVALID", f"尾实体 '{candidate.get('tail_entity', '')}' 不存在"
        if not evidence:
            return "NEED_MANUAL_REVIEW", "缺少 evidence_text，需人工确认"
        confidence = candidate.get('confidence', '')
        priority = candidate.get('priority', '')
        if confidence == 'HIGH' and priority in ['P1', 'P2']:
            return "VALID", "实体存在，有证据，优先级高"
        return "NEED_MANUAL_REVIEW", "需人工审核确认"
        
    def save_reviewed(self, reviewed):
        path = os.path.join(self.outputs_dir, 'risk_chain_candidates_reviewed.csv')
        fieldnames = [
            'chain_id', 'head_entity', 'tail_entity', 'suggested_relation',
            'priority', 'confidence', 'head_exists', 'tail_exists',
            'has_evidence', 'candidate_validity', 'review_reason', 'review_status'
        ]
        with open(path, 'w', encoding='utf-8', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(reviewed)
        logger.info(f"风险链候选复核完成: {path}")
        return path


if __name__ == '__main__':
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    inputs_dir = os.path.join(base_dir, 'inputs')
    outputs_dir = os.path.join(base_dir, 'outputs')
    
    reviewer = RiskChainReviewer(inputs_dir, outputs_dir)
    reviewer.connect()
    reviewed = reviewer.review_candidates()
    reviewer.save_reviewed(reviewed)
    print(f"风险链候选复核完成: {len(reviewed)} 个")
