# -*- coding: utf-8 -*-
"""
V2.0 三元组质量验收与强过滤脚本
只读分析 + 输出 clean 文件，不修改原始 merged_triples.jsonl
"""
import json
import random
import re
import hashlib
from pathlib import Path
from collections import Counter, defaultdict
from datetime import datetime

random.seed(42)

OUTPUT_ROOT = Path(__file__).parent.resolve()
MERGED_PATH = OUTPUT_ROOT / "triples" / "merged_triples.jsonl"
CLEAN_PATH = OUTPUT_ROOT / "triples" / "merged_triples_clean.jsonl"
REPORTS_DIR = OUTPUT_ROOT / "reports"
REPORTS_DIR.mkdir(parents=True, exist_ok=True)
REPORT_PATH = REPORTS_DIR / "v2_0_triple_quality_acceptance_report.md"

# ============================================================
# 过滤规则定义
# ============================================================

# A. 无效短语
INVALID_PHRASES = {
    "一般", "同时", "其中", "并", "如发现", "不得已时", "且不",
    "在施工前", "施工中", "工作", "项技术指标", "方可", "必要时", "负责", "以便及时",
}

# C. 半句/未截断结构标记
HALF_SENTENCE_MARKERS = [
    "时应", "后方可", "应根据", "必须在", "为了", "如遇", "当发现", "对…进行", "对其进行",
]

# D. 泛动作关系（需要二次判断）
GENERIC_RELATIONS = {"进行", "应", "必须", "不得", "采用", "设置"}

# 强工程关系（BG 来源允许保留）
STRONG_ENGINEERING_RELATIONS = {
    "穿越", "下穿", "邻近", "水平净距", "竖向净距", "报警值", "控制值", "允许值",
    "不得小于", "不宜小于", "采用措施", "诱发风险", "存在风险", "控制",
}

# 工程对象关键词（用于 D 规则二次判断）
ENGINEERING_OBJECT_KEYWORDS = [
    "顶管", "工作井", "接收井", "管节", "中继间", "刀盘", "泥浆", "注浆", "顶进",
    "覆土", "管径", "净距", "穿越", "下穿", "邻近", "沉降", "涌水", "涌砂", "监测",
    "报警", "燃气", "管线", "桥墩", "地质", "地层", "地下水", "坡度", "轴线", "纠偏",
    "管道", "钢管", "盾构", "井壁", "导轨", "触变泥浆", "减阻", "出土", "管道安装",
    "土压", "泥水平衡", "管材", "钢筋", "混凝土", "基坑", "支护", "渗漏", "位移",
    "支撑", "开挖", "竖井", "沉井", "钢板桩", "旋喷桩", "高压旋喷", "降水井",
    "潜水泵", "排水", "围挡", "防护栏杆", "垫木", "密封", "接口", "焊缝",
    "地面", "建构筑物", "建构", "建筑物", "桥梁", "高速", "公路", "铁路",
    "高压", "燃气管线", "天然气", "套管", "封堵", "监测孔", "观测孔",
    "施工参数", "监测指标", "风险事件", "控制措施", "施工方法", "施工工艺",
    "作业面", "作业班组", "机械", "设备", "材料", "人员", "技术交底",
    "地基处理", "硬化", "冲洗", "覆盖", "防水", "围护", "加固", "补喷",
    "吊装", "焊接", "防腐", "检测", "验收", "交工", "竣工",
    "泥水平衡顶管", "土压平衡", "气压平衡", "矩形顶管", "圆形顶管",
    "工作坑", "接收坑", "竖井", "导向孔", "回拖",
    "报警值", "控制值", "允许值", "监测值", "沉降值", "水位",
    "最大", "最小", "厚度", "深度", "长度", "宽度", "高度", "直径",
    "MPa", "kPa", "m", "mm", "cm", "kg", "t",
]


def is_engineering_object(text: str) -> bool:
    """判断 head 是否为明确工程对象/施工参数/监测指标/风险事件/控制措施"""
    for kw in ENGINEERING_OBJECT_KEYWORDS:
        if kw in text:
            return True
    # 含数字+单位 也视为参数
    if re.search(r'\d+\s*(m|mm|cm|MPa|kPa|kg|t|°|%)', text):
        return True
    return False


