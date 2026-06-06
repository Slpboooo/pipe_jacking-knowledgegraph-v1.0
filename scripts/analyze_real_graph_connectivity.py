#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
V4.2b 第四步：真实 Neo4j 图谱连通性分析
"""

import os
import sys
import json
import logging
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class RealGraphConnectivityAnalyzer:
    def __init__(self):
        self.base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.uri = os.environ.get('NEO4J_URI', 'bolt://localhost:7687')
        self.user = os.environ.get('NEO4J_USER', 'neo4j')
        self.password = os.environ.get('NEO4J_PASSWORD', '')
        self.driver = None
        
    def connect(self):
        if not self.password:
            logger.error("NEO4J_PASSWORD 环境变量未设置")
            return False
            
        try:
            from neo4j import GraphDatabase
            self.driver = GraphDatabase.driver(self.uri, auth=(self.user, self.password))
            self.driver.verify_connectivity()
            logger.info(f"Neo4j 连接成功: {self.uri}")
            return True
        except Exception as e:
            logger.error(f"Neo4j 连接失败: {e}")
            return False
            
    def close(self):
        if self.driver:
            self.driver.close()
            
    def get_basic_stats(self):
        """获取基本统计"""
        if not self.driver:
            return None
            
        stats = {}
        with self.driver.session() as session:
            result = session.run("MATCH (n) RETURN count(n) as total_nodes")
            stats['total_nodes'] = result.single()['total_nodes']
            
            result = session.run("MATCH ()-[r]->() RETURN count(r) as total_relationships")
            stats['total_relationships'] = result.single()['total_relationships']
            
            result = session.run("MATCH (n:Entity) RETURN count(n) as entity_nodes")
            stats['entity_nodes'] = result.single()['entity_nodes']
            
            result = session.run("MATCH (n:CandidateKnowledge) RETURN count(n) as candidate_nodes")
            stats['candidate_nodes'] = result.single()['candidate_nodes']
            
        return stats
        
    def get_degree_distribution(self):
        """获取度数分布"""
        if not self.driver:
            return []
            
        with self.driver.session() as session:
            query = """
            MATCH (n:Entity)
            OPTIONAL MATCH (n)-[r]-()
            WITH n, count(r) as degree
            RETURN degree, count(n) as node_count
            ORDER BY degree
            """
            result = session.run(query)
            return [dict(record) for record in result]
            
    def get_top_entities(self, limit=50):
        """获取高频节点"""
        if not self.driver:
            return []
            
        with self.driver.session() as session:
            query = """
            MATCH (n:Entity)
            OPTIONAL MATCH (n)-[r]-()
            WITH n.name as entity_name, count(r) as degree
            WHERE entity_name IS NOT NULL
            RETURN entity_name, degree
            ORDER BY degree DESC
            LIMIT $limit
            """
            result = session.run(query, limit=limit)
            return [dict(record) for record in result]
            
    def get_scattered_nodes(self, degree_threshold=2, limit=50):
        """获取散点/弱连接节点"""
        if not self.driver:
            return []
            
        with self.driver.session() as session:
            query = """
            MATCH (n:Entity)
            OPTIONAL MATCH (n)-[r]-()
            WITH n.name as entity_name, count(r) as degree
            WHERE entity_name IS NOT NULL AND degree <= $threshold
            RETURN entity_name, degree
            ORDER BY degree ASC
            LIMIT $limit
            """
            result = session.run(query, threshold=degree_threshold, limit=limit)
            return [dict(record) for record in result]
            
    def get_suspicious_nodes(self):
        """获取可疑实体边界节点"""
        if not self.driver:
            return []
            
        suspicious_patterns = [
            '该顶管', '该工作井', '该接收井', '该管道', '该工程',
            '该顶管工作井及', '对称、分层、均匀', '坚实、平整', '动态调整'
        ]
        
        nodes = []
        with self.driver.session() as session:
            for pattern in suspicious_patterns:
                query = """
                MATCH (n:Entity)
                WHERE n.name CONTAINS $pattern
                OPTIONAL MATCH (n)-[r]-()
                WITH n.name as entity_name, count(r) as degree
                RETURN entity_name, degree
                """
                result = session.run(query, pattern=pattern)
                for record in result:
                    nodes.append(dict(record))
                    
        return nodes
        
    def calculate_degree_stats(self, degree_dist):
        """计算度数统计"""
        if not degree_dist:
            return {}
            
        total = sum(d['node_count'] for d in degree_dist)
        zero_deg = next((d['node_count'] for d in degree_dist if d['degree'] == 0), 0)
        one_deg = next((d['node_count'] for d in degree_dist if d['degree'] == 1), 0)
        two_deg = next((d['node_count'] for d in degree_dist if d['degree'] == 2), 0)
        three_plus = sum(d['node_count'] for d in degree_dist if d['degree'] >= 3)
        
        return {
            'total_nodes': total,
            'degree_0': zero_deg,
            'degree_1': one_deg,
            'degree_2': two_deg,
            'degree_3_plus': three_plus,
            'zero_degree_ratio': f"{zero_deg/total*100:.1f}%" if total > 0 else "0%"
        }
        
    def run_full_analysis(self):
        """执行完整分析"""
        if not self.connect():
            logger.error("无法连接到 Neo4j")
            return None
            
        logger.info("开始真实图谱连通性分析...")
        
        basic = self.get_basic_stats()
        degree_dist = self.get_degree_distribution()
        top_entities = self.get_top_entities(50)
        scattered = self.get_scattered_nodes(2)
        suspicious = self.get_suspicious_nodes()
        degree_stats = self.calculate_degree_stats(degree_dist)
        
        result = {
            'timestamp': datetime.now().isoformat(),
            'basic_stats': basic,
            'degree_distribution': degree_dist,
            'degree_stats': degree_stats,
            'top_50_entities': top_entities,
            'scattered_nodes': scattered,
            'suspicious_boundary_nodes': suspicious
        }
        
        self.close()
        return result
        
    def save_results(self, stats, output_dir, report_dir):
        """保存结果"""
        if not stats:
            return False
            
        os.makedirs(output_dir, exist_ok=True)
        os.makedirs(report_dir, exist_ok=True)
        
        output_path = os.path.join(output_dir, 'real_graph_connectivity_stats.json')
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(stats, f, ensure_ascii=False, indent=2)
            
        report_path = os.path.join(report_dir, 'real_graph_connectivity_report.md')
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write(self.generate_markdown_report(stats))
            
        return True
        
    def generate_markdown_report(self, stats):
        """生成 Markdown 报告"""
        basic = stats.get('basic_stats', {})
        degree_stats = stats.get('degree_stats', {})
        top_entities = stats.get('top_50_entities', [])
        scattered = stats.get('scattered_nodes', [])
        suspicious = stats.get('suspicious_boundary_nodes', [])
        
        md = f"""# V4.2b 真实图谱连通性分析报告

