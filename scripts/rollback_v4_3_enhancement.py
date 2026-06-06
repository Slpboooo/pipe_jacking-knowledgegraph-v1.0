#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
V4.3 第十一步：回滚脚本
"""

import os
import sys
import json
import logging
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class RollbackService:
    def __init__(self, backups_dir, reports_dir):
        self.backups_dir = backups_dir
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
            
    def generate_rollback_script(self, dry_run=True):
        """生成回滚脚本"""
        rollback_cypher = """// V4.3 增强写入回滚脚本
// 生成时间: {timestamp}
// 注意: 默认不执行回滚，仅生成脚本供紧急情况下使用

// 1. 删除 V4.3 创建的 ALIAS_OF 关系
MATCH ()-[r:ALIAS_OF]->()
WHERE r.created_from = 'V4.3_human_review_graph_enhancement'
DELETE r;

// 2. 删除 V4.3 创建的 BELONGS_TO 关系
MATCH ()-[r:BELONGS_TO]->()
WHERE r.created_from = 'V4.3_human_review_graph_enhancement'
DELETE r;

// 3. 删除 V4.3 创建的 Topic 节点（如果没有其他关系）
MATCH (t:Topic)
WHERE NOT EXISTS(()-[]->(t)) AND NOT EXISTS((t)-[]->())
DELETE t;

// 4. 删除 V4.3 创建的 CandidateRiskChain 节点
MATCH (n:CandidateRiskChain)
WHERE n.created_from = 'V4.3_human_review_graph_enhancement'
DELETE n;

// 注意: 此脚本不删除任何原始 Entity 节点
// 注意: 此脚本不删除任何原始 RELATES_TO 关系
""".format(timestamp=datetime.now().isoformat())
        
        rollback_path = os.path.join(self.backups_dir, 'rollback_v4_3_enhancement.cypher')
        with open(rollback_path, 'w', encoding='utf-8') as f:
            f.write(rollback_cypher)
            
        md = f"""# V4.3 回滚计划报告

**生成时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

---

## 回滚操作

### 1. ALIAS_OF 关系
删除所有 `created_from = 'V4.3_human_review_graph_enhancement'` 的 ALIAS_OF 关系。

### 2. BELONGS_TO 关系
删除所有 `created_from = 'V4.3_human_review_graph_enhancement'` 的 BELONGS_TO 关系。

### 3. Topic 节点
删除没有其他关系的孤立 Topic 节点。

### 4. CandidateRiskChain 节点
删除所有 `created_from = 'V4.3_human_review_graph_enhancement'` 的 CandidateRiskChain 节点。

---

## 安全保证

- ✅ 不删除任何原始 Entity 节点
- ✅ 不删除任何原始 RELATES_TO 关系
- ✅ 不修改原始关系属性
- ✅ 不影响其他阶段创建的增强关系（如果 created_from 不同）

## 回滚脚本位置

`backups/rollback_v4_3_enhancement.cypher`

## 回滚方法

1. 备份当前图谱状态
2. 打开 `rollback_v4_3_enhancement.cypher`
3. 在 Neo4j Browser 或 Cypher Shell 中执行
4. 验证回滚结果

---

**警告**: 执行回滚前请确保已备份当前状态！
"""
        
        report_path = os.path.join(self.reports_dir, 'rollback_plan_report.md')
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write(md)
            
        logger.info(f"回滚脚本已生成: {rollback_path}")
        return rollback_path, report_path


if __name__ == '__main__':
    base = "d:/杂/知识库与知识图谱/KnowledgeGraph-based-on-Raw-text-A27-main/v4_3_human_review_graph_enhancement_writeback"
    backups_dir = os.path.join(base, 'backups')
    reports_dir = os.path.join(base, 'reports')
    
    service = RollbackService(backups_dir, reports_dir)
    cypher_path, report_path = service.generate_rollback_script()
    print(f"回滚脚本已生成: {cypher_path}")
    print(f"回滚报告已生成: {report_path}")
