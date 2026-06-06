#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
V4.3 第六步：增强写入备份服务
"""

import os
import sys
import json
import logging
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class Neo4jEnhancementBackupService:
    def __init__(self, backups_dir):
        self.backups_dir = backups_dir
        os.makedirs(backups_dir, exist_ok=True)
        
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
            
    def backup_existing_relations(self):
        """备份现有 ALIAS_OF 和 BELONGS_TO 关系"""
        if not self.driver:
            return {}
            
        backup = {
            'timestamp': datetime.now().isoformat(),
            'alias_of': [],
            'belongs_to': [],
            'topics': [],
            'candidate_risk_chains': []
        }
        
        with self.driver.session() as session:
            result = session.run("MATCH ()-[r:ALIAS_OF]->() RETURN r, startNode(r).name as source, endNode(r).name as target")
            for record in result:
                backup['alias_of'].append({
                    'source': record['source'],
                    'target': record['target'],
                    'properties': dict(record['r'])
                })
                
            result = session.run("MATCH ()-[r:BELONGS_TO]->(t:Topic) RETURN r, startNode(r).name as entity, t.name as topic")
            for record in result:
                backup['belongs_to'].append({
                    'entity': record['entity'],
                    'topic': record['topic'],
                    'properties': dict(record['r'])
                })
                
            result = session.run("MATCH (t:Topic) RETURN t")
            for record in result:
                backup['topics'].append(dict(record['t']))
                
            result = session.run("MATCH (n:CandidateRiskChain) RETURN n")
            for record in result:
                backup['candidate_risk_chains'].append(dict(record['n']))
                
        return backup
        
    def save_backup(self, backup):
        """保存备份"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        jsonl_path = os.path.join(self.backups_dir, f'pre_v4_3_enhancement_backup_{timestamp}.jsonl')
        csv_path = os.path.join(self.backups_dir, f'pre_v4_3_enhancement_backup_{timestamp}.csv')
        
        with open(jsonl_path, 'w', encoding='utf-8') as f:
            f.write(json.dumps(backup, ensure_ascii=False, indent=2))
            
        alias_csv = f"type,source,target,properties\n"
        for a in backup.get('alias_of', []):
            alias_csv += f"ALIAS_OF,{a['source']},{a['target']},{json.dumps(a['properties'], ensure_ascii=False)}\n"
        for b in backup.get('belongs_to', []):
            alias_csv += f"BELONGS_TO,{b['entity']},{b['topic']},{json.dumps(b['properties'], ensure_ascii=False)}\n"
            
        with open(csv_path, 'w', encoding='utf-8') as f:
            f.write(alias_csv)
            
        latest_jsonl = os.path.join(self.backups_dir, 'pre_v4_3_enhancement_backup.jsonl')
        latest_csv = os.path.join(self.backups_dir, 'pre_v4_3_enhancement_backup.csv')
        
        import shutil
        shutil.copy(jsonl_path, latest_jsonl)
        shutil.copy(csv_path, latest_csv)
        
        logger.info(f"备份完成: {latest_jsonl}")
        return latest_jsonl, latest_csv
        
    def run_backup(self):
        """执行备份"""
        if not self.connect():
            logger.warning("无法连接 Neo4j，跳过备份")
            return None, None
            
        backup = self.backup_existing_relations()
        self.close()
        
        if backup:
            return self.save_backup(backup)
        return None, None


if __name__ == '__main__':
    base = "d:/杂/知识库与知识图谱/KnowledgeGraph-based-on-Raw-text-A27-main/v4_3_human_review_graph_enhancement_writeback"
    backups_dir = os.path.join(base, 'backups')
    
    service = Neo4jEnhancementBackupService(backups_dir)
    jsonl_path, csv_path = service.run_backup()
    
    if jsonl_path:
        print(f"备份完成: {jsonl_path}")
    else:
        print("备份失败")
