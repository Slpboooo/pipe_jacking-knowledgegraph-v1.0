# -*- coding: utf-8 -*-
"""
V2.0 A27 图谱构建包装模块

功能:
  - 切换 data/raw_data/raw_data.txt 为 V2.0 知识单元
  - 调用 KnowledgeGraphBuilder 完成迭代构建
  - 结果输出到 v2_0/graph_results/
"""
from __future__ import annotations

import sys
from pathlib import Path
from argparse import Namespace

PROJECT_ROOT = Path(__file__).parent.parent.resolve()
sys.path.insert(0, str(PROJECT_ROOT))


def run_a27(output_root: Path, min_level: str = "P3") -> bool:
    """运行 A27 图谱构建"""
    try:
        from config.settings import settings, load_dotenv
        from modules.knowledge_graph_builder import KnowledgeGraphBuilder

        load_dotenv()
        settings.setup_cuda()

        project_name = "v2_0_a27"
        args = Namespace(
            project=project_name,
            resume=None,
            gpu=settings.DEFAULT_GPU,
        )

        kg_builder = KnowledgeGraphBuilder(args)

        print("  Step 1/4: 从 raw_data.txt 构建基础图谱 ...")
        kg_builder.get_base_kg_from_txt()

        print("  Step 2/4: 开始迭代扩展 ...")
        max_iter = settings.MAX_ITERATION
        version = 0

        while kg_builder.version < max_iter:
            kg_builder.run_iteration()
            version = kg_builder.version

            if version > 0:
                ratio = kg_builder.extend_ratio()
                if ratio < settings.EXTEND_RATIO_THRESHOLD:
                    print(f"  扩展率 {ratio:.4f} 低于阈值，停止迭代")
                    break

        graph_dir = output_root / "graph_results"
        graph_dir.mkdir(parents=True, exist_ok=True)

        # 复制最终结果
        if kg_builder.kg_paths:
            final_kg = Path(kg_builder.kg_paths[-1])
            dest = graph_dir / "final_kg.jsonl"
            import shutil
            shutil.copy(final_kg, dest)
            print(f"  最终图谱: {dest}")

        print("  A27 图谱构建完成")
        return True

    except Exception as e:
        print(f"  [WARN] A27 图谱构建失败: {e}")
        print("  建议: 确认 GPU/CUDA 环境及模型路径")
        return False
