#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
V4.2b 第六步：ALIAS_OF 候选复核服务
"""

import os
import sys
import csv
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AliasCandidateReviewer:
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
        path = os.path.join(self.inputs_dir, 'alias_of_candidates.csv')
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
            source = c.get('source_entity', '')
            target = c.get('target_entity', '')
            
            source_exists = self.check_entity_exists(source)
            target_exists = self.check_entity_exists(target)
            
            if source_exists is None:
                source_exists_text = "N/A"
                target_exists_text = "N/A"
            else:
                source_exists_text = str(source_exists)
                target_exists_text = str(target_exists)
                
            validity, reason = self.determine_validity(source_exists, target_exists, c)
            
            reviewed.append({
                'source_entity': source,
                'target_entity': target,
                'suggested_relation': c.get('suggested_relation', 'ALIAS_OF'),
                'confidence': c.get('confidence', ''),
                'source_exists': source_exists_text,
                'target_exists': target_exists_text,
                'candidate_validity': validity,
                'review_reason': reason,
                'review_status': 'REVIEWED'
            })
            
        return reviewed
        
    def determine_validity(self, source_exists, target_exists, candidate):
        if source_exists is None:
            return "WEAK", "无法验证实体存在性"
        if not source_exists:
            return "INVALID", "源实体不存在"
        if not target_exists:
            return "WEAK", "目标实体不存在"
        return "VALID", "源实体和目标实体都存在"
        
    def save_reviewed(self, reviewed):
        path = os.path.join(self.outputs_dir, 'alias_of_candidates_reviewed.csv')
        fieldnames = [
            'source_entity', 'target_entity', 'suggested_relation',
            'confidence', 'source_exists', 'target_exists',
            'candidate_validity', 'review_reason', 'review_status'
        ]
        with open(path, 'w', encoding='utf-8', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(reviewed)
        logger.info(f"ALIAS_OF 候选复核完成: {path}")
        return path


if __name__ == '__main__':
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    inputs_dir = os.path.join(base_dir, 'inputs')
    outputs_dir = os.path.join(base_dir, 'outputs')
    
    reviewer = AliasCandidateReviewer(inputs_dir, outputs_dir)
    reviewer.connect()
    reviewed = reviewer.review_candidates()
    reviewer.save_reviewed(reviewed)
    print(f"ALIAS_OF 候选复核完成: {len(reviewed)} 个")
