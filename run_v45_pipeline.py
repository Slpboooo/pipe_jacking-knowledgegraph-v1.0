#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
V4.5 主入口脚本
"""

import os
import sys
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


class V45Pipeline:
    def __init__(self, base_dir=None):
        self.base_dir = base_dir or "d:/杂/知识库与知识图谱/KnowledgeGraph-based-on-Raw-text-A27-main/v4_5_topic_attachment_writeback_adapter"
        self.outputs_dir = os.path.join(self.base_dir, 'outputs')
        self.review_dir = os.path.join(self.base_dir, 'review')
        self.reports_dir = os.path.join(self.base_dir, 'reports')
        self.backups_dir = os.path.join(self.base_dir, 'backups')
        
        os.makedirs(self.outputs_dir, exist_ok=True)
        os.makedirs(self.review_dir, exist_ok=True)
        os.makedirs(self.reports_dir, exist_ok=True)
        os.makedirs(self.backups_dir, exist_ok=True)
        
    def run_step_3_candidates(self):
        """第三步：筛选候选"""
        logger.info("第三步：筛选候选")
        from services.select_v4_5_write_candidates import V45CandidateSelector
        selector = V45CandidateSelector(self.outputs_dir)
        if selector.connect():
            candidates = selector.select_candidates()
            selector.save_candidates(candidates)
            selector.close()
            
            alias = sum(1 for c in candidates if c['candidate_type'] == 'ALIAS_OF' and c['write_allowed'])
            belongs = sum(1 for c in candidates if c['candidate_type'] == 'BELONGS_TO' and c['write_allowed'])
            logger.info(f"可写入: ALIAS_OF={alias}, BELONGS_TO={belongs}")
        return True
        
    def run_step_4_review(self):
        """第四步：模拟审核"""
        logger.info("第四步：模拟审核")
        from services.mock_v4_5_review_service import MockV45ReviewService
        service = MockV45ReviewService(self.outputs_dir, self.review_dir)
        completed = service.review_all()
        service.save_completed(completed)
        stats = service.get_stats(completed)
        logger.info(f"审核完成: {stats}")
        return stats
        
    def run_step_5_backup(self):
        """第五步：备份"""
        logger.info("第五步：备份")
        from services.v4_5_backup_service import V45BackupService
        service = V45BackupService(self.backups_dir)
        backup = service.backup()
        return backup is not None
        
    def run_step_7_write(self):
        """第七步：写入"""
        logger.info("第七步：写入")
        from services.v4_5_writer import V45Writer
        import csv
        writer = V45Writer(self.review_dir, self.outputs_dir)
        results = writer.write_all()
        if results:
            logger.info(f"ALIAS_OF={len(results.get('alias_of', []))}, BELONGS_TO={len(results.get('belongs_to', []))}")
        return results
        
    def run_step_8_validate(self):
        """第八步：验证"""
        logger.info("第八步：验证")
        from scripts.validate_v4_5_write import V45Validator
        validator = V45Validator(self.outputs_dir, self.reports_dir)
        validation = validator.validate()
        if validation:
            validator.generate_report(validation)
            passed = sum(1 for c in validation['checks'] if c['status'] == 'PASS')
            total = len(validation['checks'])
            logger.info(f"验证: {passed}/{total} 通过")
        return validation
        
    def run_step_10_dry_run(self):
        """第六步：生成 dry-run 报告"""
        logger.info("第六步：Dry-run")
        md = """# V4.5 Dry-run 报告

## 待写入候选

| ID | 类型 | 源实体 | 目标实体 | 可写入 |
|----|------|--------|----------|--------|
"""
        
        import csv
        path = os.path.join(self.outputs_dir, 'v4_5_write_candidates.csv')
        if os.path.exists(path):
            with open(path, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    md += f"| {row.get('candidate_id', '')} | {row.get('candidate_type', '')} | {row.get('source_entity', '')} | {row.get('target_entity', '')} | {row.get('write_allowed', '')} |\n"
                    
        report_path = os.path.join(self.reports_dir, 'v4_5_dry_run_report.md')
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write(md)
            
        logger.info(f"Dry-run 报告已生成")
        return True
        
    def run_step_11_rollback(self):
        """第十四步：回滚脚本"""
        logger.info("第十四步：回滚脚本")
        
        cypher = """// V4.5 回滚脚本
// 生成时间: {timestamp}
// 注意: 默认不执行回滚

// 删除 V4.5 创建的 ALIAS_OF
MATCH ()-[r:ALIAS_OF]->()
WHERE r.created_from = 'V4.5_topic_attachment_writeback_adapter'
DELETE r;

// 删除 V4.5 创建的 BELONGS_TO
MATCH ()-[r:BELONGS_TO]->()
WHERE r.created_from = 'V4.5_topic_attachment_writeback_adapter'
DELETE r;

// 删除无其他关系的 Topic 节点
MATCH (t:Topic)
WHERE NOT EXISTS(()-[]->(t)) AND NOT EXISTS((t)-[]->())
DELETE t;
""".format(timestamp=datetime.now().isoformat())
        
        rollback_path = os.path.join(self.backups_dir, 'rollback_v4_5.cypher')
        with open(rollback_path, 'w', encoding='utf-8') as f:
            f.write(cypher)
            
        md = """# V4.5 回滚计划

## 回滚操作

1. 删除 V4.5 创建的 ALIAS_OF
2. 删除 V4.5 创建的 BELONGS_TO
3. 删除无其他关系的 Topic 节点

## 安全保证

- 不删除 Entity 节点
- 不删除 RELATES_TO 关系
- 不修改原始图谱
"""
        
        report_path = os.path.join(self.reports_dir, 'v4_5_rollback_plan.md')
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write(md)
            
        logger.info(f"回滚脚本已生成: {rollback_path}")
        return True
        
    def run_all(self):
        """运行所有步骤"""
        logger.info("=" * 60)
        logger.info("V4.5 主题挂接 BELONGS_TO 小批量写入 - 开始")
        logger.info("=" * 60)
        
        results = {}
        results['candidates'] = self.run_step_3_candidates()
        results['review'] = self.run_step_4_review()
        results['backup'] = self.run_step_5_backup()
        results['dry_run'] = self.run_step_10_dry_run()
        results['write'] = self.run_step_7_write()
        results['validate'] = self.run_step_8_validate()
        results['rollback'] = self.run_step_11_rollback()
        
        logger.info("=" * 60)
        logger.info("V4.5 执行完成")
        logger.info("=" * 60)
        
        return results


if __name__ == '__main__':
    from datetime import datetime
    pipeline = V45Pipeline()
    results = pipeline.run_all()
