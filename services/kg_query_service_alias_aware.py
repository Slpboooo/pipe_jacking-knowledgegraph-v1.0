#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
V4.4 第五步：支持别名扩展的查询服务
"""

import os
import sys
import logging
from typing import List, Dict, Optional

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AliasAwareQueryService:
    def __init__(self):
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
            
    def get_alias_targets(self, entity_name: str) -> List[str]:
        """查询 entity_name 通过 ALIAS_OF 指向的标准实体"""
        if not self.driver:
            return []
            
        with self.driver.session() as session:
            query = """
            MATCH (s:Entity {name: $entity_name})-[r:ALIAS_OF]->(t:Entity)
            RETURN t.name as standard_entity
            """
            result = session.run(query, entity_name=entity_name)
            return [record['standard_entity'] for record in result]
            
    def get_alias_sources(self, entity_name: str) -> List[str]:
        """查询哪些实体通过 ALIAS_OF 指向 entity_name"""
        if not self.driver:
            return []
            
        with self.driver.session() as session:
            query = """
            MATCH (s:Entity)-[r:ALIAS_OF]->(t:Entity {name: $entity_name})
            RETURN s.name as alias_entity
            """
            result = session.run(query, entity_name=entity_name)
            return [record['alias_entity'] for record in result]
            
    def query_entity_with_alias(self, entity_name: str) -> Dict:
        """查询实体及其别名扩展"""
        if not self.driver:
            return {'error': 'Not connected'}
            
        result = {
            'entity_name': entity_name,
            'original_relations': [],
            'alias_expanded': False,
            'alias_targets': [],
            'expanded_relations': []
        }
        
        with self.driver.session() as session:
            query = """
            MATCH (s:Entity {name: $name})-[r:RELATES_TO]->(t:Entity)
            RETURN s.name as head, r.relation_cn as relation, t.name as tail,
                   r.evidence_text as evidence, r.source_file as source,
                   r.priority as priority, r.category as category, r.confidence as confidence
            """
            res = session.run(query, name=entity_name)
            result['original_relations'] = [dict(r) for r in res]
            
            targets = self.get_alias_targets(entity_name)
            result['alias_targets'] = targets
            
            for target in targets:
                query = """
                MATCH (s:Entity {name: $name})-[r:RELATES_TO]->(t:Entity)
                RETURN s.name as head, r.relation_cn as relation, t.name as tail,
                       r.evidence_text as evidence, r.source_file as source,
                       r.priority as priority, r.category as category, r.confidence as confidence
                """
                res = session.run(query, name=target)
                for r in res:
                    rec = dict(r)
                    rec['alias_used'] = True
                    rec['alias_source'] = entity_name
                    rec['alias_target'] = target
                    result['expanded_relations'].append(rec)
                    result['alias_expanded'] = True
                    
        return result
        
    def query_by_keyword_with_alias(self, keyword: str, fuzzy: bool = True) -> List[Dict]:
        """关键词查询，支持别名扩展"""
        if not self.driver:
            return []
            
        results = []
        
        with self.driver.session() as session:
            if fuzzy:
                query = """
                MATCH (s:Entity)-[r:RELATES_TO]->(t:Entity)
                WHERE s.name CONTAINS $keyword OR t.name CONTAINS $keyword
                RETURN s.name as head, r.relation_cn as relation, t.name as tail,
                       r.evidence_text as evidence, r.source_file as source,
                       r.priority as priority, r.category as category, r.confidence as confidence
                """
            else:
                query = """
                MATCH (s:Entity {name: $keyword})-[r:RELATES_TO]->(t:Entity)
                RETURN s.name as head, r.relation_cn as relation, t.name as tail,
                       r.evidence_text as evidence, r.source_file as source,
                       r.priority as priority, r.category as category, r.confidence as confidence
                """
                
            res = session.run(query, keyword=keyword)
            for r in res:
                rec = dict(r)
                rec['alias_used'] = False
                rec['alias_source'] = None
                rec['alias_target'] = None
                results.append(rec)
                
            targets = self.get_alias_targets(keyword)
            for target in targets:
                if fuzzy:
                    query = """
                    MATCH (s:Entity)-[r:RELATES_TO]->(t:Entity)
                    WHERE s.name CONTAINS $name OR t.name CONTAINS $name
                    RETURN s.name as head, r.relation_cn as relation, t.name as tail,
                           r.evidence_text as evidence, r.source_file as source,
                           r.priority as priority, r.category as category, r.confidence as confidence
                    """
                else:
                    query = """
                    MATCH (s:Entity {name: $name})-[r:RELATES_TO]->(t:Entity)
                    RETURN s.name as head, r.relation_cn as relation, t.name as tail,
                           r.evidence_text as evidence, r.source_file as source,
                           r.priority as priority, r.category as category, r.confidence as confidence
                    """
                    
                res = session.run(query, name=target)
                for r in res:
                    rec = dict(r)
                    rec['alias_used'] = True
                    rec['alias_source'] = keyword
                    rec['alias_target'] = target
                    results.append(rec)
                    
        return results
        
    def build_alias_expanded_context(self, project_conditions: Dict) -> Dict:
        """构建别名扩展上下文"""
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
                    
        results = []
        alias_summary = {'alias_used_count': 0, 'added_evidence_count': 0, 'added_relation_count': 0}
        
        for kw in keywords:
            query_results = self.query_by_keyword_with_alias(kw)
            
            alias_used_count = sum(1 for r in query_results if r.get('alias_used'))
            added_count = alias_used_count
            
            if alias_used_count > 0:
                alias_summary['alias_used_count'] += 1
                alias_summary['added_relation_count'] += added_count
                
            results.extend(query_results)
            
        unique_results = []
        seen = set()
        for r in results:
            key = f"{r.get('head')}|{r.get('relation')}|{r.get('tail')}"
            if key not in seen:
                seen.add(key)
                unique_results.append(r)
                
        return {
            'context': unique_results,
            'alias_summary': alias_summary,
            'keyword_count': len(keywords)
        }


if __name__ == '__main__':
    service = AliasAwareQueryService()
    if service.connect():
        targets = service.get_alias_targets('该顶管')
        print(f"别名目标: {targets}")
        result = service.query_entity_with_alias('顶管')
        print(f"查询结果: {len(result.get('expanded_relations', []))} 条")
        service.close()
