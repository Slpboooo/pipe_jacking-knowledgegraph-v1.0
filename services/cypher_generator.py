#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
V4.2 第十一步：生成 Cypher 候选脚本
只生成候选脚本，不执行
"""

import os
import sys
import csv
import json
import logging
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class CypherCandidateGenerator:
    def __init__(self, outputs_dir):
        self.outputs_dir = outputs_dir
        self.cypher_dir = os.path.join(os.path.dirname(outputs_dir), 'cypher')
        os.makedirs(self.cypher_dir, exist_ok=True)
        
    def load_alias_candidates(self):
        """加载别名候选"""
        filepath = os.path.join(self.outputs_dir, 'alias_of_candidates.csv')
        if not os.path.exists(filepath):
            return []
            
        candidates = []
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    if row.get('review_status') == 'PENDING':
                        candidates.append(row)
        except Exception as e:
            logger.error(f"读取别名候选失败: {e}")
            
        return candidates
        
    def load_topic_candidates(self):
        """加载主题挂接候选"""
        filepath = os.path.join(self.outputs_dir, 'topic_attachment_candidates.csv')
        if not os.path.exists(filepath):
            return []
            
        candidates = []
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    if row.get('review_status') == 'PENDING':
                        candidates.append(row)
        except Exception as e:
            logger.error(f"读取主题挂接候选失败: {e}")
            
        return candidates
        
    def load_risk_chain_candidates(self):
        """加载风险链候选"""
        filepath = os.path.join(self.outputs_dir, 'risk_chain_candidates.csv')
        if not os.path.exists(filepath):
            return []
            
        candidates = []
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    if row.get('review_status') == 'PENDING':
                        candidates.append(row)
        except Exception as e:
            logger.error(f"读取风险链候选失败: {e}")
            
        return candidates
        
    def generate_alias_of_cypher(self):
        """生成 ALIAS_OF 候选 Cypher"""
        candidates = self.load_alias_candidates()
        
        header = """// WARNING: This is candidate Cypher only.
// Do not execute before human review.

// V4.2 ALIAS_OF 候选关系 Cypher 脚本
// 生成时间: {timestamp}
// 用途: 为别名实体创建 ALIAS_OF 关系（待人工审核后执行）
// 注意: 执行前请备份数据库

""".format(timestamp=datetime.now().isoformat())
        
        cypher_statements = []
        
        for c in candidates:
            source = c.get('source_entity', '').replace("'", "\\'")
            target = c.get('target_entity', '').replace("'", "\\'")
            reason = c.get('reason', '').replace("'", "\\'")
            confidence = c.get('confidence', 'MEDIUM')
            
            cypher_statements.append(f"""// {reason}
// Confidence: {confidence}
MATCH (s:Entity {{name: '{source}'}})
MATCH (t:Entity {{name: '{target}'}})
WHERE s IS NOT NULL AND t IS NOT NULL
CREATE (s)-[:ALIAS_OF {{
    source: 'v42_candidate',
    confidence: '{confidence}',
    reason: '{reason}',
    candidate_id: '{c.get('alias_id', '')}',
    created_at: '{datetime.now().isoformat()}',
    review_status: 'PENDING'
}}]->(t);
""")
        
        content = header + '\n\n'.join(cypher_statements)
        
        filepath = os.path.join(self.cypher_dir, 'proposed_alias_of.cypher')
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
            
        logger.info(f"ALIAS_OF 候选 Cypher 已生成: {filepath}")
        return filepath
        
    def generate_belongs_to_cypher(self):
        """生成 BELONGS_TO 候选 Cypher"""
        candidates = self.load_topic_candidates()
        
        header = """// WARNING: This is candidate Cypher only.
// Do not execute before human review.

// V4.2 BELONGS_TO 候选关系 Cypher 脚本
// 生成时间: {timestamp}
// 用途: 为实体创建 BELONGS_TO 主题挂接关系（待人工审核后执行）
// 注意: 执行前请备份数据库

""".format(timestamp=datetime.now().isoformat())
        
        cypher_statements = []
        
        for c in candidates:
            entity = c.get('entity_name', '').replace("'", "\\'")
            topic_name = c.get('topic_name', '').replace("'", "\\'")
            topic_id = c.get('topic_id', '').replace("'", "\\'")
            confidence = c.get('confidence', 'MEDIUM')
            
            cypher_statements.append(f"""// {entity} -> {topic_name}
// Confidence: {confidence}
MATCH (e:Entity {{name: '{entity}'}})
MERGE (t:Topic {{topic_id: '{topic_id}', name: '{topic_name}'}})
WHERE e IS NOT NULL
CREATE (e)-[:BELONGS_TO {{
    source: 'v42_candidate',
    confidence: '{confidence}',
    topic_id: '{topic_id}',
    candidate_id: '{c.get('attachment_id', '')}',
    created_at: '{datetime.now().isoformat()}',
    review_status: 'PENDING'
}}]->(t);
""")
        
        content = header + '\n\n'.join(cypher_statements)
        
        filepath = os.path.join(self.cypher_dir, 'proposed_belongs_to.cypher')
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
            
        logger.info(f"BELONGS_TO 候选 Cypher 已生成: {filepath}")
        return filepath
        
    def generate_risk_chain_cypher(self):
        """生成风险链候选 Cypher"""
        candidates = self.load_risk_chain_candidates()
        
        header = """// WARNING: This is candidate Cypher only.
// Do not execute before human review.

// V4.2 风险链补强候选 Cypher 脚本
// 生成时间: {timestamp}
// 用途: 为风险链条创建 RELATES_TO 关系（待人工审核后执行）
// 注意: 执行前请备份数据库

""".format(timestamp=datetime.now().isoformat())
        
        cypher_statements = []
        
        for c in candidates:
            head = c.get('head_entity', '').replace("'", "\\'")
            relation = c.get('suggested_relation', '').replace("'", "\\'")
            tail = c.get('tail_entity', '').replace("'", "\\'")
            evidence = c.get('evidence_text', '')[:200].replace("'", "\\'") if c.get('evidence_text') else ''
            source = c.get('source_file', '').replace("'", "\\'")
            priority = c.get('priority', 'P3')
            confidence = c.get('confidence', 'MEDIUM')
            
            cypher_statements.append(f"""// {head} -[{relation}]-> {tail}
// Priority: {priority}, Confidence: {confidence}
// Evidence: {evidence[:100]}...
MATCH (h:Entity {{name: '{head}'}})
MATCH (t:Entity {{name: '{tail}'}})
WHERE h IS NOT NULL AND t IS NOT NULL
CREATE (h)-[:RELATES_TO {{
    relation_cn: '{relation}',
    source: 'v42_risk_chain',
    confidence: '{confidence}',
    priority: '{priority}',
    evidence_text: '{evidence}',
    source_file: '{source}',
    candidate_id: '{c.get('chain_id', '')}',
    created_at: '{datetime.now().isoformat()}',
    review_status: 'PENDING'
}}]->(t);
""")
        
        content = header + '\n\n'.join(cypher_statements)
        
        filepath = os.path.join(self.cypher_dir, 'proposed_risk_chain.cypher')
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
            
        logger.info(f"风险链候选 Cypher 已生成: {filepath}")
        return filepath
        
    def generate_all(self):
        """生成所有候选 Cypher"""
        self.generate_alias_of_cypher()
        self.generate_belongs_to_cypher()
        self.generate_risk_chain_cypher()
        

if __name__ == '__main__':
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    outputs_dir = os.path.join(base_dir, 'outputs')
    
    generator = CypherCandidateGenerator(outputs_dir)
    generator.generate_all()
