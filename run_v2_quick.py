# -*- coding: utf-8 -*-
"""V2.0 快速运行脚本 - 仅规则抽取，跳过 A27 GPU 构建"""
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent.resolve()
sys.path.insert(0, str(PROJECT_ROOT))

output_root = Path(__file__).parent.resolve()

print('=' * 60)
print('  V2.0 批量真实工程资料接入')
print('=' * 60)

# ---- Step 1: 文档解析 ----
print('\n[Step 1/5] 文档解析 ...')
try:
    from document_parser import parse_documents
    total_blocks = parse_documents(output_root)
    print(f'  文本块总数: {total_blocks}')
except Exception as e:
    print(f'  [WARN] 解析失败: {e}')
    import traceback; traceback.print_exc()
    total_blocks = 0

# ---- Step 2: 知识单元抽取 ----
print('\n[Step 2/5] 知识单元抽取 ...')
try:
    from unit_extractor import extract_units, quality_check
    total_units = extract_units(output_root)
    print(f'  知识单元总数: {total_units}')
    quality_check(output_root)
except Exception as e:
    print(f'  [WARN] 知识单元抽取失败: {e}')
    import traceback; traceback.print_exc()
    total_units = 0

# ---- Step 3: 优先级预处理 ----
print('\n[Step 3/5] 优先级预处理 ...')
try:
    from priority_preprocessor import preprocess_priority
    preprocess_priority(output_root, 'P3')
except Exception as e:
    print(f'  [WARN] 优先级预处理失败: {e}')
    import traceback; traceback.print_exc()

# ---- Step 4: 规则三元组抽取 ----
print('\n[Step 4/5] 规则三元组抽取 + 合并清洗 ...')
try:
    from triple_merger import run_rule_extraction, merge_and_clean
    run_rule_extraction(output_root)
    merge_and_clean(output_root)
except Exception as e:
    print(f'  [WARN] 规则抽取失败: {e}')
    import traceback; traceback.print_exc()

# ---- Step 5: 生成报告 ----
print('\n[Step 5/5] 生成验收报告 ...')
try:
    from reporting import generate_final_reports
    generate_final_reports(output_root)
except Exception as e:
    print(f'  [WARN] 报告生成失败: {e}')
    import traceback; traceback.print_exc()

print('\n' + '=' * 60)
print('  V2.0 接入完成！')
print('=' * 60)
