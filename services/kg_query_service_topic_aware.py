#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
V4.5 第九步：主题查询服务
"""

import os
import sys
import logging
from typing import List, Dict

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class TopicAwareQueryService:
    def __init__(self):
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
            
    def get_topics(self) -> List[str]:
        """获取所有 Topic"""
        if not self.driver:
            return []
            
        with self.driver.session() as session:
            result = session.run("MATCH (t:Topic) RETURN t.name as name")
            return [record['name'] for record in result]
            
    def get_entities_by_topic(self, topic_name: str) -> List[Dict]:
        """获取某主题下的所有实体"""
        if not self.driver:
            return []
            
        with self.driver.session() as session:
            query = """
            MATCH (e:Entity)-[r:BELONGS_TO]->(t:Topic {name: $topic})
            RETURN e.name as entity, t.name as topic, 
                   r.created_from as created_from, r.reviewer_name as reviewer
            """
            result = session.run(query, topic=topic_name)
            return [dict(record) for record in result]
            
    def query_topic_subgraph(self, topic_name: str) -> Dict:
        """查询主题子图"""
        if not self.driver:
            return {}
            
        entities = self.get_entities_by_topic(topic_name)
        
        subgraph = {
            'topic': topic_name,
            'entities': [],
            'relations': []
        }
        
        for ent in entities:
            entity_name = ent['entity']
            
            with self.driver.session() as session:
                query = """
                MATCH (e:Entity {name: $name})-[r:RELATES_TO]->(t:Entity)
                RETURN e.name as head, r.relation_cn as relation, t.name as tail,
                       r.evidence_text as evidence, r.source_file as source,
                       r.priority as priority, r.category as category
                """
                result = session.run(query, name=entity_name)
                
                for record in result:
                    subgraph['relations'].append({
                        'entity': entity_name,
                        'head': record['head'],
                        'relation': record['relation'],
                        'tail': record['tail'],
                        'evidence': record['evidence'],
                        'source': record['source'],
                        'priority': record['priority'],
                        'topic_used': True
                    })
                    
            subgraph['entities'].append(entity_name)
            
        return subgraph
        
    def build_topic_context(self, project_conditions: Dict) -> Dict:
        """构建主题上下文"""
        keywords = []
        
        for section in ['engineering_object', 'geology', 'surrounding_environment',
                       'design_parameters', 'monitoring_focus']:
            if section in project_conditions:
                cond = project_conditions[section]
                if isinstance(cond, dict):
                    for v in cond.values():
                        if isinstance(v, str):
                            keywords.append(v)
                elif isinstance(cond, list):
                    keywords.extend(cond)
                    
        all_context = []
        used_topics = set()
        
        topics = self.get_topics()
        
        for topic in topics:
            for kw in keywords:
                if kw in topic or topic in kw:
                    subgraph = self.query_topic_subgraph(topic)
                    if subgraph.get('relations'):
                        all_context.extend(subgraph['relations'])
                        used_topics.add(topic)
                        
        return {
            'context': all_context,
            'used_topics': list(used_topics),
            'topic_count': len(used_topics)
        }


if __name__ == '__main__':
    service = TopicAwareQueryService()
    if service.connect():
        topics = service.get_topics()
        print(f"Topics: {topics}")
        service.close()
