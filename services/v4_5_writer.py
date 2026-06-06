#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
V4.5 第七步：执行小批量写入
"""

import os
import sys
import csv
import json
import logging
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class V45Writer:
    def __init__(self, review_dir, outputs_dir):
        self.review_dir = review_dir
        self.outputs_dir = outputs_dir
        os.makedirs(outputs_dir, exist_ok=True)
        
        self.uri = os.environ.get('NEO4J_URI', 'bolt://localhost:7687')
        self.user = os.environ.get('NEO4J_USER', 'neo4j')
        self.password = os.environ.get('NEO4J_PASSWORD', '')
        self.driver = None
        
    def connect(self):
        if not self.password:
            return False
        try:
            from neo4j import GraphDatabase
            self.driver = GraphDatabase.driver(self.uri, auth=(self.user, self.password))
            self.driver.verify_connectivity()
            return True
        except Exception as e:
            logger.error(f"Neo4j 连接失败: {e}")
            return False
            
    def close(self):
        if self.driver:
            self.driver.close()
            
    def load_completed(self):
        path = os.path.join(self.review_dir, 'v4_5_review_completed.csv')
        candidates = []
        with open(path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                candidates.append(row)
        return [c for c in candidates if c.get('write_action') in ['WRITE_ALIAS_OF', 'WRITE_BELONGS_TO']]
        
    def write_alias_of(self, candidate):
        source = candidate['source_entity']
        target = candidate['target_entity']
        confidence = candidate.get('confidence', 'HIGH')
        reviewer = candidate.get('reviewer_name', 'V4.5 Mock')
        review_time = candidate.get('review_time', datetime.now().isoformat())
        comment = candidate.get('review_comment', 'V4.5')
        
        query = """
        MATCH (s:Entity {name: $source})
        MATCH (t:Entity {name: $target})
        MERGE (s)-[r:ALIAS_OF]->(t)
        SET r.created_from = 'V4.5_topic_attachment_writeback_adapter',
            r.review_decision = 'APPROVE',
            r.reviewer_name = $reviewer,
            r.review_time = $review_time,
            r.review_comment = $comment,
            r.confidence = $confidence,
            r.status = 'APPROVED'
        RETURN s.name as source, t.name as target
        """
        
        try:
            with self.driver.session() as session:
                result = session.run(query, source=source, target=target,
                                   reviewer=reviewer, review_time=review_time,
                                   comment=comment, confidence=confidence)
                record = result.single()
                return {'success': True, 'source': record['source'], 'target': record['target']}
        except Exception as e:
            return {'success': False, 'error': str(e)}
            
    def write_belongs_to(self, candidate):
        entity = candidate['source_entity']
        topic_name = candidate['target_entity']
        confidence = candidate.get('confidence', 'HIGH')
        reviewer = candidate.get('reviewer_name', 'V4.5 Mock')
        review_time = candidate.get('review_time', datetime.now().isoformat())
        comment = candidate.get('review_comment', 'V4.5')
        
        query = """
        MERGE (topic:Topic {name: $topic_name})
        MATCH (e:Entity {name: $entity})
        MERGE (e)-[r:BELONGS_TO]->(topic)
        SET r.created_from = 'V4.5_topic_attachment_writeback_adapter',
            r.review_decision = 'APPROVE',
            r.reviewer_name = $reviewer,
            r.review_time = $review_time,
            r.review_comment = $comment,
            r.confidence = $confidence,
            r.status = 'APPROVED'
        RETURN e.name as entity, topic.name as topic
        """
        
        try:
            with self.driver.session() as session:
                result = session.run(query, entity=entity, topic_name=topic_name,
                                   reviewer=reviewer, review_time=review_time,
                                   comment=comment, confidence=confidence)
                record = result.single()
                return {'success': True, 'entity': record['entity'], 'topic': record['topic']}
        except Exception as e:
            return {'success': False, 'error': str(e)}
            
    def write_all(self):
        if not self.connect():
            return None
            
        candidates = self.load_completed()
        
        results = {
            'timestamp': datetime.now().isoformat(),
            'total': len(candidates),
            'alias_of': [],
            'belongs_to': [],
            'errors': []
        }
        
        for c in candidates:
            action = c.get('write_action', '')
            
            if action == 'WRITE_ALIAS_OF':
                result = self.write_alias_of(c)
                if result.get('success'):
                    results['alias_of'].append(result)
                else:
                    results['errors'].append({'candidate': c.get('candidate_id'), 'error': result.get('error')})
                    
            elif action == 'WRITE_BELONGS_TO':
                result = self.write_belongs_to(c)
                if result.get('success'):
                    results['belongs_to'].append(result)
                else:
                    results['errors'].append({'candidate': c.get('candidate_id'), 'error': result.get('error')})
                    
        self.close()
        
        output_path = os.path.join(self.outputs_dir, 'v4_5_write_results.json')
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(results, f, ensure_ascii=False, indent=2)
            
        logger.info(f"写入完成: ALIAS_OF={len(results['alias_of'])}, BELONGS_TO={len(results['belongs_to'])}")
        return results


if __name__ == '__main__':
    base = "d:/杂/知识库与知识图谱/KnowledgeGraph-based-on-Raw-text-A27-main/v4_5_topic_attachment_writeback_adapter"
    review_dir = os.path.join(base, 'review')
    outputs_dir = os.path.join(base, 'outputs')
    
    writer = V45Writer(review_dir, outputs_dir)
    results = writer.write_all()
    
    if results:
        print(f"ALIAS_OF: {len(results['alias_of'])}")
        print(f"BELONGS_TO: {len(results['belongs_to'])}")
        print(f"Errors: {len(results['errors'])}")
