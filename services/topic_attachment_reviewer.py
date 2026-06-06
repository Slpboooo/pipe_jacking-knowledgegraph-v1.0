#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
V4.2b 第七步：主题挂接候选复核服务
"""

import os
import sys
import csv
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class TopicAttachmentReviewer:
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
        path = os.path.join(self.inputs_dir, 'topic_attachment_candidates.csv')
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
            entity = c.get('entity_name', '')
            topic = c.get('topic_name', '')
            
            entity_exists = self.check_entity_exists(entity)
            entity_exists_text = str(entity_exists) if entity_exists is not None else "N/A"
            
            validity, reason = self.determine_validity(entity_exists, c)
            
            reviewed.append({
                'entity_name': entity,
                'topic_id': c.get('topic_id', ''),
                'topic_name': topic,
                'suggested_relation': c.get('suggested_relation', 'BELONGS_TO'),
                'confidence': c.get('confidence', ''),
                'entity_exists': entity_exists_text,
                'candidate_validity': validity,
                'review_reason': reason,
                'review_status': 'REVIEWED'
            })
            
        return reviewed
        
    def determine_validity(self, entity_exists, candidate):
        if entity_exists is None:
            return "WEAK", "无法验证实体存在性"
        if not entity_exists:
            return "INVALID", "实体在 Neo4j 中不存在"
        confidence = candidate.get('confidence', '')
        if confidence == 'HIGH':
            return "VALID", "实体存在且置信度为 HIGH"
        return "NEED_MANUAL_REVIEW", "实体存在但置信度为 MEDIUM，需人工审核"
        
    def save_reviewed(self, reviewed):
        path = os.path.join(self.outputs_dir, 'topic_attachment_candidates_reviewed.csv')
        fieldnames = [
            'entity_name', 'topic_id', 'topic_name', 'suggested_relation',
            'confidence', 'entity_exists', 'candidate_validity',
            'review_reason', 'review_status'
        ]
        with open(path, 'w', encoding='utf-8', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(reviewed)
        logger.info(f"主题挂接候选复核完成: {path}")
        return path


if __name__ == '__main__':
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    inputs_dir = os.path.join(base_dir, 'inputs')
    outputs_dir = os.path.join(base_dir, 'outputs')
    
    reviewer = TopicAttachmentReviewer(inputs_dir, outputs_dir)
    reviewer.connect()
    reviewed = reviewer.review_candidates()
    reviewer.save_reviewed(reviewed)
    print(f"主题挂接候选复核完成: {len(reviewed)} 个")