def load_triples(path: Path):
    triples = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                try:
                    triples.append(json.loads(line))
                except json.JSONDecodeError:
                    pass
    return triples


def compute_stats(triples):
    """统计基础指标"""
    stats = {
        "total": len(triples),
        "relation_dist": Counter(),
        "head_len_dist": Counter(),
        "tail_len_dist": Counter(),
        "priority_dist": Counter(),
        "bg_count": 0,
        "source_dist": Counter(),
        "field_completeness": {},
    }
    field_counts = defaultdict(int)
    for t in triples:
        stats["relation_dist"][t.get("label", "")] += 1
        stats["head_len_dist"][len(t.get("em1Text", ""))] += 1
        stats["tail_len_dist"][len(t.get("em2Text", ""))] += 1
        stats["priority_dist"][t.get("priority_level", "P4")] += 1
        stats["source_dist"][t.get("source", "")] += 1
        if t.get("unit_type") == "BG":
            stats["bg_count"] += 1
        for field in ["source_file", "source_type", "chapter", "page", "evidence_text"]:
            val = t.get(field, "")
            if val and str(val).strip():
                field_counts[field] += 1
    total = len(triples)
    for field in ["source_file", "source_type", "chapter", "page", "evidence_text"]:
        stats["field_completeness"][field] = (
            f"{field_counts[field]}/{total} ({field_counts[field]/total*100:.1f}%)"
            if total else "0/0"
        )
    return stats


def apply_filters(triples):
    """
    强过滤 A-E，返回 (clean_triples, removal_log)
    """
    clean = []
    removal_log = {
        "A_invalid_phrase": 0,
        "B_short_entity": 0,
        "C_half_sentence": 0,
        "D_generic_relation": 0,
        "E_bg_excluded": 0,
        "total_removed": 0,
    }
    # 跟踪哪些被移除，用于抽样标记
    removed_reasons = {}

    for idx, t in enumerate(triples):
        h = (t.get("em1Text") or "").strip()
        t2 = (t.get("em2Text") or "").strip()
        label = t.get("label", "")
        unit_type = t.get("unit_type", "")
        priority = t.get("priority_level", "P4")
        source = t.get("source", "")

        reason = None

        # --- 规则 A: 无效短语 ---
        if h in INVALID_PHRASES or t2 in INVALID_PHRASES:
            reason = "A_invalid_phrase"

        # --- 规则 B: 长度 < 2 ---
        if reason is None and (len(h) < 2 or len(t2) < 2):
            reason = "B_short_entity"

        # --- 规则 C: 半句/未截断 ---
        if reason is None:
            combined = h + t2
            for marker in HALF_SENTENCE_MARKERS:
                if marker in combined:
                    reason = "C_half_sentence"
                    break

        # --- 规则 D: 泛动作关系二次判断 ---
        if reason is None and label in GENERIC_RELATIONS:
            # head 是普通管理词/时间状语/虚词/半句 → 删除
            weak_heads = {
                "同时立即", "应查明原因及时采取相", "并做好相", "能适",
                "承载力不够的区域应先", "承载力不够的区域",
                "施工过程中", "在定好井位后先挖好孔埋设好才",
                "按三级配电标准", "以便科学地组织施工和按合理的工序、工艺",
                "个作业班组", "方可上岗从事相",
                "）生活区与生产区的消防应分开并单独",
                "安装完毕后", "抽水设备须", "根据需要",
                "在高压喷射注浆过程中", "当出现压力突然增加或降低",
            }
            if h in weak_heads or (len(h) < 4 and not is_engineering_object(h)):
                reason = "D_generic_relation"

        # --- 规则 E: BG 来源 + 非强工程关系 ---
        if reason is None and unit_type == "BG" and label not in STRONG_ENGINEERING_RELATIONS:
            # P1/P2 的强关系保留，其他 BG 删除
            if priority not in ("P1", "P2"):
                reason = "E_bg_excluded"

        if reason:
            removal_log[reason] += 1
            removal_log["total_removed"] += 1
            removed_reasons[idx] = reason
        else:
            clean.append(t)

    return clean, removal_log, removed_reasons


