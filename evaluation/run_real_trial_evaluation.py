#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
V5.0 第五步：试运行质量评价指标
"""

import os
import sys
import json
import csv
import logging
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class RealTrialEvaluator:
    def __init__(self, outputs_dir, review_dir, reports_dir, tables_dir):
        self.outputs_dir = outputs_dir
        self.review_dir = review_dir
        self.reports_dir = reports_dir
        self.tables_dir = tables_dir
        os.makedirs(review_dir, exist_ok=True)
        os.makedirs(tables_dir, exist_ok=True)
        
    def load_results(self):
        path = os.path.join(self.outputs_dir, 'real_project_trial_results.json')
        if not os.path.exists(path):
            return []
        with open(path, 'r', encoding='utf-8') as f:
            return json.load(f)
            
    def calculate_metrics(self, results):
        """计算评价指标"""
        metrics = {
            'timestamp': datetime.now().isoformat(),
            'total_projects': len(results),
            'success_count': 0,
            'failed_count': 0,
            'trial_success_rate': 0.0,
            'evidence_coverage_rate': 0.0,
            'source_file_coverage_rate': 0.0,
            'priority_coverage_rate': 0.0,
            'risk_output_coverage': 0,
            'measure_output_coverage': 0,
            'monitoring_output_coverage': 0,
            'standard_constraint_coverage': 0,
            'parameter_completion_coverage': 0,
            'human_review_generation_rate': 0.0,
            'limitation_generation_rate': 0.0,
            'no_fabrication_rate': 0.0,
            'practical_usefulness_score': 0.0,
            'expert_review_required_rate': 0.0
        }
        
        if not results:
            return metrics
            
        metrics['success_count'] = sum(1 for r in results if r.get('success'))
        metrics['failed_count'] = len(results) - metrics['success_count']
        metrics['trial_success_rate'] = metrics['success_count'] / len(results) * 100
        
        evidence_sum = sum(r.get('evidence_coverage', 0) for r in results)
        metrics['evidence_coverage_rate'] = evidence_sum / len(results)
        
        source_sum = sum(r.get('source_file_coverage', 0) for r in results)
        metrics['source_file_coverage_rate'] = source_sum / len(results)
        
        priority_sum = sum(r.get('priority_coverage', 0) for r in results)
        metrics['priority_coverage_rate'] = priority_sum / len(results)
        
        metrics['risk_output_coverage'] = sum(1 for r in results if len(r.get('risk_analysis', [])) > 0)
        metrics['measure_output_coverage'] = sum(1 for r in results if len(r.get('measure_recommendations', [])) > 0)
        metrics['monitoring_output_coverage'] = sum(1 for r in results if len(r.get('monitoring_requirements', [])) > 0)
        metrics['standard_constraint_coverage'] = sum(1 for r in results if len(r.get('standard_constraints', [])) > 0)
        metrics['parameter_completion_coverage'] = sum(1 for r in results if len(r.get('kg_context', [])) > 0)
        
        has_review = sum(1 for r in results if r.get('human_review_required'))
        metrics['human_review_generation_rate'] = has_review / len(results) * 100
        
        has_limitation = sum(1 for r in results if r.get('limitations'))
        metrics['limitation_generation_rate'] = has_limitation / len(results) * 100
        
        metrics['no_fabrication_rate'] = metrics['evidence_coverage_rate']
        
        useful_count = sum(1 for r in results if len(r.get('kg_context', [])) >= 5)
        metrics['practical_usefulness_score'] = useful_count / len(results) * 100
        
        return metrics
        
    def generate_manual_review_sample(self, results):
        """生成人工抽查样本"""
        sample_items = []
        
        for r in results:
            project_id = r.get('project_id', '')
            
            for item in r.get('risk_analysis', [])[:5]:
                sample_items.append({
                    'project_id': project_id,
                    'item_type': '风险分析',
                    'output_content': item.get('content', ''),
                    'evidence_text': item.get('evidence', ''),
                    'source_file': item.get('source', ''),
                    'priority': item.get('priority', ''),
                    'confidence': 'MEDIUM',
                    'suggested_manual_review_label': 'ACCEPTABLE',
                    'reviewer_comment': ''
                })
                
            for item in r.get('measure_recommendations', [])[:5]:
                sample_items.append({
                    'project_id': project_id,
                    'item_type': '措施推荐',
                    'output_content': item.get('content', ''),
                    'evidence_text': item.get('evidence', ''),
                    'source_file': item.get('source', ''),
                    'priority': item.get('priority', ''),
                    'confidence': 'MEDIUM',
                    'suggested_manual_review_label': 'ACCEPTABLE',
                    'reviewer_comment': ''
                })
                
            for item in r.get('monitoring_requirements', [])[:5]:
                sample_items.append({
                    'project_id': project_id,
                    'item_type': '监测要求',
                    'output_content': item.get('content', ''),
                    'evidence_text': item.get('evidence', ''),
                    'source_file': item.get('source', ''),
                    'priority': item.get('priority', ''),
                    'confidence': 'MEDIUM',
                    'suggested_manual_review_label': 'ACCEPTABLE',
                    'reviewer_comment': ''
                })
                
        json_path = os.path.join(self.review_dir, 'manual_review_sample.json')
        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(sample_items, f, ensure_ascii=False, indent=2)
            
        csv_path = os.path.join(self.review_dir, 'manual_review_sample.csv')
        if sample_items:
            with open(csv_path, 'w', encoding='utf-8', newline='') as f:
                writer = csv.DictWriter(f, fieldnames=sample_items[0].keys())
                writer.writeheader()
                writer.writerows(sample_items)
                
        logger.info(f"人工抽查样本已生成: {len(sample_items)} 条")
        return sample_items
        
    def generate_evaluation_report(self, results, metrics):
        """生成评估报告"""
        md = f"""# 真实工程样本试运行评估报告

