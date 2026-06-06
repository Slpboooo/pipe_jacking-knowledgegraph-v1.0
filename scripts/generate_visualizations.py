#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
V4.2 第十步：生成可视化图表
"""

import os
import sys
import json
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

try:
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    import matplotlib.font_manager as fm
    HAS_MATPLOTLIB = True
except ImportError:
    HAS_MATPLOTLIB = False
    logger.warning("matplotlib 未安装，将生成文本报告替代")


class VisualizationGenerator:
    def __init__(self, outputs_dir, figures_dir):
        self.outputs_dir = outputs_dir
        self.figures_dir = figures_dir
        os.makedirs(figures_dir, exist_ok=True)
        
        if HAS_MATPLOTLIB:
            plt.rcParams['font.sans-serif'] = ['SimHei', 'DejaVu Sans', 'Arial Unicode MS']
            plt.rcParams['axes.unicode_minus'] = False
            
    def load_connectivity_stats(self):
        """加载连通性统计"""
        filepath = os.path.join(self.outputs_dir, 'graph_connectivity_stats.json')
        if os.path.exists(filepath):
            with open(filepath, 'r', encoding='utf-8') as f:
                return json.load(f)
        return None
        
    def load_candidates(self, filename):
        """加载候选文件"""
        filepath = os.path.join(self.outputs_dir, filename)
        if os.path.exists(filepath):
            with open(filepath, 'r', encoding='utf-8') as f:
                return [json.loads(line) for line in f if line.strip()]
        return []
        
    def plot_degree_distribution(self, stats):
        """绘制度数分布图"""
        if not HAS_MATPLOTLIB or not stats:
            return
            
        degree_dist = stats.get('degree_distribution', [])
        if not degree_dist:
            return
            
        degrees = [d['degree'] for d in degree_dist]
        counts = [d['node_count'] for d in degree_dist]
        
        fig, ax = plt.subplots(figsize=(12, 6))
        ax.bar(degrees, counts, color='steelblue', alpha=0.7)
        ax.set_xlabel('Degree', fontsize=12)
        ax.set_ylabel('Number of Nodes', fontsize=12)
        ax.set_title('Graph Node Degree Distribution', fontsize=14)
        ax.grid(axis='y', alpha=0.3)
        
        filepath = os.path.join(self.figures_dir, 'degree_distribution.png')
        plt.tight_layout()
        plt.savefig(filepath, dpi=150)
        plt.close()
        
        logger.info(f"度数分布图已生成: {filepath}")
        
    def plot_top_entities(self, stats):
        """绘制高频节点图"""
        if not HAS_MATPLOTLIB or not stats:
            return
            
        top_entities = stats.get('top_50_entities', [])[:20]
        if not top_entities:
            return
            
        names = [e['entity_name'][:15] for e in top_entities]
        degrees = [e['degree'] for e in top_entities]
        
        fig, ax = plt.subplots(figsize=(12, 8))
        y_pos = range(len(names))
        ax.barh(y_pos, degrees, color='coral', alpha=0.7)
        ax.set_yticks(y_pos)
        ax.set_yticklabels(names, fontsize=9)
        ax.set_xlabel('Degree', fontsize=12)
        ax.set_title('Top 20 High-Degree Entities', fontsize=14)
        ax.invert_yaxis()
        ax.grid(axis='x', alpha=0.3)
        
        filepath = os.path.join(self.figures_dir, 'top_entities.png')
        plt.tight_layout()
        plt.savefig(filepath, dpi=150)
        plt.close()
        
        logger.info(f"高频节点图已生成: {filepath}")
        
    def plot_entity_normalization_types(self):
        """绘制实体归一候选类型分布图"""
        if not HAS_MATPLOTLIB:
            return
            
        candidates = self.load_candidates('entity_normalization_candidates.jsonl')
        if not candidates:
            return
            
        type_counts = {}
        for c in candidates:
            ctype = c.get('candidate_type', 'UNKNOWN')
            type_counts[ctype] = type_counts.get(ctype, 0) + 1
            
        fig, ax = plt.subplots(figsize=(8, 6))
        labels = list(type_counts.keys())
        sizes = list(type_counts.values())
        colors = ['#ff9999', '#66b3ff', '#99ff99', '#ffcc99']
        
        ax.pie(sizes, labels=labels, colors=colors[:len(labels)],
               autopct='%1.1f%%', startangle=90)
        ax.set_title('Entity Normalization Candidate Types', fontsize=14)
        
        filepath = os.path.join(self.figures_dir, 'entity_normalization_types.png')
        plt.tight_layout()
        plt.savefig(filepath, dpi=150)
        plt.close()
        
        logger.info(f"实体归一候选类型分布图已生成: {filepath}")
        
    def plot_topic_attachment_distribution(self):
        """绘制主题挂接候选分布图"""
        if not HAS_MATPLOTLIB:
            return
            
        candidates = self.load_candidates('topic_attachment_candidates.jsonl')
        if not candidates:
            return
            
        topic_counts = {}
        for c in candidates:
            topic = c.get('topic_name', 'UNKNOWN')
            topic_counts[topic] = topic_counts.get(topic, 0) + 1
            
        topics = list(topic_counts.keys())
        counts = list(topic_counts.values())
        
        fig, ax = plt.subplots(figsize=(10, 8))
        y_pos = range(len(topics))
        ax.barh(y_pos, counts, color='mediumseagreen', alpha=0.7)
        ax.set_yticks(y_pos)
        ax.set_yticklabels([t.replace('主题', '') for t in topics], fontsize=9)
        ax.set_xlabel('Number of Entities', fontsize=12)
        ax.set_title('Topic Attachment Candidates Distribution', fontsize=14)
        ax.invert_yaxis()
        ax.grid(axis='x', alpha=0.3)
        
        filepath = os.path.join(self.figures_dir, 'topic_attachment_distribution.png')
        plt.tight_layout()
        plt.savefig(filepath, dpi=150)
        plt.close()
        
        logger.info(f"主题挂接分布图已生成: {filepath}")
        
    def plot_risk_chain_types(self):
        """绘制风险链候选类型分布图"""
        if not HAS_MATPLOTLIB:
            return
            
        candidates = self.load_candidates('risk_chain_candidates.jsonl')
        if not candidates:
            return
            
        category_counts = {}
        for c in candidates:
            cat = c.get('risk_category', 'UNKNOWN')
            category_counts[cat] = category_counts.get(cat, 0) + 1
            
        fig, ax = plt.subplots(figsize=(8, 6))
        labels = list(category_counts.keys())
        sizes = list(category_counts.values())
        colors = ['#ff6b6b', '#ffa07a', '#ffd700', '#90ee90', '#87ceeb', '#dda0dd']
        
        ax.pie(sizes, labels=labels, colors=colors[:len(labels)],
               autopct='%1.1f%%', startangle=90)
        ax.set_title('Risk Chain Candidate Categories', fontsize=14)
        
        filepath = os.path.join(self.figures_dir, 'risk_chain_types.png')
        plt.tight_layout()
        plt.savefig(filepath, dpi=150)
        plt.close()
        
        logger.info(f"风险链类型分布图已生成: {filepath}")
        
    def plot_candidate_overview(self):
        """绘制增强候选总览图"""
        if not HAS_MATPLOTLIB:
            return
            
        candidate_files = [
            ('entity_normalization_candidates.jsonl', 'Entity\nNormalization'),
            ('alias_of_candidates.jsonl', 'ALIAS_OF'),
            ('topic_attachment_candidates.jsonl', 'BELONGS_TO'),
            ('risk_chain_candidates.jsonl', 'Risk Chain'),
            ('unmatched_review_kg_update_candidates.jsonl', 'KG Update'),
        ]
        
        counts = []
        labels = []
        
        for filename, label in candidate_files:
            candidates = self.load_candidates(filename)
            counts.append(len(candidates))
            labels.append(label)
            
        fig, ax = plt.subplots(figsize=(10, 6))
        bars = ax.bar(labels, counts, color=['#4a90d9', '#50c878', '#da70d6', '#ff6347', '#ffa500'], alpha=0.8)
        
        for bar, count in zip(bars, counts):
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                    f'{count}',
                    ha='center', va='bottom', fontsize=11)
                    
        ax.set_ylabel('Number of Candidates', fontsize=12)
        ax.set_title('V4.2 Graph Enhancement Candidates Overview', fontsize=14)
        ax.grid(axis='y', alpha=0.3)
        
        total = sum(counts)
        ax.text(0.95, 0.95, f'Total: {total}',
                transform=ax.transAxes, fontsize=12,
                verticalalignment='top', horizontalalignment='right',
                bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
        
        filepath = os.path.join(self.figures_dir, 'candidate_overview.png')
        plt.tight_layout()
        plt.savefig(filepath, dpi=150)
        plt.close()
        
        logger.info(f"候选总览图已生成: {filepath}")
        
    def generate_all_figures(self):
        """生成所有图表"""
        stats = self.load_connectivity_stats()
        
        self.plot_degree_distribution(stats)
        self.plot_top_entities(stats)
        self.plot_entity_normalization_types()
        self.plot_topic_attachment_distribution()
        self.plot_risk_chain_types()
        self.plot_candidate_overview()
        
        logger.info("所有图表生成完成")


if __name__ == '__main__':
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    outputs_dir = os.path.join(base_dir, 'outputs')
    figures_dir = os.path.join(base_dir, 'figures')
    
    generator = VisualizationGenerator(outputs_dir, figures_dir)
    generator.generate_all_figures()
