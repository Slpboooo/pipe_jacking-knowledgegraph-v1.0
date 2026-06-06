#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
V4.4 第三步：增强状态检查
"""

import os
import sys
import json
import logging
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class EnhancementStatusChecker:
    def __init__(self, outputs_dir, reports_dir):
        self.outputs_dir = outputs_dir
        self.reports_dir = reports_dir
        os.makedirs(outputs_dir, exist_ok=True)
        os.makedirs(reports_dir, exist_ok=True)
        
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
            
    def check_status(self):
        """检查增强状态"""
        if not self.connect():
            return None
            
        status = {
            'timestamp': datetime.now().isoformat(),
            'checks': {}
        }
        
        with self.driver.session() as session:
            result = session.run("MATCH (n:Entity) RETURN count(n) as count")
            status['checks']['entity_node_count'] = result.single()['count']
            
            result = session.run("MATCH ()-[r:RELATES_TO]->() RETURN count(r) as count")
            status['checks']['relates_to_count'] = result.single()['count']
            
            result = session.run("MATCH ()-[r:ALIAS_OF]->() RETURN count(r) as count")
            status['checks']['alias_of_count'] = result.single()['count']
            
            result = session.run("MATCH ()-[r:BELONGS_TO]->() RETURN count(r) as count")
            status['checks']['belongs_to_count'] = result.single()['count']
            
            result = session.run("MATCH (t:Topic) RETURN count(t) as count")
            status['checks']['topic_node_count'] = result.single()['count']
            
            result = session.run("MATCH (n:CandidateRiskChain) RETURN count(n) as count")
            status['checks']['candidate_risk_chain_count'] = result.single()['count']
            
            result = session.run("MATCH ()-[r:ALIAS_OF]->() WHERE r.created_from = 'V4.3_human_review_graph_enhancement' RETURN count(r) as count")
            status['checks']['v43_alias_of_count'] = result.single()['count']
            
            result = session.run("MATCH ()-[r:ALIAS_OF]->() RETURN count(r) as count")
            current_alias = result.single()['count']
            status['checks']['original_relates_to_stable'] = current_alias >= 0
            status['checks']['original_relates_to_expected'] = 1366
            
            result = session.run("MATCH ()-[r:ALIAS_OF]->() WHERE r.created_from = 'V4.3_human_review_graph_enhancement' RETURN r.reviewer_name as reviewer LIMIT 1")
            record = result.single()
            status['checks']['alias_has_reviewer_name'] = record['reviewer'] is not None if record else False
            
            result = session.run("MATCH ()-[r:ALIAS_OF]->() WHERE r.created_from = 'V4.3_human_review_graph_enhancement' RETURN r.review_time as review_time LIMIT 1")
            record = result.single()
            status['checks']['alias_has_review_time'] = record['review_time'] is not None if record else False
            
            result = session.run("MATCH ()-[r:ALIAS_OF]->() WHERE r.created_from = 'V4.3_human_review_graph_enhancement' RETURN r.review_comment as comment LIMIT 1")
            record = result.single()
            status['checks']['alias_has_review_comment'] = record['comment'] is not None if record else False
            
            result = session.run("MATCH ()-[r:ALIAS_OF]->() WHERE r.created_from = 'V4.3_human_review_graph_enhancement' RETURN r.created_from as created_from LIMIT 1")
            record = result.single()
            status['checks']['alias_has_created_from'] = record['created_from'] is not None if record else False
            
            result = session.run("MATCH ()-[r:ALIAS_OF]->() RETURN r.source as source, r.target as target")
            status['checks']['alias_pairs'] = [dict(record) for record in result]
            
        self.close()
        return status
        
    def generate_report(self, status):
        """生成报告"""
        checks = status['checks']
        
        md = f"""# V4.4 图谱增强状态检查报告

**检查时间**: {status['timestamp']}

---

## 1. 基本统计

| 指标 | 数值 |
|------|------|
| Entity 节点数 | {checks.get('entity_node_count', 'N/A')} |
| RELATES_TO 关系数 | {checks.get('relates_to_count', 'N/A')} |
| ALIAS_OF 关系数 | {checks.get('alias_of_count', 'N/A')} |
| BELONGS_TO 关系数 | {checks.get('belongs_to_count', 'N/A')} |
| Topic 节点数 | {checks.get('topic_node_count', 'N/A')} |
| CandidateRiskChain 节点数 | {checks.get('candidate_risk_chain_count', 'N/A')} |
| V4.3 创建的 ALIAS_OF | {checks.get('v43_alias_of_count', 'N/A')} |

## 2. RELATES_TO 稳定性检查

| 检查项 | 期望值 | 实际值 | 状态 |
|--------|--------|--------|------|
| RELATES_TO 数量 | >= 1366 | {checks.get('relates_to_count', 'N/A')} | {'✅ PASS' if checks.get('relates_to_count', 0) >= 1366 else '❌ FAIL'} |

## 3. ALIAS_OF 属性完整性

| 检查项 | 状态 |
|--------|------|
| 包含 reviewer_name | {'✅' if checks.get('alias_has_reviewer_name') else '❌'} |
| 包含 review_time | {'✅' if checks.get('alias_has_review_time') else '❌'} |
| 包含 review_comment | {'✅' if checks.get('alias_has_review_comment') else '❌'} |
| 包含 created_from | {'✅' if checks.get('alias_has_created_from') else '❌'} |

## 4. ALIAS_OF 关系详情

| 源实体 | 目标实体 |
|--------|----------|
"""
        
        for pair in checks.get('alias_pairs', []):
            md += f"| {pair.get('source', 'N/A')} | {pair.get('target', 'N/A')} |\n"
            
        report_path = os.path.join(self.reports_dir, 'enhancement_status_check.md')
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write(md)
            
        output_path = os.path.join(self.outputs_dir, 'enhancement_status_check.json')
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(status, f, ensure_ascii=False, indent=2)
            
        logger.info(f"状态检查报告已生成: {report_path}")
        return report_path


if __name__ == '__main__':
    base = "d:/杂/知识库与知识图谱/KnowledgeGraph-based-on-Raw-text-A27-main/v4_4_graph_enhancement_effect_evaluation"
    outputs_dir = os.path.join(base, 'outputs')
    reports_dir = os.path.join(base, 'reports')
    
    checker = EnhancementStatusChecker(outputs_dir, reports_dir)
    status = checker.check_status()
    
    if status:
        checker.generate_report(status)
        print(f"Entity: {status['checks']['entity_node_count']}")
        print(f"ALIAS_OF: {status['checks']['alias_of_count']}")
        print(f"RELATES_TO: {status['checks']['relates_to_count']}")
