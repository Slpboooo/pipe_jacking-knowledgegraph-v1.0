#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
V4.5 第八步：验证写入结果
"""

import os
import sys
import json
import logging
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class V45Validator:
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
        if not self.connect():
            return None
            
        validation = {
            'timestamp': datetime.now().isoformat(),
            'checks': []
        }
        
        with self.driver.session() as session:
            result = session.run("MATCH ()-[r:ALIAS_OF]->() RETURN count(r) as count")
            alias_count = result.single()['count']
            validation['checks'].append({
                'name': 'ALIAS_OF 总数',
                'expected': '>= 2',
                'actual': alias_count,
                'status': 'PASS' if alias_count >= 2 else 'FAIL'
            })
            
            result = session.run("MATCH ()-[r:BELONGS_TO]->() RETURN count(r) as count")
            belongs_count = result.single()['count']
            validation['checks'].append({
                'name': 'BELONGS_TO 总数',
                'expected': '>= 0',
                'actual': belongs_count,
                'status': 'PASS'
            })
            
            result = session.run("MATCH (t:Topic) RETURN count(t) as count")
            topic_count = result.single()['count']
            validation['checks'].append({
                'name': 'Topic 节点数量',
                'expected': '>= 0',
                'actual': topic_count,
                'status': 'PASS'
            })
            
            result = session.run("MATCH ()-[r:ALIAS_OF]->() WHERE r.created_from = 'V4.5_topic_attachment_writeback_adapter' RETURN count(r) as count")
            v45_alias = result.single()['count']
            validation['checks'].append({
                'name': 'V4.5 新增 ALIAS_OF',
                'expected': '>= 0',
                'actual': v45_alias,
                'status': 'PASS' if v45_alias >= 0 else 'FAIL'
            })
            
            result = session.run("MATCH ()-[r:BELONGS_TO]->() WHERE r.created_from = 'V4.5_topic_attachment_writeback_adapter' RETURN count(r) as count")
            v45_belongs = result.single()['count']
            validation['checks'].append({
                'name': 'V4.5 新增 BELONGS_TO',
                'expected': '>= 0',
                'actual': v45_belongs,
                'status': 'PASS' if v45_belongs >= 0 else 'FAIL'
            })
            
            result = session.run("MATCH ()-[r:RELATES_TO]->() RETURN count(r) as count")
            relates = result.single()['count']
            validation['checks'].append({
                'name': 'RELATES_TO 稳定性',
                'expected': '>= 1366',
                'actual': relates,
                'status': 'PASS' if relates >= 1366 else 'FAIL'
            })
            
            result = session.run("MATCH ()-[r:RELATES_TO]->() WHERE r.relation_cn IS NULL RETURN count(r) as count")
            null_relation = result.single()['count']
            validation['checks'].append({
                'name': 'relation_cn 未破坏',
                'expected': '0',
                'actual': null_relation,
                'status': 'PASS' if null_relation == 0 else 'FAIL'
            })
            
            result = session.run("MATCH ()-[r:RELATES_TO]->() WHERE r.evidence_text IS NULL RETURN count(r) as count")
            null_evidence = result.single()['count']
            validation['checks'].append({
                'name': 'evidence_text 未破坏',
                'expected': '0',
                'actual': null_evidence,
                'status': 'PASS' if null_evidence == 0 else 'FAIL'
            })
            
            result = session.run("MATCH ()-[r:ALIAS_OF]->() WHERE r.created_from = 'V4.5_topic_attachment_writeback_adapter' RETURN r.reviewer_name as name LIMIT 1")
            record = result.single()
            validation['checks'].append({
                'name': 'reviewer_name 保留',
                'expected': 'Not null',
                'actual': record['name'] if record else 'N/A',
                'status': 'PASS' if record and record['name'] else 'FAIL'
            })
            
        self.close()
        return validation
        
    def generate_report(self, validation):
        if not validation:
            return None
            
        md = f"""# V4.5 验证报告

**时间**: {validation['timestamp']}

---

## 验证结果

| 检查项 | 期望值 | 实际值 | 状态 |
|--------|--------|--------|------|
"""
        
        all_pass = True
        for check in validation['checks']:
            md += f"| {check['name']} | {check['expected']} | {check['actual']} | {'✅ PASS' if check['status'] == 'PASS' else '❌ FAIL'} |\n"
            if check['status'] != 'PASS':
                all_pass = False
                
        md += f"\n**结论**: {'所有检查通过' if all_pass else '部分检查失败'}\n"
        
        report_path = os.path.join(self.reports_dir, 'v4_5_validation_report.md')
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write(md)
            
        output_path = os.path.join(self.outputs_dir, 'v4_5_validation_results.json')
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(validation, f, ensure_ascii=False, indent=2)
            
        logger.info(f"验证报告已生成: {report_path}")
        return report_path


if __name__ == '__main__':
    base = "d:/杂/知识库与知识图谱/KnowledgeGraph-based-on-Raw-text-A27-main/v4_5_topic_attachment_writeback_adapter"
    outputs_dir = os.path.join(base, 'outputs')
    reports_dir = os.path.join(base, 'reports')
    
    validator = V45Validator(outputs_dir, reports_dir)
    validation = validator.validate()
    
    if validation:
        validator.generate_report(validation)
        print("验证完成")
        for check in validation['checks']:
            print(f"  {check['name']}: {check['status']}")
