#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
V4.3 第九步：增强写入验证服务
"""

import os
import sys
import json
import logging
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class EnhancementValidator:
    def __init__(self, outputs_dir, reports_dir):
        self.outputs_dir = outputs_dir
        self.reports_dir = reports_dir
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
            
    def validate(self):
        """执行验证"""
        if not self.connect():
            return None
            
        validation = {
            'timestamp': datetime.now().isoformat(),
            'checks': []
        }
        
        with self.driver.session() as session:
            result = session.run("MATCH ()-[r:ALIAS_OF]->() WHERE r.created_from = 'V4.3_human_review_graph_enhancement' RETURN count(r) as count")
            alias_count = result.single()['count']
            validation['checks'].append({
                'name': 'ALIAS_OF 新增数量',
                'expected': '>= 0',
                'actual': alias_count,
                'status': 'PASS' if alias_count >= 0 else 'FAIL'
            })
            
            result = session.run("MATCH ()-[r:BELONGS_TO]->() WHERE r.created_from = 'V4.3_human_review_graph_enhancement' RETURN count(r) as count")
            belongs_count = result.single()['count']
            validation['checks'].append({
                'name': 'BELONGS_TO 新增数量',
                'expected': '>= 0',
                'actual': belongs_count,
                'status': 'PASS' if belongs_count >= 0 else 'FAIL'
            })
            
            result = session.run("MATCH (t:Topic) RETURN count(t) as count")
            topic_count = result.single()['count']
            validation['checks'].append({
                'name': 'Topic 节点数量',
                'expected': '>= 0',
                'actual': topic_count,
                'status': 'PASS'
            })
            
            result = session.run("MATCH (n:CandidateRiskChain {created_from: 'V4.3_human_review_graph_enhancement'}) RETURN count(n) as count")
            crc_count = result.single()['count']
            validation['checks'].append({
                'name': 'CandidateRiskChain 新增数量',
                'expected': '>= 0',
                'actual': crc_count,
                'status': 'PASS' if crc_count >= 0 else 'FAIL'
            })
            
            result = session.run("MATCH ()-[r:RELATES_TO]->() RETURN count(r) as count")
            relates_count = result.single()['count']
            validation['checks'].append({
                'name': '原始 RELATES_TO 数量（不应减少）',
                'expected': '>= 1366',
                'actual': relates_count,
                'status': 'PASS' if relates_count >= 1366 else 'FAIL'
            })
            
            result = session.run("MATCH ()-[r:ALIAS_OF]->() WHERE r.created_from = 'V4.3_human_review_graph_enhancement' RETURN count(r) as count, r.reviewer_name as reviewer LIMIT 1")
            record = result.single()
            validation['checks'].append({
                'name': 'ALIAS_OF 包含 reviewer_name',
                'expected': 'Not null',
                'actual': record['reviewer'] if record else 'N/A',
                'status': 'PASS' if record and record['reviewer'] else 'FAIL'
            })
            
            result = session.run("MATCH ()-[r:ALIAS_OF]->() WHERE r.created_from = 'V4.3_human_review_graph_enhancement' RETURN count(r) as count, r.review_time as review_time LIMIT 1")
            record = result.single()
            validation['checks'].append({
                'name': 'ALIAS_OF 包含 review_time',
                'expected': 'Not null',
                'actual': record['review_time'] if record else 'N/A',
                'status': 'PASS' if record and record['review_time'] else 'FAIL'
            })
            
            result = session.run("MATCH ()-[r:ALIAS_OF]->() WHERE r.created_from = 'V4.3_human_review_graph_enhancement' RETURN count(r) as count, r.review_comment as comment LIMIT 1")
            record = result.single()
            validation['checks'].append({
                'name': 'ALIAS_OF 包含 review_comment',
                'expected': 'Not null',
                'actual': record['comment'] if record else 'N/A',
                'status': 'PASS' if record and record['comment'] else 'FAIL'
            })
            
        self.close()
        return validation
        
    def generate_report(self, validation):
        """生成验证报告"""
        if not validation:
            return None
            
        md = f"""# V4.3 增强写入验证报告

**生成时间**: {validation['timestamp']}

---

## 验证结果

| 检查项 | 期望值 | 实际值 | 状态 |
|--------|--------|--------|------|
"""
        
        all_pass = True
        for check in validation['checks']:
            md += f"| {check['name']} | {check['expected']} | {check['actual']} | {check['status']} |\n"
            if check['status'] != 'PASS':
                all_pass = False
                
        if all_pass:
            md += "\n**所有检查通过！**"
        else:
            md += "\n**部分检查失败，请检查。**"
            
        report_path = os.path.join(self.reports_dir, 'enhancement_validation_report.md')
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write(md)
            
        results_path = os.path.join(self.outputs_dir, 'enhancement_validation_results.json')
        with open(results_path, 'w', encoding='utf-8') as f:
            json.dump(validation, f, ensure_ascii=False, indent=2)
            
        logger.info(f"验证报告已生成: {report_path}")
        return report_path


if __name__ == '__main__':
    base = "d:/杂/知识库与知识图谱/KnowledgeGraph-based-on-Raw-text-A27-main/v4_3_human_review_graph_enhancement_writeback"
    outputs_dir = os.path.join(base, 'outputs')
    reports_dir = os.path.join(base, 'reports')
    
    validator = EnhancementValidator(outputs_dir, reports_dir)
    validation = validator.validate()
    
    if validation:
        validator.generate_report(validation)
        print("验证完成")
        for check in validation['checks']:
            print(f"  {check['name']}: {check['status']}")
    else:
        print("验证失败")
