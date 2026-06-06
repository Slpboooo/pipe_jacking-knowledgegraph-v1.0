#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
V4.2b 第三步：Neo4j 连接检查脚本
修复认证连接问题
"""

import os
import sys
import json
import logging
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def check_environment_variables():
    """检查环境变量"""
    uri = os.environ.get('NEO4J_URI', 'bolt://localhost:7687')
    user = os.environ.get('NEO4J_USER', 'neo4j')
    password = os.environ.get('NEO4J_PASSWORD', '')
    
    return uri, user, password


def try_connect_neo4j(uri, user, password):
    """尝试连接 Neo4j"""
    try:
        from neo4j import GraphDatabase
    except ImportError:
        logger.error("neo4j 驱动未安装，请运行: pip install neo4j")
        return None, "neo4j 驱动未安装"
    
    try:
        driver = GraphDatabase.driver(uri, auth=(user, password))
        driver.verify_connectivity()
        logger.info(f"Neo4j 连接成功: {uri}")
        return driver, None
    except Exception as e:
        error_msg = str(e)
        logger.error(f"Neo4j 连接失败: {error_msg}")
        return None, error_msg


def query_graph_stats(driver):
    """查询图谱统计"""
    stats = {}
    
    with driver.session() as session:
        try:
            result = session.run("MATCH (n) RETURN count(n) as total_nodes")
            stats['total_nodes'] = result.single()['total_nodes']
        except Exception as e:
            stats['total_nodes'] = f"Error: {e}"
            
        try:
            result = session.run("MATCH ()-[r]->() RETURN count(r) as total_relationships")
            stats['total_relationships'] = result.single()['total_relationships']
        except Exception as e:
            stats['total_relationships'] = f"Error: {e}"
            
        try:
            result = session.run("MATCH (n:Entity) RETURN count(n) as entity_nodes")
            stats['entity_nodes'] = result.single()['entity_nodes']
        except Exception as e:
            stats['entity_nodes'] = f"Error: {e}"
            
        try:
            result = session.run("MATCH (n:CandidateKnowledge) RETURN count(n) as candidate_nodes")
            stats['candidate_nodes'] = result.single()['candidate_nodes']
        except Exception as e:
            stats['candidate_nodes'] = f"Error: {e}"
            
        try:
            result = session.run("MATCH ()-[r:RELATES_TO]->() RETURN count(r) as relates_to_count")
            stats['relates_to_count'] = result.single()['relates_to_count']
        except Exception as e:
            stats['relates_to_count'] = f"Error: {e}"
            
        try:
            result = session.run("MATCH ()-[r]->() WHERE r.review_decision IS NOT NULL RETURN count(r) as reviewed_count")
            stats['reviewed_count'] = result.single()['reviewed_count']
        except Exception as e:
            stats['reviewed_count'] = f"Error: {e}"
            
        try:
            result = session.run("MATCH ()-[r]->() WHERE r.final_status IS NOT NULL RETURN count(r) as final_status_count")
            stats['final_status_count'] = result.single()['final_status_count']
        except Exception as e:
            stats['final_status_count'] = f"Error: {e}"
            
    return stats


def generate_connection_report(uri, user, success, stats, error_msg, report_path):
    """生成连接报告"""
    success_text = "成功" if success else "失败"
    
    md = f"""# V4.2b Neo4j 连接检查报告

**检查时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

---

## 连接信息

| 参数 | 值 |
|------|-----|
| URI | `{uri}` |
| 用户 | `{user}` |
| 连接状态 | **{success_text}** |

## 连接结果

"""
    
    if success:
        md += f"""### 图谱统计

| 指标 | 数值 |
|------|------|
| 节点总数 | {stats.get('total_nodes', 'N/A')} |
| 关系总数 | {stats.get('total_relationships', 'N/A')} |
| Entity 节点数 | {stats.get('entity_nodes', 'N/A')} |
| CandidateKnowledge 节点数 | {stats.get('candidate_nodes', 'N/A')} |
| RELATES_TO 关系数 | {stats.get('relates_to_count', 'N/A')} |
| 带 review_decision 的关系 | {stats.get('reviewed_count', 'N/A')} |
| 带 final_status 的关系 | {stats.get('final_status_count', 'N/A')} |

"""
    else:
        md += f"""### 连接失败原因

```
{error_msg}
```

### 解决方案

1. 确认 Neo4j 服务已启动
2. 检查用户名密码是否正确
3. 在终端设置环境变量：
   ```bash
   export NEO4J_PASSWORD=your_password
   ```
   或
   ```powershell
   $env:NEO4J_PASSWORD="your_password"
   ```
4. 如果使用 Docker，确认端口映射正确

"""
    
    with open(report_path, 'w', encoding='utf-8') as f:
        f.write(md)
        
    return success


def main():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    report_dir = os.path.join(base_dir, 'reports')
    os.makedirs(report_dir, exist_ok=True)
    
    report_path = os.path.join(report_dir, 'real_neo4j_connection_check.md')
    
    uri, user, password = check_environment_variables()
    
    if not password:
        error_msg = "环境变量 NEO4J_PASSWORD 未设置"
        logger.error(error_msg)
        
        md = f"""# V4.2b Neo4j 连接检查报告

**检查时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## 连接状态: 失败

### 原因

**{error_msg}**

### 解决方案

请在运行前设置环境变量：

```bash
export NEO4J_PASSWORD=your_neo4j_password
```

或使用 PowerShell：

```powershell
$env:NEO4J_PASSWORD="your_neo4j_password"
```

然后重新运行此脚本。
"""
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write(md)
            
        logger.error(error_msg)
        logger.error(f"报告已生成: {report_path}")
        return False
        
    driver, error_msg = try_connect_neo4j(uri, user, password)
    
    if driver is None:
        generate_connection_report(uri, user, False, {}, error_msg, report_path)
        logger.error(f"连接失败: {error_msg}")
        logger.error(f"报告已生成: {report_path}")
        return False
        
    stats = query_graph_stats(driver)
    driver.close()
    
    success = generate_connection_report(uri, user, True, stats, None, report_path)
    
    if success:
        logger.info("连接检查完成")
        
    return success


if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)