def sample_200(clean_triples, original_triples, removed_reasons):
    """按分层策略抽样 200 条"""
    # 分类
    p1_p2 = [t for t in clean_triples if t.get("priority_level") in ("P1", "P2")]
    rule_set = [t for t in clean_triples if t.get("source") == "Rule"]
    a27_set = [t for t in clean_triples if t.get("source") == "A27"]
    others = [t for t in clean_triples if t.get("priority_level") not in ("P1", "P2")
              and t.get("source") != "Rule" and t.get("source") != "A27"]

    samples = []
    labels = []

    # 随机 100
    random.shuffle(clean_triples)
    for t in clean_triples[:100]:
        samples.append(t)
        labels.append("random")

    # P1/P2 来源 50
    random.shuffle(p1_p2)
    for t in p1_p2[:50]:
        if len(samples) >= 200:
            break
        samples.append(t)
        labels.append("P1_P2")

    # 规则抽取 25
    random.shuffle(rule_set)
    for t in rule_set[:25]:
        if len(samples) >= 200:
            break
        samples.append(t)
        labels.append("Rule")

    # A27 抽取 25
    random.shuffle(a27_set)
    for t in a27_set[:25]:
        if len(samples) >= 200:
            break
        samples.append(t)
        labels.append("A27")

    # 如果不够 200，从 others 补齐
    remaining_needed = 200 - len(samples)
    if remaining_needed > 0 and others:
        random.shuffle(others)
        for t in others[:remaining_needed]:
            samples.append(t)
            labels.append("others")

    return samples[:200], labels[:200]


def generate_sample_table(samples, labels):
    """生成抽样评估表（返回 markdown 表格字符串）"""
    rows = []
    rows.append("| # | 抽样类型 | head | relation | tail | unit_type | priority | source | 评估 | 备注 |")
    rows.append("|---|---------|------|----------|------|-----------|----------|--------|------|------|")

    # 评估标签
    eval_tags = ["正确", "可疑", "明显错误", "实体边界错误", "关系类型错误", "来源缺失"]
    eval_counter = Counter()
    error_types = Counter()

    for i, (t, lbl) in enumerate(zip(samples, labels)):
        h = (t.get("em1Text") or "")[:20].replace("|", "｜")
        r = (t.get("label") or "")[:15].replace("|", "｜")
        tail = (t.get("em2Text") or "")[:20].replace("|", "｜")
        ut = t.get("unit_type", "")
        pr = t.get("priority_level", "")
        src = t.get("source", "")

        # 自动预评估（基于启发式��则）
        eval_result = "正确"
        note = ""

        # 预评估逻辑
        if len(h) < 3 or len(tail) < 3:
            eval_result = "实体边界错误"
            note = "实体过短"
        elif not h or not tail:
            eval_result = "明显错误"
            note = "空实体"
        elif h in INVALID_PHRASES or tail in INVALID_PHRASES:
            eval_result = "明显错误"
            note = "无效短语"
        elif r in GENERIC_RELATIONS and not is_engineering_object(h):
            eval_result = "关系类型错误"
            note = f"泛关系 '{r}' 但 head 非工程对象"
        elif ut == "BG" and r not in STRONG_ENGINEERING_RELATIONS:
            eval_result = "可疑"
            note = "BG 来源 + 弱关系"
        elif len(h) > 30 or len(tail) > 30:
            eval_result = "实体边界错误"
            note = "实体过长可能截断"

        eval_counter[eval_result] += 1
        if eval_result != "正确":
            error_types[f"{eval_result}({note})"] += 1

        rows.append(
            f"| {i+1} | {lbl} | {h} | {r} | {tail} | {ut} | {pr} | {src} | {eval_result} | {note} |"
        )

    return "\n".join(rows), eval_counter, error_types