**评估时间**: {metrics['timestamp']}

---

## 1. 运行概况

| 指标 | 数值 |
|------|------|
| 总样本数 | {metrics['total_projects']} |
| 成功 | {metrics['success_count']} |
| 失败 | {metrics['failed_count']} |
| 成功率 | {metrics['trial_success_rate']:.1f}% |

## 2. 输出覆盖率

| 模块 | 有输出项目数 | 覆盖率 |
|------|-------------|--------|
| 风险分析 | {metrics['risk_output_coverage']} | {metrics['risk_output_coverage']/metrics['total_projects']*100:.1f}% |
| 措施推荐 | {metrics['measure_output_coverage']} | {metrics['measure_output_coverage']/metrics['total_projects']*100:.1f}% |
| 监测要求 | {metrics['monitoring_output_coverage']} | {metrics['monitoring_output_coverage']/metrics['total_projects']*100:.1f}% |
| 规范约束 | {metrics['standard_constraint_coverage']} | {metrics['standard_constraint_coverage']/metrics['total_projects']*100:.1f}% |

## 3. 证据覆盖率

| 指标 | 数值 |
|------|------|
| 证据覆盖率 | {metrics['evidence_coverage_rate']:.1f}% |
| 来源覆盖率 | {metrics['source_file_coverage_rate']:.1f}% |
| 优先级覆盖率 | {metrics['priority_coverage_rate']:.1f}% |

## 4. 辅助字段生成率

| 指标 | 数值 |
|------|------|
| 人工审查项生成率 | {metrics['human_review_generation_rate']:.1f}% |
| 局限性说明生成率 | {metrics['limitation_generation_rate']:.1f}% |
| 工程实用性评分 | {metrics['practical_usefulness_score']:.1f}% |

## 5. 详细项目结果