**生成时间**: {stats.get('timestamp', 'N/A')}

---

## 1. 基本统计

| 指标 | 数值 |
|------|------|
| 节点总数 | {basic.get('total_nodes', 'N/A')} |
| 关系总数 | {basic.get('total_relationships', 'N/A')} |
| Entity 节点数 | {basic.get('entity_nodes', 'N/A')} |
| CandidateKnowledge 节点数 | {basic.get('candidate_nodes', 'N/A')} |

## 2. 度数分布统计

| 度数范围 | 节点数 |
|----------|--------|
| degree = 0 | {degree_stats.get('degree_0', 'N/A')} |
| degree = 1 | {degree_stats.get('degree_1', 'N/A')} |
| degree = 2 | {degree_stats.get('degree_2', 'N/A')} |
| degree >= 3 | {degree_stats.get('degree_3_plus', 'N/A')} |
| **总计** | **{degree_stats.get('total_nodes', 'N/A')}** |

## 3. Top 20 高频节点

| 排名 | 实体名称 | 度数 |
|------|----------|------|
"""
        for i, entity in enumerate(top_entities[:20], 1):
            md += f"| {i} | {entity.get('entity_name', 'N/A')} | {entity.get('degree', 'N/A')} |\n"
            
        md += """
## 4. 散点/弱连接节点（degree <= 2）

| 实体名称 | 度数 |
|----------|------|
"""
        for node in scattered[:20]:
            md += f"| {node.get('entity_name', 'N/A')} | {node.get('degree', 'N/A')} |\n"
            
        md += """
## 5. 可疑实体边界节点

"""
        for node in suspicious[:10]:
            md += f"- **{node.get('entity_name', 'N/A')}** (degree={node.get('degree', 'N/A')})\n"
            
        md += """
---

**注意**: 本报告基于真实 Neo4j 数据库生成。
"""
        return md


if __name__ == '__main__':
    analyzer = RealGraphConnectivityAnalyzer()
    stats = analyzer.run_full_analysis()
    
    if stats:
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        output_dir = os.path.join(base_dir, 'outputs')
        report_dir = os.path.join(base_dir, 'reports')
        
        analyzer.save_results(stats, output_dir, report_dir)
        print(f"分析完成，节点总数: {stats['basic_stats']['total_nodes']}")
    else:
        print("分析失败，无法连接到 Neo4j")