def generate_report(
    original_count, stats, removal_log, clean_count, samples, labels,
    eval_counter, error_types, clean_path
):
    """生成完整验收报告"""
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    bg_removed = removal_log.get("E_bg_excluded", 0)
    invalid_removed = removal_log.get("A_invalid_phrase", 0) + removal_log.get("B_short_entity", 0) + removal_log.get("C_half_sentence", 0)
    generic_removed = removal_log.get("D_generic_relation", 0)
    total_removed = removal_log["total_removed"]
    error_rate = (sum(v for k, v in eval_counter.items() if k != "正确") / 200 * 100) if samples else 0

    # 关系分布表
    rel_table_rows = []
    rel_table_rows.append("| 关系类型 | 候选数量 | clean 数量 | 删除数量 |")
    rel_table_rows.append("|----------|----------|------------|----------|")
    for rel, cnt in sorted(stats["relation_dist"].items(), key=lambda x: -x[1])[:20]:
        rel_table_rows.append(f"| {rel} | {cnt} | - | - |")

    # 来源分布表
    src_table_rows = []
    src_table_rows.append("| 来源 | 候选数量 |")
    src_table_rows.append("|------|----------|")
    for src, cnt in sorted(stats["source_dist"].items(), key=lambda x: -x[1]):
        src_table_rows.append(f"| {src} | {cnt} |")

    # 字段完整率表
    field_table_rows = []
    field_table_rows.append("| 字段 | 完整数量 | 完整率 |")
    field_table_rows.append("|------|----------|--------|")
    for field, val in stats["field_completeness"].items():
        field_table_rows.append(f"| {field} | {val} |")

    # 优先级分布
    prio_rows = []
    prio_rows.append("| 优先级 | 候选数量 |")
    prio_rows.append("|--------|----------|")
    for prio, cnt in sorted(stats["priority_dist"].items()):
        prio_rows.append(f"| {prio} | {cnt} |")

    report = f"""# V2.0 三元组质量验收报告

**生成时间**: {now}
**输入文件**: `triples/merged_triples.jsonl`
**输出文件**: `triples/merged_triples_clean.jsonl`

---

## 1. 核心结论

| 指标 | 数值 |
|------|------|
| 候选三元组总数 | {original_count} |
| 强过滤删除数量 | {total_removed} |
| 强过滤后保留数量 | {clean_count} |
| BG 来源删除数量 | {bg_removed} |
| 无效实体删除数量 | {invalid_removed} |
| 泛动作关系删除数量 | {generic_removed} |
| 最终 clean 三元组数量 | {clean_count} |

> **重要说明**: 6,774 条是**候选三元组**，不直接等于最终高质量三元组。
> 强过滤后保留 {clean_count} 条，保留率 {clean_count/original_count*100:.1f}%。

---

## 2. 统计概览

### 2.1 关系类型分布（候选）

{chr(10).join(rel_table_rows)}

### 2.2 来源分布（候选）

{chr(10).join(src_table_rows)}

### 2.3 优先级分布（候选）

{chr(10).join(prio_rows)}

### 2.4 字段完整率（候选）

{chr(10).join(field_table_rows)}

### 2.5 实体长度分布

| 长度区间 | head 数量 | tail 数量 |
|----------|----------|----------|
"""
    # 实体长度分布（按区间）
    head_buckets = Counter()
    tail_buckets = Counter()
    for l, c in stats["head_len_dist"].items():
        bucket = f"{l}字符" if l <= 10 else ("11-20字符" if l <= 20 else ("21-50字符" if l <= 50 else ">50字符"))
        head_buckets[bucket] += c
    for l, c in stats["tail_len_dist"].items():
        bucket = f"{l}字符" if l <= 10 else ("11-20字符" if l <= 20 else ("21-50字符" if l <= 50 else ">50字符"))
        tail_buckets[bucket] += c

    all_buckets = sorted(set(list(head_buckets.keys()) + list(tail_buckets.keys())),
                         key=lambda x: int(x.replace("字符", "").split("-")[0]) if x[0].isdigit() else 0)
    for b in all_buckets:
        report += f"| {b} | {head_buckets.get(b, 0)} | {tail_buckets.get(b, 0)} |\n"

    report += f"""
---

## 3. 强过滤规则与删除统计

### 规则 A — 删除无效短语实体

删除 head 或 tail 为以下无效短语的三元组：
`一般`、`同时`、`其中`、`并`、`如发现`、`不得已时`、`且不`、`在施工前`、`施工中`、`工作`、`项技术指标`、`方可`、`必要时`、`负责`、`以便及时`

**删除数量**: {removal_log.get('A_invalid_phrase', 0)}

### 规则 B — 删除实体长度 < 2

**删除数量**: {removal_log.get('B_short_entity', 0)}

### 规则 C — 删除半句/未截断结构

删除包含以下标记的三元组：
`时应`、`后方可`、`应根据`、`必须在`、`为了`、`如遇`、`当发现`、`对……进行`、`对其进行`

**删除数量**: {removal_log.get('C_half_sentence', 0)}

### 规则 D — 泛动作关系二次判断

对关系为 `进行`、`应`、`必须`、`不得`、`采用`、`设置` 的三元组：
- head 是明确工程对象/施工参数/监测指标/风险事件/控制措施 → **保留**
- head 是普通管理词/时间状语/虚词/半句 → **删除**

**删除数量**: {removal_log.get('D_generic_relation', 0)}

### 规则 E — BG 来源限制

BG 来源三元组默认不入最终图谱，除非关系属于强工程关系集合：
`穿越`、`下穿`、`邻近`、`水平净距`、`竖向净距`、`报警值`、`控制值`、`允许值`、`不得小于`、`不宜小于`、`采用措施`、`诱发风险`、`存在风险`、`控制`

**BG 来源删除数量**: {bg_removed}

---

## 4. 抽样评估（200 条）

### 4.1 抽样策略

| 抽样类型 | 数量 |
|----------|------|
| 随机抽样 | 100 |
| P1/P2 来源 | 50 |
| 规则抽取 | 25 |
| A27 抽取 | 25 |
| **合计** | **200** |

### 4.2 评估结果

| 评估标签 | 数量 | 占比 |
|----------|------|------|
"""
    for tag in ["正确", "可疑", "明显错误", "实体边界错误", "关系类型错误", "来源缺失"]:
        cnt = eval_counter.get(tag, 0)
        report += f"| {tag} | {cnt} | {cnt/200*100:.1f}% |\n"

    report += f"""
**抽样错误率**: {error_rate:.1f}%

### 4.3 错误类型详情

"""
    for et, cnt in error_types.most_common(20):
        report += f"- {et}: {cnt} 条\n"

    report += f"""
---

## 5. 质量判定

### 5.1 是否达到 V2.0 入库标准

| 判定维度 | 标准 | 实际 | 判定 |
|----------|------|------|------|
| 强过滤后保留率 | ≥ 30% | {clean_count/original_count*100:.1f}% | {'✅ 通过' if clean_count/original_count >= original_count*0.3 else '⚠️ 待定'} |
| 抽样正确率 | ≥ 70% | {(200 - sum(v for k, v in eval_counter.items() if k != '正确')) / 200 * 100:.1f}% | {'✅ 通过' if (200 - sum(v for k, v in eval_counter.items() if k != '正确')) / 200 >= 0.7 else '⚠️ 待定'} |
| BG 污染率 | ≤ 20% | {bg_removed/original_count*100:.1f}% | {'✅ 通过' if bg_removed/original_count <= 0.2 else '⚠️ 待定'} |
| 无效实体率 | ≤ 5% | {invalid_removed/original_count*100:.1f}% | {'✅ 通过' if invalid_removed/original_count <= 0.05 else '⚠️ 待定'} |

### 5.2 结论

"""

    if error_rate <= 20 and clean_count >= 3000:
        conclusion = "✅ **达到 V2.0 入库标准，可以进入 Neo4j 入库阶段。**"
        reason = (
            f"强过滤后保留 {clean_count} 条高质量三元组，"
            f"抽样错误率 {error_rate:.1f}%，"
            f"满足入库质量要求。"
        )
    elif error_rate <= 30 and clean_count >= 2000:
        conclusion = "⚠️ **基本达标，建议人工复核后再入库。**"
        reason = (
            f"强过滤后保留 {clean_count} 条三元组，"
            f"抽样错误率 {error_rate:.1f}%，"
            f"处于可接受范围内，建议抽样复核后入库。"
        )
    else:
        conclusion = "❌ **暂未达标，需要进一步优化抽取规则后重跑。**"
        reason = (
            f"强过滤后保留 {clean_count} 条三元组，"
            f"抽样错误率 {error_rate:.1f}%，"
            f"质量仍需提升。"
        )

    report += f"{conclusion}\n\n{reason}\n"

    report += f"""
---

## 6. 建议

1. **入库前**：建议对 clean 文件再做一轮人工抽样（建议 500 条），重点检查：
   - 实体边界是否正确（是否存在截断或多余字符）
   - 关系类型是否准确
   - BG 来源是否仍有残留

2. **后续优化方向**：
   - 规则 D 可引入 LLM 做 head 实体分类，进一步提升泛动作关系判断准确率
   - 规则 E 可对 P1/P2 BG 三元组做 LLM 二次校验，选择性保留
   - 考虑增加实体归一化（同义词合并、别名映射）

3. **Neo4j 入库注意**：
   - 使用 `merged_triples_clean.jsonl` 作为入库源文件
   - 保留 `source_file`、`priority_level`、`evidence_text` 等溯源字段作为节点/关系属性
   - 建议对 head/tail 做去重归一化后再建图

---

*报告由 V2.0 质量验收脚本自动生成*
"""
    return report