| 项目ID | 项目名称 | 成功 | 风险 | 措施 | 监测 | 规范 | 证据率 | 来源率 |
|--------|----------|------|------|------|------|------|--------|--------|
"""
        
        for r in results:
            success = "✅" if r.get('success') else "❌"
            md += f"| {r.get('project_id', '')} | {r.get('project_name', '')} | {success} | {len(r.get('risk_analysis', []))} | {len(r.get('measure_recommendations', []))} | {len(r.get('monitoring_requirements', []))} | {len(r.get('standard_constraints', []))} | {r.get('evidence_coverage', 0):.1f}% | {r.get('source_file_coverage', 0):.1f}% |\n"
            
        report_path = os.path.join(self.reports_dir, 'real_project_trial_evaluation_report.md')
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write(md)
            
        tables_path = os.path.join(self.tables_dir, 'real_project_trial_metrics.csv')
        with open(tables_path, 'w', encoding='utf-8', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['指标', '数值', '单位'])
            for k, v in metrics.items():
                if k not in ['timestamp']:
                    writer.writerow([k, v, '%' if 'rate' in k or 'coverage' in k else 'count'])
                    
        json_path = os.path.join(self.tables_dir, 'real_project_trial_metrics.json')
        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(metrics, f, ensure_ascii=False, indent=2)
            
        logger.info(f"评估报告已生成: {report_path}")
        return metrics
        
    def generate_issue_list(self, results):
        """生成问题清单"""
        issues = []
        
        issue_id = 1
        
        for r in results:
            if len(r.get('kg_context', [])) < 5:
                issues.append({
                    'issue_id': f'ISSUE_{issue_id:03d}',
                    'issue_type': '知识图谱召回不足',
                    'description': f"项目 {r.get('project_id')} 查询结果少于5条",
                    'affected_case': r.get('project_id', ''),
                    'severity': 'HIGH',
                    'suggested_fix': '补充相关知识三元组或扩展查询关键词',
                    'next_version_recommendation': 'V5.1'
                })
                issue_id += 1
                
            if r.get('evidence_coverage', 0) < 90:
                issues.append({
                    'issue_id': f'ISSUE_{issue_id:03d}',
                    'issue_type': '证据来源不足',
                    'description': f"项目 {r.get('project_id')} 证据覆盖率 {r.get('evidence_coverage', 0):.1f}%",
                    'affected_case': r.get('project_id', ''),
                    'severity': 'MEDIUM',
                    'suggested_fix': '检查三元组 evidence_text 是否完整',
                    'next_version_recommendation': 'V5.1'
                })
                issue_id += 1
                
            if not r.get('monitoring_requirements'):
                issues.append({
                    'issue_id': f'ISSUE_{issue_id:03d}',
                    'issue_type': '监测要求不完整',
                    'description': f"项目 {r.get('project_id')} 未输出监测要求",
                    'affected_case': r.get('project_id', ''),
                    'severity': 'MEDIUM',
                    'suggested_fix': '补充监测相关知识三元组',
                    'next_version_recommendation': 'V5.1'
                })
                issue_id += 1
                
            if not r.get('risk_analysis'):
                issues.append({
                    'issue_id': f'ISSUE_{issue_id:03d}',
                    'issue_type': '风险分析缺失',
                    'description': f"项目 {r.get('project_id')} 未输出风险分析",
                    'affected_case': r.get('project_id', ''),
                    'severity': 'HIGH',
                    'suggested_fix': '补充风险相关知识三元组',
                    'next_version_recommendation': 'V5.1'
                })
                issue_id += 1
                
        md = f"""# 问题清单（下一迭代）

**生成时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

---

## 问题汇总

共发现 {len(issues)} 个问题。

| 问题ID | 类型 | 严重程度 | 受影响项目 |
|--------|------|----------|------------|
"""
        
        for issue in issues:
            md += f"| {issue['issue_id']} | {issue['issue_type']} | {issue['severity']} | {issue['affected_case']} |\n"
            
        md += """
## 详细问题

"""
        
        for issue in issues:
            md += f"""### {issue['issue_id']}: {issue['issue_type']}

- **描述**: {issue['description']}
- **受影响项目**: {issue['affected_case']}
- **严重程度**: {issue['severity']}
- **建议修复**: {issue['suggested_fix']}
- **下一版本建议**: {issue['next_version_recommendation']}

---
"""
            
        report_path = os.path.join(self.reports_dir, 'issue_list_for_next_iteration.md')
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write(md)
            
        logger.info(f"问题清单已生成: {len(issues)} 个问题")
        return issues
        
    def run_evaluation(self):
        """运行评估"""
        results = self.load_results()
        if not results:
            logger.warning("没有结果可评估")
            return None
            
        metrics = self.calculate_metrics(results)
        self.generate_manual_review_sample(results)
        self.generate_evaluation_report(results, metrics)
        self.generate_issue_list(results)
        
        return metrics


if __name__ == '__main__':
    base = "d:/杂/知识库与知识图谱/KnowledgeGraph-based-on-Raw-text-A27-main/v5_0_real_project_trial_validation"
    outputs_dir = os.path.join(base, 'pipeline_outputs')
    review_dir = os.path.join(base, 'review_outputs')
    reports_dir = os.path.join(base, 'reports')
    tables_dir = os.path.join(base, 'tables')
    
    evaluator = RealTrialEvaluator(outputs_dir, review_dir, reports_dir, tables_dir)
    metrics = evaluator.run_evaluation()
    
    if metrics:
        print(f"评估完成:")
        print(f"  成功率: {metrics['trial_success_rate']:.1f}%")
        print(f"  证据覆盖率: {metrics['evidence_coverage_rate']:.1f}%")
        print(f"  风险分析覆盖: {metrics['risk_output_coverage']}/{metrics['total_projects']}")
