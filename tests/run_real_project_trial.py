#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
V5.0 第四步：真实工程样本试运行主流程
"""

import os
import sys
import json
import logging
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class RealProjectTrialRunner:
    def __init__(self, base_dir):
        self.base_dir = base_dir
        self.inputs_dir = os.path.join(base_dir, 'real_inputs')
        self.outputs_dir = os.path.join(base_dir, 'pipeline_outputs')
        os.makedirs(self.outputs_dir, exist_ok=True)
        
        self.uri = os.environ.get('NEO4J_URI', 'bolt://localhost:7687')
        self.user = os.environ.get('NEO4J_USER', 'neo4j')
        self.password = os.environ.get('NEO4J_PASSWORD', '')
        self.driver = None
        
    def connect(self):
        if not self.password:
            logger.warning("NEO4J_PASSWORD 未设置，跳过Neo4j查询")
            return False
        try:
            from neo4j import GraphDatabase
            self.driver = GraphDatabase.driver(self.uri, auth=(self.user, self.password))
            self.driver.verify_connectivity()
            return True
        except Exception as e:
            logger.warning(f"Neo4j 连接失败: {e}")
            return False
            
    def close(self):
        if self.driver:
            self.driver.close()
            
    def query_knowledge_graph(self, keywords):
        """查询知识图谱"""
        if not self.driver:
            return []
            
        results = []
        
        for kw in keywords:
            with self.driver.session() as session:
                query = """
                MATCH (s:Entity)-[r:RELATES_TO]->(t:Entity)
                WHERE s.name CONTAINS $keyword OR t.name CONTAINS $keyword
                RETURN s.name as head, r.relation_cn as relation, t.name as tail,
                       r.evidence_text as evidence, r.source_file as source,
                       r.priority as priority, r.category as category,
                       r.confidence as confidence
                LIMIT 50
                """
                result = session.run(query, keyword=kw)
                for record in result:
                    rec = dict(record)
                    rec['query_keyword'] = kw
                    results.append(rec)
                    
        return results
        
    def extract_keywords(self, project):
        """提取关键词"""
        keywords = []
        
        for v in project.get('engineering_object', {}).values():
            if isinstance(v, str):
                keywords.append(v)
        for v in project.get('geology', {}).values():
            if isinstance(v, str):
                keywords.append(v)
        for v in project.get('surrounding_environment', {}).values():
            if isinstance(v, str):
                keywords.append(v)
        keywords.extend(project.get('monitoring_focus', []))
        
        return list(set(keywords))
        
    def analyze_risk(self, kg_results):
        """风险分析"""
        risk_keywords = ['风险', '风险控制', '沉降', '位移', '变形', '管线', '保护', '塌陷']
        risks = []
        
        for r in kg_results:
            if any(kw in r.get('relation', '') or kw in r.get('tail', '') for kw in risk_keywords):
                risks.append({
                    'type': '风险识别',
                    'content': f"{r.get('head')} 相关 {r.get('relation')} {r.get('tail')}",
                    'evidence': r.get('evidence', ''),
                    'source': r.get('source', ''),
                    'priority': r.get('priority', '')
                })
                
        return risks[:20]
        
    def recommend_measures(self, kg_results):
        """措施推荐"""
        measure_keywords = ['要求', '措施', '采用', '控制', '保证', '应', '必须', '不得']
        measures = []
        
        for r in kg_results:
            if any(kw in r.get('relation', '') for kw in measure_keywords):
                if r.get('priority') == 'P1':
                    measures.append({
                        'type': '措施推荐',
                        'content': f"{r.get('head')} 应{r.get('relation')} {r.get('tail')}",
                        'evidence': r.get('evidence', ''),
                        'source': r.get('source', ''),
                        'priority': r.get('priority', '')
                    })
                    
        return measures[:20]
        
    def query_monitoring(self, kg_results):
        """监测要求"""
        monitoring_results = []
        
        for r in kg_results:
            if '监测' in r.get('relation', '') or '监测' in r.get('tail', ''):
                monitoring_results.append({
                    'type': '监测要求',
                    'content': f"{r.get('head')} {r.get('relation')} {r.get('tail')}",
                    'evidence': r.get('evidence', ''),
                    'source': r.get('source', ''),
                    'priority': r.get('priority', '')
                })
                
        return monitoring_results[:15]
        
    def query_standards(self, kg_results):
        """规范约束"""
        standard_results = []
        
        for r in kg_results:
            if r.get('priority') == 'P1' or '规范' in r.get('category', ''):
                standard_results.append({
                    'type': '规范约束',
                    'content': f"{r.get('head')} {r.get('relation')} {r.get('tail')}",
                    'evidence': r.get('evidence', ''),
                    'source': r.get('source', ''),
                    'priority': r.get('priority', '')
                })
                
        return standard_results[:15]
        
    def run_single_trial(self, project):
        """运行单个试运行"""
        project_id = project.get('project_id', 'UNKNOWN')
        logger.info(f"处理项目: {project_id}")
        
        result = {
            'project_id': project_id,
            'project_name': project.get('project_name', ''),
            'user_question': project.get('user_question', ''),
            'timestamp': datetime.now().isoformat(),
            'success': False,
            'kg_context': [],
            'risk_analysis': [],
            'measure_recommendations': [],
            'monitoring_requirements': [],
            'standard_constraints': [],
            'parameter_completions': [],
            'evidence_coverage': 0,
            'source_file_coverage': 0,
            'priority_coverage': 0,
            'human_review_required': [],
            'limitations': [],
            'reviewed_prompt_ready_text': ''
        }
        
        keywords = self.extract_keywords(project)
        logger.info(f"提取关键词: {keywords}")
        
        if self.driver:
            kg_results = self.query_knowledge_graph(keywords)
            result['kg_context'] = kg_results
            result['risk_analysis'] = self.analyze_risk(kg_results)
            result['measure_recommendations'] = self.recommend_measures(kg_results)
            result['monitoring_requirements'] = self.query_monitoring(kg_results)
            result['standard_constraints'] = self.query_standards(kg_results)
            result['success'] = True
            
            if kg_results:
                has_evidence = sum(1 for r in kg_results if r.get('evidence'))
                result['evidence_coverage'] = has_evidence / len(kg_results) * 100
                
                has_source = sum(1 for r in kg_results if r.get('source'))
                result['source_file_coverage'] = has_source / len(kg_results) * 100
                
                has_priority = sum(1 for r in kg_results if r.get('priority'))
                result['priority_coverage'] = has_priority / len(kg_results) * 100
                
            if len(kg_results) < 10:
                result['human_review_required'].append('查询结果数量较少，建议人工复核')
                
            result['limitations'].append('知识图谱覆盖范围有限')
            result['limitations'].append('真实工程情况可能与图谱样本存在差异')
        else:
            result['limitations'].append('Neo4j 未连接，仅生成模板输出')
            
        result['reviewed_prompt_ready_text'] = self._build_prompt(project, result)
        
        return result
        
    def _build_prompt(self, project, result):
        """构建 prompt"""
        lines = []
        lines.append(f"# 工程设计辅助查询")
        lines.append(f"")
        lines.append(f"## 项目: {project.get('project_name', '')}")
        lines.append(f"## 问题: {project.get('user_question', '')}")
        lines.append(f"")
        
        if result.get('risk_analysis'):
            lines.append(f"### 风险分析 ({len(result['risk_analysis'])} 条)")
            for r in result['risk_analysis'][:10]:
                lines.append(f"- {r['content']}")
                lines.append(f"  优先级: {r.get('priority', 'N/A')}")
                
        if result.get('measure_recommendations'):
            lines.append(f"")
            lines.append(f"### 措施推荐 ({len(result['measure_recommendations'])} 条)")
            for r in result['measure_recommendations'][:10]:
                lines.append(f"- {r['content']}")
                
        if result.get('monitoring_requirements'):
            lines.append(f"")
            lines.append(f"### 监测要求 ({len(result['monitoring_requirements'])} 条)")
            for r in result['monitoring_requirements'][:10]:
                lines.append(f"- {r['content']}")
                
        if result.get('limitations'):
            lines.append(f"")
            lines.append(f"### 局限性说明")
            for l in result['limitations']:
                lines.append(f"- {l}")
                
        return '\n'.join(lines)
        
    def run_all_trials(self):
        """运行所有试运行"""
        inputs_path = os.path.join(self.inputs_dir, 'real_project_trial_inputs.json')
        
        with open(inputs_path, 'r', encoding='utf-8') as f:
            projects = json.load(f)
            
        if not self.connect():
            logger.warning("Neo4j 未连接，将使用模拟数据")
            
        results = []
        
        for project in projects:
            result = self.run_single_trial(project)
            results.append(result)
            
        self.close()
        
        json_path = os.path.join(self.outputs_dir, 'real_project_trial_results.json')
        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(results, f, ensure_ascii=False, indent=2)
            
        summary = {
            'total': len(results),
            'success': sum(1 for r in results if r['success']),
            'failed': sum(1 for r in results if not r['success']),
            'success_rate': sum(1 for r in results if r['success']) / len(results) * 100 if results else 0,
            'avg_evidence_coverage': sum(r['evidence_coverage'] for r in results) / len(results) if results else 0,
            'avg_source_coverage': sum(r['source_file_coverage'] for r in results) / len(results) if results else 0,
            'avg_priority_coverage': sum(r['priority_coverage'] for r in results) / len(results) if results else 0
        }
        
        summary_path = os.path.join(self.outputs_dir, 'real_project_trial_summary.json')
        with open(summary_path, 'w', encoding='utf-8') as f:
            json.dump(summary, f, ensure_ascii=False, indent=2)
            
        md_lines = [f"# 真实工程样本试运行结果\n\n"]
        md_lines.append(f"**运行时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
        md_lines.append(f"## 汇总\n\n")
        md_lines.append(f"| 指标 | 数值 |\n")
        md_lines.append(f"|------|------|\n")
        md_lines.append(f"| 总样本数 | {summary['total']} |\n")
        md_lines.append(f"| 成功 | {summary['success']} |\n")
        md_lines.append(f"| 失败 | {summary['failed']} |\n")
        md_lines.append(f"| 成功率 | {summary['success_rate']:.1f}% |\n")
        md_lines.append(f"| 平均证据覆盖率 | {summary['avg_evidence_coverage']:.1f}% |\n")
        md_lines.append(f"| 平均来源覆盖率 | {summary['avg_source_coverage']:.1f}% |\n")
        md_lines.append(f"| 平均优先级覆盖率 | {summary['avg_priority_coverage']:.1f}% |\n\n")
        
        md_lines.append(f"## 详细结果\n\n")
        for r in results:
            status = "✅ 成功" if r['success'] else "❌ 失败"
            md_lines.append(f"### {r['project_name']} ({r['project_id']}) - {status}\n\n")
            md_lines.append(f"- 风险分析: {len(r['risk_analysis'])} 条\n")
            md_lines.append(f"- 措施推荐: {len(r['measure_recommendations'])} 条\n")
            md_lines.append(f"- 监测要求: {len(r['monitoring_requirements'])} 条\n")
            md_lines.append(f"- 规范约束: {len(r['standard_constraints'])} 条\n")
            md_lines.append(f"- 证据覆盖率: {r['evidence_coverage']:.1f}%\n")
            md_lines.append(f"- 来源覆盖率: {r['source_file_coverage']:.1f}%\n")
            md_lines.append(f"- 优先级覆盖率: {r['priority_coverage']:.1f}%\n\n")
            
        md_path = os.path.join(self.outputs_dir, 'real_project_trial_results.md')
        with open(md_path, 'w', encoding='utf-8') as f:
            f.write(''.join(md_lines))
            
        logger.info(f"试运行完成: {summary['success']}/{summary['total']} 成功")
        return results, summary


if __name__ == '__main__':
    base = "d:/杂/知识库与知识图谱/KnowledgeGraph-based-on-Raw-text-A27-main/v5_0_real_project_trial_validation"
    runner = RealProjectTrialRunner(base)
    results, summary = runner.run_all_trials()
    print(f"成功: {summary['success']}/{summary['total']}")
    print(f"成功率: {summary['success_rate']:.1f}%")
