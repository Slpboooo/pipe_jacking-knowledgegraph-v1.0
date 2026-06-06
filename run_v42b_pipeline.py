#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
V4.2b 主入口脚本
"""

import os
import sys
import json
import logging
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from scripts.check_real_neo4j_connection import check_environment_variables, try_connect_neo4j
from scripts.analyze_real_graph_connectivity import RealGraphConnectivityAnalyzer
from services.entity_candidate_reviewer import EntityCandidateReviewer
from services.alias_candidate_reviewer import AliasCandidateReviewer
from services.topic_attachment_reviewer import TopicAttachmentReviewer
from services.risk_chain_reviewer import RiskChainReviewer
from services.candidate_review_aggregator import CandidateReviewAggregator
from services.safe_cypher_generator import SafeCypherGenerator
from scripts.generate_visualizations import V42bVisualizationGenerator

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


class V42bPipeline:
    def __init__(self, base_dir=None):
        self.base_dir = base_dir or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.inputs_dir = os.path.join(self.base_dir, 'inputs')
        self.outputs_dir = os.path.join(self.base_dir, 'outputs')
        self.reports_dir = os.path.join(self.base_dir, 'reports')
        self.figures_dir = os.path.join(self.base_dir, 'figures')
        self.cypher_dir = os.path.join(self.base_dir, 'cypher')
        
        os.makedirs(self.outputs_dir, exist_ok=True)
        os.makedirs(self.reports_dir, exist_ok=True)
        os.makedirs(self.figures_dir, exist_ok=True)
        os.makedirs(self.cypher_dir, exist_ok=True)
        
    def run_step_3_connection_check(self):
        """第三步：连接检查"""
        logger.info("第三步：Neo4j 连接检查")
        
        uri, user, password = check_environment_variables()
        
        if not password:
            logger.error("NEO4J_PASSWORD 未设置")
            return False, "NEO4J_PASSWORD 未设置"
            
        driver, error = try_connect_neo4j(uri, user, password)
        if driver is None:
            logger.error(f"连接失败: {error}")
            return False, error
            
        driver.close()
        logger.info("连接检查完成")
        return True, None
        
    def run_step_4_connectivity_analysis(self):
        """第四步：真实连通性分析"""
        logger.info("第四步：真实图谱连通性分析")
        
        analyzer = RealGraphConnectivityAnalyzer()
        stats = analyzer.run_full_analysis()
        
        if stats is None:
            logger.error("连通性分析失败")
            return False
            
        analyzer.save_results(stats, self.outputs_dir, self.reports_dir)
        logger.info(f"连通性分析完成，节点总数: {stats['basic_stats']['total_nodes']}")
        return True
        
    def run_step_5_entity_review(self):
        """第五步：实体归一候选复核"""
        logger.info("第五步：实体归一候选复核")
        
        reviewer = EntityCandidateReviewer(self.inputs_dir, self.outputs_dir)
        reviewer.connect()
        reviewed = reviewer.review_candidates()
        reviewer.save_reviewed(reviewed)
        reviewer.close()
        
        logger.info(f"实体归一候选复核完成: {len(reviewed)} 个")
        return True
        
    def run_step_6_alias_review(self):
        """第六步：ALIAS_OF 候选复核"""
        logger.info("第六步：ALIAS_OF 候选复核")
        
        reviewer = AliasCandidateReviewer(self.inputs_dir, self.outputs_dir)
        reviewer.connect()
        reviewed = reviewer.review_candidates()
        reviewer.save_reviewed(reviewed)
        reviewer.close()
        
        logger.info(f"ALIAS_OF 候选复核完成: {len(reviewed)} 个")
        return True
        
    def run_step_7_topic_review(self):
        """第七步：主题挂接候选复核"""
        logger.info("第七步：主题挂接候选复核")
        
        reviewer = TopicAttachmentReviewer(self.inputs_dir, self.outputs_dir)
        reviewer.connect()
        reviewed = reviewer.review_candidates()
        reviewer.save_reviewed(reviewed)
        reviewer.close()
        
        logger.info(f"主题挂接候选复核完成: {len(reviewed)} 个")
        return True
        
    def run_step_8_risk_review(self):
        """第八步：风险链候选复核"""
        logger.info("第八步：风险链候选复核")
        
        reviewer = RiskChainReviewer(self.inputs_dir, self.outputs_dir)
        reviewer.connect()
        reviewed = reviewer.review_candidates()
        reviewer.save_reviewed(reviewed)
        reviewer.close()
        
        logger.info(f"风险链候选复核完成: {len(reviewed)} 个")
        return True
        
    def run_step_9_aggregator(self):
        """第九步：汇总"""
        logger.info("第九步：候选复核汇总")
        
        aggregator = CandidateReviewAggregator(self.inputs_dir, self.outputs_dir, self.reports_dir)
        all_reviewed = aggregator.aggregate()
        stats = aggregator.calculate_stats(all_reviewed)
        aggregator.save_all_reviewed(all_reviewed)
        report_path, ready = aggregator.generate_report(all_reviewed, stats)
        
        logger.info(f"汇总完成，总数: {stats['total']}，VALID: {stats['valid']}，可进入 V4.3: {ready}")
        return True, stats
        
    def run_step_10_visualizations(self):
        """第十步：可视化"""
        logger.info("第十步：生成可视化")
        
        generator = V42bVisualizationGenerator(self.outputs_dir, self.figures_dir)
        generator.generate_all()
        
        logger.info("可视化生成完成")
        return True
        
    def run_step_11_cypher(self):
        """第十一步：生成安全 Cypher"""
        logger.info("第十一步：生成 reviewed Cypher")
        
        generator = SafeCypherGenerator(self.outputs_dir, self.cypher_dir)
        generator.generate_all()
        
        logger.info("Reviewed Cypher 生成完成")
        return True
        
    def run_all(self):
        """运行所有步骤"""
        logger.info("=" * 60)
        logger.info("V4.2b 真实 Neo4j 连通性与增强候选复核 - 开始")
        logger.info("=" * 60)
        
        start_time = datetime.now()
        results = {}
        
        connected, error = self.run_step_3_connection_check()
        results['connection'] = connected
        
        if not connected:
            logger.error("连接失败，停止执行")
            return {'success': False, 'error': error}
            
        results['connectivity'] = self.run_step_4_connectivity_analysis()
        results['entity_review'] = self.run_step_5_entity_review()
        results['alias_review'] = self.run_step_6_alias_review()
        results['topic_review'] = self.run_step_7_topic_review()
        results['risk_review'] = self.run_step_8_risk_review()
        
        agg_success, stats = self.run_step_9_aggregator()
        results['aggregator'] = agg_success
        results['stats'] = stats
        
        results['visualizations'] = self.run_step_10_visualizations()
        results['cypher'] = self.run_step_11_cypher()
        
        end_time = datetime.now()
        
        summary = {
            'start_time': start_time.isoformat(),
            'end_time': end_time.isoformat(),
            'duration_seconds': (end_time - start_time).total_seconds(),
            'results': results,
            'stats': stats
        }
        
        summary_path = os.path.join(self.outputs_dir, 'v42b_run_summary.json')
        with open(summary_path, 'w', encoding='utf-8') as f:
            json.dump(summary, f, ensure_ascii=False, indent=2)
            
        logger.info("=" * 60)
        logger.info("V4.2b 执行完成")
        logger.info(f"候选总数: {stats.get('total', 0)}")
        logger.info(f"VALID: {stats.get('valid', 0)}")
        logger.info(f"可进入 V4.3: {stats.get('valid', 0) + stats.get('need_manual_review', 0)}")
        logger.info("=" * 60)
        
        return summary


if __name__ == '__main__':
    pipeline = V42bPipeline()
    summary = pipeline.run_all()
    print(json.dumps(summary.get('stats', {}), ensure_ascii=False, indent=2))
