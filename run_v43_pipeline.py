#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
V4.3 主入口脚本
"""

import os
import sys
import logging
from datetime import datetime

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


class V43Pipeline:
    def __init__(self, base_dir=None):
        self.base_dir = base_dir or "d:/杂/知识库与知识图谱/KnowledgeGraph-based-on-Raw-text-A27-main/v4_3_human_review_graph_enhancement_writeback"
        self.inputs_dir = os.path.join(self.base_dir, 'inputs')
        self.review_dir = os.path.join(self.base_dir, 'review')
        self.outputs_dir = os.path.join(self.base_dir, 'outputs')
        self.reports_dir = os.path.join(self.base_dir, 'reports')
        self.backups_dir = os.path.join(self.base_dir, 'backups')
        
        os.makedirs(self.review_dir, exist_ok=True)
        os.makedirs(self.outputs_dir, exist_ok=True)
        os.makedirs(self.reports_dir, exist_ok=True)
        os.makedirs(self.backups_dir, exist_ok=True)
        
    def run_step_4_sampler(self):
        """第四步：采样候选"""
        logger.info("第四步：采样候选")
        from services.enhancement_candidate_sampler import EnhancementCandidateSampler
        sampler = EnhancementCandidateSampler(self.inputs_dir, self.review_dir)
        sampled = sampler.sample_candidates(20)
        sampler.save_sample(sampled)
        logger.info(f"采样完成: {len(sampled)} 个候选")
        return len(sampled) > 0
        
    def run_step_5_mock_review(self):
        """第五步：模拟审核"""
        logger.info("第五步：模拟审核")
        from services.mock_enhancement_review_service import MockEnhancementReviewService
        service = MockEnhancementReviewService(self.review_dir)
        completed = service.review_all()
        service.save_completed(completed)
        stats = service.get_stats(completed)
        logger.info(f"审核完成: {stats['total']} 个")
        logger.info(f"审核决策: {stats['decisions']}")
        logger.info(f"允许写入: {stats['write_allowed_count']} 个")
        return True, stats
        
    def run_step_6_backup(self):
        """第六步：备份"""
        logger.info("第六步：备份")
        from services.neo4j_enhancement_backup_service import Neo4jEnhancementBackupService
        service = Neo4jEnhancementBackupService(self.backups_dir)
        jsonl, csv = service.run_backup()
        if jsonl:
            logger.info(f"备份完成: {jsonl}")
            return True
        logger.warning("备份失败或跳过")
        return True
        
    def run_step_7_dry_run(self):
        """第七步：Dry-run"""
        logger.info("第七步：Dry-run")
        from services.enhancement_write_dry_run import EnhancementWriteDryRun
        service = EnhancementWriteDryRun(self.review_dir, self.reports_dir, self.outputs_dir)
        plan = service.generate_plan()
        service.generate_report(plan)
        if plan:
            logger.info(f"Dry-run 完成: {plan['total_candidates']} 个")
            logger.info(f"将写入: {len(plan['write_allowed'])} 个")
        return True
        
    def run_step_8_write(self):
        """第八步：写入"""
        logger.info("第八步：写入")
        from services.enhancement_writer import EnhancementWriter
        writer = EnhancementWriter(self.review_dir, self.outputs_dir)
        results = writer.write_all()
        if results:
            logger.info(f"ALIAS_OF: {len(results.get('alias_of', []))}")
            logger.info(f"BELONGS_TO: {len(results.get('belongs_to', []))}")
            logger.info(f"CandidateRiskChain: {len(results.get('candidate_risk_chain', []))}")
        return results
        
    def run_step_9_validate(self):
        """第九步：验证"""
        logger.info("第九步：验证")
        from services.enhancement_validator import EnhancementValidator
        validator = EnhancementValidator(self.outputs_dir, self.reports_dir)
        validation = validator.validate()
        if validation:
            validator.generate_report(validation)
            logger.info("验证完成")
        return validation
        
    def run_step_11_rollback(self):
        """第十一步：回滚脚本"""
        logger.info("第十一步：生成回滚脚本")
        from scripts.rollback_v4_3_enhancement import RollbackService
        service = RollbackService(self.backups_dir, self.reports_dir)
        cypher_path, report_path = service.generate_rollback_script()
        logger.info(f"回滚脚本: {cypher_path}")
        return True
        
    def run_all(self):
        """运行所有步骤"""
        logger.info("=" * 60)
        logger.info("V4.3 人工审核增强候选与小批量写入 - 开始")
        logger.info("=" * 60)
        
        results = {}
        
        results['sampler'] = self.run_step_4_sampler()
        results['mock_review'], review_stats = self.run_step_5_mock_review()
        results['backup'] = self.run_step_6_backup()
        results['dry_run'] = self.run_step_7_dry_run()
        results['write'] = self.run_step_8_write()
        results['validate'] = self.run_step_9_validate()
        results['rollback'] = self.run_step_11_rollback()
        
        logger.info("=" * 60)
        logger.info("V4.3 执行完成")
        logger.info("=" * 60)
        
        return results, review_stats


if __name__ == '__main__':
    pipeline = V43Pipeline()
    results, stats = pipeline.run_all()
    print(f"\n审核统计: {stats}")
