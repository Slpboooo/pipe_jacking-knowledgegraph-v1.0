# -*- coding: utf-8 -*-
"""
V4.0 批处理运行入口
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from pipeline.offline_batch_runner import run_offline_batch


if __name__ == '__main__':
    result = run_offline_batch()
    print(f"批处理完成: {result['batch_id']}")
    print(f"成功: {result['batch_summary']['success_count']}/{result['batch_summary']['total_projects']}")
    print(f"成功率: {result['batch_summary']['success_rate']}%")
    print(f"总耗时: {result['total_duration']}s")
