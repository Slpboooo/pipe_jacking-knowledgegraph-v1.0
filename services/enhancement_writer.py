#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
V4.3 第八步：增强写入服务
执行审核通过的候选写入 Neo4j
"""

import os
import sys
import csv
import json
import logging
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class EnhancementWriter:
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
            logger.error("NEO4J_PASSWORD 未设置")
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
        """加载审核完成的候选"""
        path = os.path.join(self.review_dir, 'enhancement_review_completed_20.csv')
        if not os.path.exists(path):
            return []
            
        completed = []
        with open(path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                if row.get('write_allowed') == 'true':
                    completed.append(row)
                    
        return completed
        
    def write_alias_of(self, candidate):
        """写入 ALIAS_OF 关系"""
        if not self.driver:
            return {'success': False, 'error': 'Not connected'}
            
        source = candidate.get('source_entity', '')
        target = candidate.get('target_entity', '')
        reviewer = candidate.get('reviewer_name', '')
        review_time = candidate.get('review_time', '')
        comment = candidate.get('review_comment', '')
        confidence = candidate.get('confidence', 'MEDIUM')
        
        query = """
        MATCH (s:Entity {name: $source})
        MATCH (t:Entity {name: $target})
        WHERE s IS NOT NULL AND t IS NOT NULL
        MERGE (s)-[r:ALIAS_OF]->(t)
        SET r.created_from = 'V4.3_human_review_graph_enhancement',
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
                if record:
                    return {'success': True, 'source': record['source'], 'target': record['target']}
                return {'success': False, 'error': 'Entities not found'}
        except Exception as e:
            return {'success': False, 'error': str(e)}
            
    def write_belongs_to(self, candidate):
        """写入 BELONGS_TO 关系"""
        if not self.driver:
            return {'success': False, 'error': 'Not connected'}
            
        entity = candidate.get('source_entity', candidate.get('entity_name', ''))
        topic_name = candidate.get('target_entity', candidate.get('topic_name', ''))
        topic_id = candidate.get('topic_id', f'TOPIC-{topic_name[:10]}')
        reviewer = candidate.get('reviewer_name', '')
        review_time = candidate.get('review_time', '')
        comment = candidate.get('review_comment', '')
        confidence = candidate.get('confidence', 'MEDIUM')
        
        query = """
        MERGE (topic:Topic {name: $topic_name})
        SET topic.topic_id = $topic_id
        MATCH (e:Entity {name: $entity})
        WHERE e IS NOT NULL
        MERGE (e)-[r:BELONGS_TO]->(topic)
        SET r.created_from = 'V4.3_human_review_graph_enhancement',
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
                                   topic_id=topic_id, reviewer=reviewer,
                                   review_time=review_time, comment=comment,
                                   confidence=confidence)
                record = result.single()
                if record:
                    return {'success': True, 'entity': record['entity'], 'topic': record['topic']}
                return {'success': False, 'error': 'Entity not found'}
        except Exception as e:
            return {'success': False, 'error': str(e)}
            
    def create_candidate_risk_chain(self, candidate):
        """创建风险链候选节点"""
        if not self.driver:
            return {'success': False, 'error': 'Not connected'}
            
        cid = candidate.get('candidate_id', '')
        head = candidate.get('source_entity', '')
        tail = candidate.get('tail_entity', candidate.get('target_entity', ''))
        relation = candidate.get('suggested_relation', '')
        evidence = candidate.get('evidence_text', '')
        source = candidate.get('source_file', '')
        priority = candidate.get('priority', 'P3')
        confidence = candidate.get('confidence', 'MEDIUM')
        reviewer = candidate.get('reviewer_name', '')
        review_time = candidate.get('review_time', '')
        comment = candidate.get('review_comment', '')
        
        query = """
        CREATE (n:CandidateRiskChain {
            candidate_id: $cid,
            head_entity: $head,
            tail_entity: $tail,
            suggested_relation: $relation,
            evidence_text: $evidence,
            source_file: $source,
            priority: $priority,
            confidence: $confidence,
            review_decision: 'KEEP_PENDING',
            reviewer_name: $reviewer,
            review_time: $review_time,
            review_comment: $comment,
            status: 'APPROVED_PENDING_FORMALIZATION',
            created_from: 'V4.3_human_review_graph_enhancement',
            created_at: $created_at
        })
        RETURN n.candidate_id as cid
        """
        
        try:
            with self.driver.session() as session:
                result = session.run(query, cid=cid, head=head, tail=tail,
                                   relation=relation, evidence=evidence,
                                   source=source, priority=priority,
                                   confidence=confidence, reviewer=reviewer,
                                   review_time=review_time, comment=comment,
                                   created_at=datetime.now().isoformat())
                record = result.single()
                if record:
                    return {'success': True, 'cid': record['cid']}
                return {'success': False, 'error': 'Failed to create node'}
        except Exception as e:
            return {'success': False, 'error': str(e)}
            
    def write_all(self):
        """执行所有写入"""
        if not self.connect():
            logger.error("无法连接 Neo4j")
            return None
            
        candidates = self.load_completed()
        
        if not candidates:
            logger.warning("没有候选需要写入")
            self.close()
            return {'success': False, 'error': 'No candidates'}
            
        results = {
            'timestamp': datetime.now().isoformat(),
            'total': len(candidates),
            'alias_of': [],
            'belongs_to': [],
            'candidate_risk_chain': [],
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
                    
            elif action == 'CREATE_CANDIDATE_RISK_CHAIN':
                result = self.create_candidate_risk_chain(c)
                if result.get('success'):
                    results['candidate_risk_chain'].append(result)
                else:
                    results['errors'].append({'candidate': c.get('candidate_id'), 'error': result.get('error')})
                    
        self.close()
        
        output_path = os.path.join(self.outputs_dir, 'enhancement_write_results.json')
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(results, f, ensure_ascii=False, indent=2)
            
        logger.info(f"写入完成: {output_path}")
        return results


if __name__ == '__main__':
    base = "d:/杂/知识库与知识图谱/KnowledgeGraph-based-on-Raw-text-A27-main/v4_3_human_review_graph_enhancement_writeback"
    review_dir = os.path.join(base, 'review')
    outputs_dir = os.path.join(base, 'outputs')
    
    writer = EnhancementWriter(review_dir, outputs_dir)
    results = writer.write_all()
    
    if results:
        print(f"写入完成:")
        print(f"  ALIAS_OF: {len(results.get('alias_of', []))}")
        print(f"  BELONGS_TO: {len(results.get('belongs_to', []))}")
        print(f"  CandidateRiskChain: {len(results.get('candidate_risk_chain', []))}")
        print(f"  Errors: {len(results.get('errors', []))}")
    else:
        print("写入失败")
