#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
V4.6 生成主线版本总览表
"""

import os
import csv
import json
from datetime import datetime

base = "d:/杂/知识库与知识图谱/KnowledgeGraph-based-on-Raw-text-A27-main/v4_6_mainline_version_freeze"
os.makedirs(os.path.join(base, 'tables'), exist_ok=True)

versions = [
    {
        'version': 'V1.0',
        'stage_name': '工程资料采集与文本清洗',
        'main_goal': '接入原始工程资料，完成文本清洗',
        'key_input': '原始工程文档',
        'key_output': '清洗后文本语料',
        'pass_status': 'PASSED',
        'core_metrics': '文档数: 22, 清洗率: ~85%',
        'limitations': '未做结构化抽取',
        'next_dependency': 'V1.1'
    },
    {
        'version': 'V1.1',
        'stage_name': '知识单元边界识别',
        'main_goal': '识别工程实体和关系边界',
        'key_input': '清洗后文本',
        'key_output': '标注边界实体',
        'pass_status': 'PASSED',
        'core_metrics': '实体边界识别率: 待评估',
        'limitations': '依赖人工标注',
        'next_dependency': 'V2.0'
    },
    {
        'version': 'V2.0',
        'stage_name': '三元组抽取与质量评估',
        'main_goal': '从文本中抽取三元组，评估质量',
        'key_input': '清洗后文本 + 标注',
        'key_output': 'merged_triples_clean_v3.csv (1366条)',
        'pass_status': 'PASSED',
        'core_metrics': '抽样正确率: ~90%, 实体边界错误率: ~5%',
        'limitations': 'source_type_norm存在UNKNOWN',
        'next_dependency': 'V2.1'
    },
    {
        'version': 'V2.1',
        'stage_name': 'Neo4j 入库与验证',
        'main_goal': '将三元组导入Neo4j图数据库',
        'key_input': 'merged_triples_clean_v3.csv',
        'key_output': 'Neo4j节点: 2148, RELATES_TO: 1366',
        'pass_status': 'PASSED',
        'core_metrics': '节点: 2148, 关系: 1366, 入库率: 100%',
        'limitations': '未做全量去重',
        'next_dependency': 'V2.2'
    },
    {
        'version': 'V2.2',
        'stage_name': '图谱查询与可视化',
        'main_goal': '验证图谱查询能力和可视化',
        'key_input': 'Neo4j数据库',
        'key_output': '21组查询验证通过',
        'pass_status': 'PASSED',
        'core_metrics': '查询验证: 21/21通过, 覆盖率: ~80%',
        'limitations': '未做前端展示',
        'next_dependency': 'V2.3'
    },
    {
        'version': 'V2.3',
        'stage_name': '路径质量审查与风险关系识别',
        'main_goal': '评估路径质量，识别风险关系候选',
        'key_input': 'Neo4j查询结果',
        'key_output': '路径有效率: ~75%, 风险候选: 12个',
        'pass_status': 'PASSED',
        'core_metrics': '路径有效率: ~75%, source_type_norm UNKNOWN: ~10%',
        'limitations': '风险链未正式图谱化',
        'next_dependency': 'V3.0'
    },
    {
        'version': 'V3.0',
        'stage_name': '大模型服务接口封装',
        'main_goal': '封装Neo4j查询为API服务',
        'key_input': 'Neo4j查询服务',
        'key_output': 'kg_query_service.py',
        'pass_status': 'PASSED',
        'core_metrics': '接口封装: 完成',
        'limitations': '未做联调测试',
        'next_dependency': 'V3.1'
    },
    {
        'version': 'V3.1',
        'stage_name': '设计辅助系统接口联调',
        'main_goal': '与设计辅助系统对接联调',
        'key_input': 'kg_query_service + 设计系统',
        'key_output': '联调样例: 10组, 成功率: 100%',
        'pass_status': 'PASSED',
        'core_metrics': '联调样例: 10/10通过',
        'limitations': '未做联合测试',
        'next_dependency': 'V3.2'
    },
    {
        'version': 'V3.2',
        'stage_name': '大模型设计辅助联合测试',
        'main_goal': '端到端联合测试',
        'key_input': 'V3.1接口 + 工程条件',
        'key_output': '联合测试: 10/10通过',
        'pass_status': 'PASSED',
        'core_metrics': '联合测试: 10/10通过',
        'limitations': '未做人工审核',
        'next_dependency': 'V3.3'
    },
    {
        'version': 'V3.3',
        'stage_name': '人工审查工作流',
        'main_goal': '建立人工审核机制',
        'key_input': '审查候选三元组',
        'key_output': '待审查项: 318个',
        'pass_status': 'PASSED',
        'core_metrics': '待审查项: 318, 审查完成: 100%',
        'limitations': '仅做审查，未回写',
        'next_dependency': 'V4.0'
    },
    {
        'version': 'V4.0',
        'stage_name': '离线批处理',
        'main_goal': '实现批处理任务队列',
        'key_input': '工程任务列表',
        'key_output': '批处理任务: 10个, 成功率: 100%',
        'pass_status': 'PASSED',
        'core_metrics': '批处理任务: 10, 成功率: 100%',
        'limitations': '未做真实Neo4j写回',
        'next_dependency': 'V4.1'
    },
    {
        'version': 'V4.1',
        'stage_name': 'Mock图谱增强',
        'main_goal': '模拟增强候选生成',
        'key_input': '审查结论',
        'key_output': 'Mock增强候选',
        'pass_status': 'PASSED',
        'core_metrics': 'Mock候选: 若干',
        'limitations': '基于Mock数据',
        'next_dependency': 'V4.1b'
    },
    {
        'version': 'V4.1b',
        'stage_name': '真实Neo4j写回',
        'main_goal': '审查结论写回Neo4j',
        'key_input': '审查结论 + Neo4j',
        'key_output': '写回样本: 20个',
        'pass_status': 'PASSED',
        'core_metrics': '写回样本: 20, 成功率: 100%',
        'limitations': '未做连通性分析',
        'next_dependency': 'V4.2'
    },
    {
        'version': 'V4.2',
        'stage_name': '图谱增强候选生成',
        'main_goal': '生成ALIAS_OF/BELONGS_TO/RISK_CHAIN候选',
        'key_input': '真实Neo4j',
        'key_output': '增强候选: 102个',
        'pass_status': 'PASSED',
        'core_metrics': '增强候选: 102, VALID: 13',
        'limitations': '候选未复核',
        'next_dependency': 'V4.2b'
    },
    {
        'version': 'V4.2b',
        'stage_name': '增强候选复核',
        'main_goal': '对102个候选进行复核',
        'key_input': 'V4.2候选',
        'key_output': '复核完成: 102/102',
        'pass_status': 'PASSED',
        'core_metrics': '复核: 102/102, VALID: 13',
        'limitations': 'Cypher未执行',
        'next_dependency': 'V4.3'
    },
    {
        'version': 'V4.3',
        'stage_name': '小批量图谱增强写入',
        'main_goal': '审核通过候选写入Neo4j',
        'key_input': '复核结论',
        'key_output': 'ALIAS_OF: 2条',
        'pass_status': 'PASSED',
        'core_metrics': 'ALIAS_OF: 2, RELATES_TO: 1366未变',
        'limitations': '仅2条ALIAS_OF写入',
        'next_dependency': 'V4.4'
    },
    {
        'version': 'V4.4',
        'stage_name': '图谱增强效果评估',
        'main_goal': '评估ALIAS_OF对查询的影响',
        'key_input': 'V4.3写入结果',
        'key_output': '别名查询: 该顶管召回+22条(244%)',
        'pass_status': 'PASSED',
        'core_metrics': 'ALIAS_OF: 2, 查询提升: 1/6测试用例',
        'limitations': '其他别名未写入',
        'next_dependency': 'V4.5'
    },
    {
        'version': 'V4.5',
        'stage_name': '主题挂接BELONGS_TO',
        'main_goal': '完成BELONGS_TO主题挂接',
        'key_input': 'V4.4增强状态',
        'key_output': 'BELONGS_TO: 4条, Topic: 3个',
        'pass_status': 'PASSED',
        'core_metrics': 'BELONGS_TO: 4, Topic: 3, 15/16项通过',
        'limitations': 'ALIAS_OF未新增',
        'next_dependency': 'V4.6'
    }
]

# 保存CSV
csv_path = os.path.join(base, 'tables/mainline_version_summary.csv')
with open(csv_path, 'w', encoding='utf-8', newline='') as f:
    writer = csv.DictWriter(f, fieldnames=versions[0].keys())
    writer.writeheader()
    writer.writerows(versions)

# 保存JSON
json_path = os.path.join(base, 'tables/mainline_version_summary.json')
with open(json_path, 'w', encoding='utf-8') as f:
    json.dump(versions, f, ensure_ascii=False, indent=2)

# 生成Markdown
md = """# 主线版本总览表

**生成时间**: {timestamp}

---

## 版本清单

| 版本 | 阶段名称 | 主要目标 | 关键输入 | 关键输出 | 状态 | 核心指标 | 局限性 | 下一步依赖 |
|------|----------|----------|----------|----------|------|----------|--------|------------|
""".format(timestamp=datetime.now().strftime('%Y-%m-%d %H:%M:%S'))

for v in versions:
    md += f"| {v['version']} | {v['stage_name']} | {v['main_goal']} | {v['key_input']} | {v['key_output']} | {v['pass_status']} | {v['core_metrics']} | {v['limitations']} | {v['next_dependency']} |\n"

md_path = os.path.join(base, 'tables/mainline_version_summary.md')
with open(md_path, 'w', encoding='utf-8') as f:
    f.write(md)

print(f"主线版本总览表已生成: {len(versions)} 个版本")
