#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
V4.2 图谱增强候选分析 - 主入口脚本
连接 Neo4j，分析图谱连通性，生成增强候选
"""

import os
import sys
import json
import logging
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from scripts.analyze_graph_connectivity import GraphConnectivityAnalyzer
from services.entity_normalization_candidate_service import EntityNormalizationCandidateService
from services.alias_candidate_service import AliasCandidateService
from services.topic_attachment_candidate_service import TopicAttachmentCandidateService
from services.risk_chain_candidate_service import RiskChainCandidateService
from services.unmatched_review_candidate_service import UnmatchedReviewCandidateService
from services.enhancement_candidate_aggregator import EnhancementCandidateAggregator

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class V42GraphEnhancementPipeline:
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
        
        self.results = {}
        
    def run_step_3_graph_connectivity(self):
        """第三步：图谱连通性分析"""
        logger.info("=" * 60)
        logger.info("第三步：图谱连通性分析")
        logger.info("=" * 60)
        
        analyzer = GraphConnectivityAnalyzer()
        stats = analyzer.run_full_analysis()
        
        output_json = os.path.join(self.outputs_dir, 'graph_connectivity_stats.json')
        with open(output_json, 'w', encoding='utf-8') as f:
            json.dump(stats, f, ensure_ascii=False, indent=2)
        
        report_md = os.path.join(self.reports_dir, 'graph_connectivity_report.md')
        with open(report_md, 'w', encoding='utf-8') as f:
            f.write(analyzer.generate_markdown_report(stats))
        
        self.results['graph_connectivity'] = stats
        logger.info(f"图谱连通性分析完成，输出: {output_json}")
        return stats
        
    def run_step_4_entity_normalization(self):
        """第四步：实体归一候选识别"""
        logger.info("=" * 60)
        logger.info("第四步：实体归一候选识别")
        logger.info("=" * 60)
        
        service = EntityNormalizationCandidateService()
        candidates = service.identify_candidates()
        
        csv_path = os.path.join(self.outputs_dir, 'entity_normalization_candidates.csv')
        jsonl_path = os.path.join(self.outputs_dir, 'entity_normalization_candidates.jsonl')
        service.save_candidates(candidates, csv_path, jsonl_path)
        
        self.results['entity_normalization'] = candidates
        logger.info(f"实体归一候选识别完成，共 {len(candidates)} 个候选")
        return candidates
        
    def run_step_5_alias_candidates(self):
        """第五步：别名关系候选生成"""
        logger.info("=" * 60)
        logger.info("第五步：别名关系候选生成")
        logger.info("=" * 60)
        
        service = AliasCandidateService()
        candidates = service.generate_alias_candidates()
        
        csv_path = os.path.join(self.outputs_dir, 'alias_of_candidates.csv')
        jsonl_path = os.path.join(self.outputs_dir, 'alias_of_candidates.jsonl')
        service.save_candidates(candidates, csv_path, jsonl_path)
        
        self.results['alias_candidates'] = candidates
        logger.info(f"别名关系候选生成完成，共 {len(candidates)} 个候选")
        return candidates
        
    def run_step_6_topic_attachment(self):
        """第六步：主题挂接候选生成"""
        logger.info("=" * 60)
        logger.info("第六步：主题挂接候选生成")
        logger.info("=" * 60)
        
        service = TopicAttachmentCandidateService()
        candidates = service.generate_topic_attachment_candidates()
        
        csv_path = os.path.join(self.outputs_dir, 'topic_attachment_candidates.csv')
        jsonl_path = os.path.join(self.outputs_dir, 'topic_attachment_candidates.jsonl')
        service.save_candidates(candidates, csv_path, jsonl_path)
        
        self.results['topic_attachment'] = candidates
        logger.info(f"主题挂接候选生成完成，共 {len(candidates)} 个候选")
        return candidates
        
    def run_step_7_risk_chain(self):
        """第七步：风险链条补强候选"""
        logger.info("=" * 60)
        logger.info("第七步：风险链条补强候选")
        logger.info("=" * 60)
        
        risk_csv = os.path.join(self.inputs_dir, 'risk_relation_candidates.csv')
        service = RiskChainCandidateService(risk_csv_path=risk_csv if os.path.exists(risk_csv) else None)
        candidates = service.generate_risk_chain_candidates()
        
        csv_path = os.path.join(self.outputs_dir, 'risk_chain_candidates.csv')
        jsonl_path = os.path.join(self.outputs_dir, 'risk_chain_candidates.jsonl')
        service.save_candidates(candidates, csv_path, jsonl_path)
        
        self.results['risk_chain'] = candidates
        logger.info(f"风险链条补强候选生成完成，共 {len(candidates)} 个候选")
        return candidates
        
    def run_step_8_unmatched_review(self):
        """第八步：未匹配审查项补图候选"""
        logger.info("=" * 60)
        logger.info("第八步：未匹配审查项补图候选")
        logger.info("=" * 60)
        
        unmatched_jsonl = os.path.join(self.inputs_dir, 'real_neo4j_unmatched_records.jsonl')
        service = UnmatchedReviewCandidateService(
            unmatched_records_path=unmatched_jsonl if os.path.exists(unmatched_jsonl) else None
        )
        candidates = service.generate_kg_update_candidates()
        
        csv_path = os.path.join(self.outputs_dir, 'unmatched_review_kg_update_candidates.csv')
        jsonl_path = os.path.join(self.outputs_dir, 'unmatched_review_kg_update_candidates.jsonl')
        service.save_candidates(candidates, csv_path, jsonl_path)
        
        self.results['unmatched_review'] = candidates
        logger.info(f"未匹配审查项补图候选生成完成，共 {len(candidates)} 个候选")
        return candidates
        
    def run_step_9_aggregator(self):
        """第九步：增强候选汇总"""
        logger.info("=" * 60)
        logger.info("第九步：增强候选汇总")
        logger.info("=" * 60)
        
        aggregator = EnhancementCandidateAggregator(self.outputs_dir)
        all_candidates = aggregator.run_aggregation()
        
        csv_path = os.path.join(self.outputs_dir, 'graph_enhancement_candidates_all.csv')
        jsonl_path = os.path.join(self.outputs_dir, 'graph_enhancement_candidates_all.jsonl')
        aggregator.save_all_candidates(all_candidates, csv_path, jsonl_path)
        
        self.results['all_candidates'] = all_candidates
        logger.info(f"增强候选汇总完成，共 {len(all_candidates)} 个候选")
        return all_candidates
        
    def run_all(self):
        """运行所有步骤"""
        logger.info("=" * 60)
        logger.info("V4.2 图谱增强与实体归一候选分析 - 开始")
        logger.info("=" * 60)
        
        start_time = datetime.now()
        
        try:
            self.run_step_3_graph_connectivity()
        except Exception as e:
            logger.error(f"图谱连通性分析失败: {e}")
            
        try:
            self.run_step_4_entity_normalization()
        except Exception as e:
            logger.error(f"实体归一候选识别失败: {e}")
            
        try:
            self.run_step_5_alias_candidates()
        except Exception as e:
            logger.error(f"别名关系候选生成失败: {e}")
            
        try:
            self.run_step_6_topic_attachment()
        except Exception as e:
            logger.error(f"主题挂接候选生成失败: {e}")
            
        try:
            self.run_step_7_risk_chain()
        except Exception as e:
            logger.error(f"风险链条补强候选生成失败: {e}")
            
        try:
            self.run_step_8_unmatched_review()
        except Exception as e:
            logger.error(f"未匹配审查项补图候选生成失败: {e}")
            
        try:
            self.run_step_9_aggregator()
        except Exception as e:
            logger.error(f"增强候选汇总失败: {e}")
        
        end_time = datetime.now()
        duration = (end_time - start_time).total_seconds()
        
        summary = {
            'start_time': start_time.isoformat(),
            'end_time': end_time.isoformat(),
            'duration_seconds': duration,
            'steps_completed': {
                'graph_connectivity': 'graph_connectivity' in self.results,
                'entity_normalization': 'entity_normalization' in self.results,
                'alias_candidates': 'alias_candidates' in self.results,
                'topic_attachment': 'topic_attachment' in self.results,
                'risk_chain': 'risk_chain' in self.results,
                'unmatched_review': 'unmatched_review' in self.results,
                'aggregator': 'all_candidates' in self.results,
            },
            'candidate_counts': {
                'entity_normalization': len(self.results.get('entity_normalization', [])),
                'alias_candidates': len(self.results.get('alias_candidates', [])),
                'topic_attachment': len(self.results.get('topic_attachment', [])),
                'risk_chain': len(self.results.get('risk_chain', [])),
                'unmatched_review': len(self.results.get('unmatched_review', [])),
                'total': len(self.results.get('all_candidates', [])),
            }
        }
        
        summary_path = os.path.join(self.outputs_dir, 'v42_run_summary.json')
        with open(summary_path, 'w', encoding='utf-8') as f:
            json.dump(summary, f, ensure_ascii=False, indent=2)
        
        logger.info("=" * 60)
        logger.info("V4.2 图谱增强与实体归一候选分析 - 完成")
        logger.info(f"总耗时: {duration:.2f} 秒")
        logger.info(f"候选总数: {summary['candidate_counts']['total']}")
        logger.info("=" * 60)
        
        return summary


if __name__ == '__main__':
    pipeline = V42GraphEnhancementPipeline()
    summary = pipeline.run_all()
    print(json.dumps(summary, ensure_ascii=False, indent=2))