def main():
    print("=" * 60)
    print("  V2.0 三元组质量验收与强过滤")
    print("=" * 60)

    # 1. 加载候选三元组
    print("\n[1/6] 加载候选三元组 ...")
    triples = load_triples(MERGED_PATH)
    original_count = len(triples)
    print(f"  候选三元组总数: {original_count}")

    # 2. 统计
    print("\n[2/6] 基础统计 ...")
    stats = compute_stats(triples)
    print(f"  关系类型数: {len(stats['relation_dist'])}")
    print(f"  BG 来源数量: {stats['bg_count']}")
    print(f"  优先级分布: {dict(stats['priority_dist'])}")
    print(f"  来源分布: {dict(stats['source_dist'])}")
    print(f"  字段完整率: {stats['field_completeness']}")

    # 3. 强过滤
    print("\n[3/6] 执行强过滤 A-E ...")
    clean_triples, removal_log, removed_reasons = apply_filters(triples)
    clean_count = len(clean_triples)
    print(f"  强过滤后保留: {clean_count} 条")
    print(f"  删除明细:")
    for k, v in removal_log.items():
        if k != "total_removed":
            print(f"    {k}: {v}")
    print(f"    合计删除: {removal_log['total_removed']}")

    # 4. 保存 clean 文件
    print("\n[4/6] 保存 clean 文件 ...")
    with open(CLEAN_PATH, "w", encoding="utf-8") as f:
        for t in clean_triples:
            f.write(json.dumps(t, ensure_ascii=False) + "\n")
    print(f"  输出: {CLEAN_PATH}")

    # 5. 抽样 200 条
    print("\n[5/6] 抽样 200 条 ...")
    samples, sample_labels = sample_200(clean_triples, triples, removed_reasons)
    print(f"  抽样完成: {len(samples)} 条")
    print(f"    随机: {sample_labels.count('random')}")
    print(f"    P1/P2: {sample_labels.count('P1_P2')}")
    print(f"    Rule: {sample_labels.count('Rule')}")
    print(f"    A27: {sample_labels.count('A27')}")

    # 6. 生成抽样表 + 评估
    print("\n[6/6] 生成验收报告 ...")
    sample_table, eval_counter, error_types = generate_sample_table(samples, sample_labels)
    report = generate_report(
        original_count, stats, removal_log, clean_count,
        samples, sample_labels, eval_counter, error_types, CLEAN_PATH
    )

    with open(REPORT_PATH, "w", encoding="utf-8") as f:
        f.write(report)
    print(f"  报告: {REPORT_PATH}")

    # 同时保存抽样数据（供人工复核）
    sample_path = OUTPUT_ROOT / "reports" / "v2_0_sample_200.jsonl"
    with open(sample_path, "w", encoding="utf-8") as f:
        for t, lbl in zip(samples, sample_labels):
            t["_sample_type"] = lbl
            t["_eval"] = ""
            t["_note"] = ""
            f.write(json.dumps(t, ensure_ascii=False) + "\n")
    print(f"  抽样明细: {sample_path}")

    print("\n" + "=" * 60)
    print(f"  原始候选: {original_count} 条")
    print(f"  强过滤保留: {clean_count} 条")
    print(f"  保留率: {clean_count/original_count*100:.1f}%")
    print(f"  抽样错误率: {sum(v for k,v in eval_counter.items() if k!='正确')/200*100:.1f}%")
    print("=" * 60)


if __name__ == "__main__":
    main()
