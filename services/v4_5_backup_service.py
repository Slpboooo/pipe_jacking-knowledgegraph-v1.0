#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
V4.5 第五步：写入前备份
"""

import os
import sys
import json
import logging
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class V45BackupService:
    def __init__(self, backups_dir):
        self.backups_dir = backups_dir
        os.makedirs(backups_dir, exist_ok=True)
        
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
            
    def backup(self):
        """执行备份"""
        if not self.connect():
            return None
            
        backup = {
            'timestamp': datetime.now().isoformat(),
            'alias_of': [],
            'belongs_to': [],
            'topics': [],
            'relates_to_count': 0
        }
        
        with self.driver.session() as session:
            result = session.run("MATCH ()-[r:ALIAS_OF]->() RETURN r, startNode(r).name as source, endNode(r).name as target")
            for record in result:
                backup['alias_of'].append({
                    'source': record['source'],
                    'target': record['target'],
                    'properties': dict(record['r'])
                })
                
            result = session.run("MATCH ()-[r:BELONGS_TO]->() RETURN r, startNode(r).name as entity, endNode(r).name as topic")
            for record in result:
                backup['belongs_to'].append({
                    'entity': record['entity'],
                    'topic': record['topic'],
                    'properties': dict(record['r'])
                })
                
            result = session.run("MATCH (t:Topic) RETURN t")
            for record in result:
                backup['topics'].append(dict(record['t']))
                
            result = session.run("MATCH ()-[r:RELATES_TO]->() RETURN count(r) as count")
            backup['relates_to_count'] = result.single()['count']
            
        self.close()
        
        jsonl_path = os.path.join(self.backups_dir, 'pre_v4_5_backup.jsonl')
        with open(jsonl_path, 'w', encoding='utf-8') as f:
            f.write(json.dumps(backup, ensure_ascii=False, indent=2))
            
        csv_lines = "type,source,target,properties\n"
        for a in backup['alias_of']:
            csv_lines += f"ALIAS_OF,{a['source']},{a['target']},{json.dumps(a['properties'], ensure_ascii=False)}\n"
        for b in backup['belongs_to']:
            csv_lines += f"BELONGS_TO,{b['entity']},{b['topic']},{json.dumps(b['properties'], ensure_ascii=False)}\n"
            
        csv_path = os.path.join(self.backups_dir, 'pre_v4_5_backup.csv')
        with open(csv_path, 'w', encoding='utf-8') as f:
            f.write(csv_lines)
            
        logger.info(f"备份完成: ALIAS_OF={len(backup['alias_of'])}, BELONGS_TO={len(backup['belongs_to'])}, Topics={len(backup['topics'])}, RELATES_TO={backup['relates_to_count']}")
        return backup


if __name__ == '__main__':
    base = "d:/杂/知识库与知识图谱/KnowledgeGraph-based-on-Raw-text-A27-main/v4_5_topic_attachment_writeback_adapter"
    backups_dir = os.path.join(base, 'backups')
    
    service = V45BackupService(backups_dir)
    backup = service.backup()
    
    if backup:
        print(f"ALIAS_OF: {len(backup['alias_of'])}")
        print(f"BELONGS_TO: {len(backup['belongs_to'])}")
        print(f"Topics: {len(backup['topics'])}")
        print(f"RELATES_TO: {backup['relates_to_count']}")
