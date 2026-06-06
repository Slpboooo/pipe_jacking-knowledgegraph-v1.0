# -*- coding: utf-8 -*-
"""诊断：尝试解析前 5 个文件，看看哪步卡住"""
import sys
from pathlib import Path
import time

sys.path.insert(0, str(Path(__file__).parent.parent.resolve()))

from v2_0_batch_real_project_ingestion.document_parser import parse_single_file

SUPPORTED_EXTENSIONS = {
    ".pdf": "PDF", ".doc": "Word", ".docx": "Word",
    ".xls": "Excel", ".xlsx": "Excel",
    ".dwg": "CAD", ".dxf": "CAD",
    ".txt": "TXT", ".csv": "CSV",
}

raw_dir = Path(r"D:\杂\知识库与知识图谱\KnowledgeGraph-based-on-Raw-text-A27-main\v2_0_batch_real_project_ingestion\raw_materials")
scan_root = raw_dir / "顶管方案"
print(f"扫描目录: {scan_root}")
print(f"是否存在: {scan_root.exists()}")

files = []
for fp in scan_root.rglob("*"):
    if not fp.is_file():
        continue
    if fp.name.startswith("~$"):
        continue
    ext = fp.suffix.lower()
    if ext in SUPPORTED_EXTENSIONS:
        files.append(fp)

print(f"文件总数: {len(files)}")
print(f"前 10 个文件: {[f.name for f in files[:10]]}")

print("\n尝试解析前 5 个文件 ...")
for i, fp in enumerate(files[:5]):
    print(f"\n[{i+1}/5] 解析: {fp.name} ({fp.suffix})")
    t0 = time.time()
    try:
        blocks = parse_single_file(fp)
        elapsed = time.time() - t0
        valid = [b for b in blocks if b.get("block_text")]
        print(f"  OK, {len(blocks)} 块 / {len(valid)} 有效, 耗时 {elapsed:.1f}s")
        if valid:
            print(f"  预览: {valid[0]['block_text'][:80]}...")
    except Exception as e:
        elapsed = time.time() - t0
        print(f"  失败: {e}, 耗时 {elapsed:.1f}s")
