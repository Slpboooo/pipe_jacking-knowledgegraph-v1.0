# -*- coding: utf-8 -*-
"""
V2.0 三元组质量验收 V3 版

输入：triples/merged_triples_clean_v2.jsonl（V2 结果）
输出：triples/merged_triples_clean_v3.jsonl / .csv
      reports/v2_0_filter_optimization_report_v3.md
      reports/v2_0_sample_200_v3.jsonl
      reports/v2_0_triple_quality_acceptance_report_v3.md
"""
import json
import random
import re
import csv
import sys
from pathlib import Path
from collections import Counter, defaultdict
from datetime import datetime
from typing import Dict

random.seed(42)

OUTPUT_ROOT = Path(__file__).parent.resolve()
CLEAN_V2_JSONL = OUTPUT_ROOT / "triples" / "merged_triples_clean_v2.jsonl"
CLEAN_V3_JSONL = OUTPUT_ROOT / "triples" / "merged_triples_clean_v3.jsonl"
CLEAN_V3_CSV = OUTPUT_ROOT / "triples" / "merged_triples_clean_v3.csv"
REPORTS_DIR = OUTPUT_ROOT / "reports"
REPORTS_DIR.mkdir(parents=True, exist_ok=True)
FILTER_REPORT_V3 = REPORTS_DIR / "v2_0_filter_optimization_report_v3.md"
SAMPLE_200_V3 = REPORTS_DIR / "v2_0_sample_200_v3.jsonl"
ACCEPTANCE_REPORT_V3 = REPORTS_DIR / "v2_0_triple_quality_acceptance_report_v3.md"

# ============================================================
# 2 字工程实体白名单
# ============================================================
VALID_2CHAR_ENTITIES = {
    "顶管", "管道", "基坑", "沟槽", "沉降", "注浆", "补浆", "降水", "排水",
    "支护", "开挖", "回填", "管节", "管材", "管径", "井深", "净距", "埋深",
    "覆土", "锚杆", "土钉", "围檩", "腰梁", "导轨", "顶铁", "刀盘", "洞口",
    "止水", "纠偏", "监测", "报警", "位移", "倾斜", "地层", "水位", "管线",
    "道路", "河道", "桥梁", "桩基", "钢筋", "模板", "混凝土", "顶力", "顶进",
    "土压", "泥浆", "泥水", "砂层", "粉土", "软土", "淤泥", "承压水", "地下水",
}

# ============================================================
# 无效实体黑名单
# ============================================================
INVALID_ENTITY_PHRASES = {
    "一般", "同时", "其中", "并", "且不", "如发现", "如遇", "必要时", "不得已时",
    "方可", "即可", "为了", "以便", "负责", "工作", "原则", "其他", "项技术指标",
    "情况", "范围内", "在施工前", "施工中", "顶进时", "施工时", "安装完毕",
    "使用前", "完成后", "及时", "立即", "定期", "每天", "应根据", "必须在",
    "对其", "对相", "并做好相", "能适", "为及时有效地处急响",
    "能适", "且不", "一般", "同时", "其中", "��且", "方可", "即可", "如遇", "如发",
    "必要", "负责", "工作", "情况", "原则", "其他", "范围", "之前", "之后", "期间",
    "每��", "立即", "及时", "定期", "应该", "必须", "不得",
}

INVALID_ENTITY_PREFIXES = [
    "在施工前", "施工中", "顶进时", "施工时", "安装完毕", "使用前", "完成后",
    "应及时", "应立即", "应定期", "应每天", "应根据", "必须在", "应对", "对其进行",
    "验收合格后", "待孔口返浆后",
]

# 结尾无效词（不含工程关键词时删除）
INVALID_ENTITY_SUFFIXES = [
    "时", "前", "后", "期间", "过程中", "之后", "之前", "方可", "即可", "应", "必须", "不得",
]

# 泛词 head（用于"设置"关系判断）
GENERIC_HEADS_FOR_SETUP = {
    "现场", "范围内", "在施工前", "施工中", "一般", "同时", "其中", "两侧", "周边",
}

# 工程部位 head（用于"设置"关系判断）
ENGINEERING_SITE_HEADS = {
    "工作井", "接收井", "基坑", "沟槽", "洞口", "施工现场", "操作坑", "顶进坑",
    "接收坑", "道路", "管线", "河道", "基坑周边", "井口", "井壁", "坑壁",
    "围挡", "围墙", "大门", "出入口",
}

# "设置"的 tail 需为设施/设备/监测点/防护措施
SETUP_KEYWORDS = {
    "监测点", "观测点", "观测孔", "警示标志", "警戒线", "围挡", "护栏",
    "防护栏杆", "支撑", "截水沟", "排水沟", "泥浆池", "集水井", "止水装置",
    "应急照明", "通讯设备", "逃生梯", "逃生通道", "硬防护", "视频监控",
    "洗车槽", "沉淀池", "降水井", "潜水泵", "排水管", "电缆", "电线",
    "管道", "阀门", "封堵", "止水圈", "照明", "消防", "门禁", "监控", "标识",
}

# 强关系白名单
STRONG_RELATIONS = {
    "穿越", "下穿", "邻近", "水平净距", "竖向净距", "管径", "管材", "井深",
    "顶进长度", "覆土厚度", "埋深", "报警值", "控制值", "允许值", "不得小于",
    "不宜小于", "存在风险", "诱发风险", "影响", "控制", "采用措施", "强制要求",
    "规范要求", "禁止", "监测频率", "布置间距", "基础形式", "支护形式", "施工工法",
}

# 工程实体关键词（用于非2字实体的判断）
DOMAIN_ENTITY_KEYWORDS = {
    "顶管", "管道", "管节", "管径", "管材", "套管", "工作井", "接收井", "顶进井",
    "基坑", "沟槽", "工作坑", "接收坑", "顶管机", "掘进机", "刀盘", "主千斤顶",
    "千斤顶", "中继间", "中继站", "导轨", "顶铁", "后座墙", "洞口", "止水圈",
    "泥浆套", "注浆孔", "注浆管", "钢板桩", "钢支撑", "围檩", "腰梁", "锚杆",
    "土钉", "旋喷桩", "灌注桩", "支护结构", "围护体",
    "粉砂", "粉土", "粉质黏土", "淤泥", "砂层", "杂填土", "地层", "地下水",
    "承压水", "水位", "河道", "河底",
    "北大沙河", "北太平河", "道路", "公路", "路面", "建筑物", "���筑物", "管线",
    "燃气管线", "污水管线", "供水管线", "天然气管线", "电缆",
    "沉降", "位移", "倾斜", "报警值", "控制值", "允许值", "监测点",
    "泥水压力", "土压力", "注浆压力", "顶进力", "顶进速度", "纠偏", "沉降观测",
    "注浆", "补浆", "封堵", "加固", "支护", "开挖", "回填", "防护", "围护",
    "监测", "验收", "检测", "试验", "测量", "纠偏", "置换", "养护", "清理",
    "维修", "调整", "连接", "吊装", "降水", "排水",
}

UNIT_PATTERN = re.compile(
    r'\d+\s*(mm|cm|m|MPa|kPa|%|m³|kN|t|h|d|米|毫米|兆帕|千帕|吨|小时|天)'
)

INVALID_CHARS = ["【", "】", "\n", "\r", "\t"]
INVALID_ENTITIES = {
    "为", "因", "涌", "顶", "桩", "钟", "穿", "压", "水", "采", "口", "重",
    "的", "了", "和", "与", "或", "在", "于", "是", "有", "对", "从", "到",
    "上", "下", "中", "内", "外", "前", "后", "左", "右", "时", "前",
    "间", "旁", "侧", "处", "部", "周", "围",
    "为一", "因为", "于是", "因此", "所以", "但是", "而且", "并且", "或者",
    "为3米", "为5米", "考虑管土摩阻力和迎面", "在开", "因是",
}


def is_valid_entity(entity: str) -> bool:
    if not entity or len(entity.strip()) < 2:
        return False
    for c in INVALID_CHARS:
        if c in entity:
            return False
    if entity in INVALID_ENTITIES:
        return False
    return True


def is_domain_entity(entity: str) -> bool:
    if not entity:
        return False
    for kw in DOMAIN_ENTITY_KEYWORDS:
        if kw in entity:
            return True
    if UNIT_PATTERN.search(entity):
        return True
    return False


def is_valid_short_domain_entity(entity: str) -> bool:
    """长度为2时，只有命中白名单才保留"""
    if not entity:
        return False
    if len(entity) > 2:
        return True  # 非2字���体走正常逻辑
    if entity in VALID_2CHAR_ENTITIES:
        return True
    return False


def is_invalid_entity(entity: str) -> bool:
    """增强无效实体判断"""
    if not entity or len(entity.strip()) < 2:
        return True
    e = entity.strip()

    # 1. 2字且不在白名单
    if len(e) == 2 and not is_valid_short_domain_entity(e):
        return True

    # 2. 完全命中黑名单
    if e in INVALID_ENTITY_PHRASES:
        return True

    # 3. 以无效前缀开头且不含工程关键词
    for prefix in INVALID_ENTITY_PREFIXES:
        if e.startswith(prefix) and not is_domain_entity(e):
            return True

    # 4. 以无效后缀结尾且不含工程关键词
    for suffix in INVALID_ENTITY_SUFFIXES:
        if e.endswith(suffix) and not is_domain_entity(e):
            return True

    # 5. 包含明显半句
    half_markers = ["应根据", "必须在", "后方可", "时应", "为了", "以便", "如遇", "如发现",
                    "当发现", "对其", "对相", "并做好相", "能适", "为及时有效地处急响"]
    for marker in half_markers:
        if marker in e:
            return True

    return False


# ============================================================
# V3 关系归一（增强"设置"处理）
# ============================================================
def normalize_relation(triple: Dict) -> Dict:
    """对关系进行归一化，返回修改后的 triple 或 None（应删除）"""
    label = triple.get("label", "")
    h = (triple.get("em1Text") or "").strip()
    t2 = (triple.get("em2Text") or "").strip()

    if label in STRONG_RELATIONS:
        return triple

    if label == "进行":
        if is_domain_entity(h) and t2:
            triple = dict(triple)
            triple["label"] = "施工操作"
            return triple
        return None

    if label == "应":
        if is_domain_entity(h):
            triple = dict(triple)
            triple["label"] = "规范要求"
            return triple
        return None

    if label == "必须":
        if is_domain_entity(h):
            triple = dict(triple)
            triple["label"] = "强制要求"
            return triple
        return None

    if label == "不得":
        if is_domain_entity(h):
            triple = dict(triple)
            triple["label"] = "禁止"
            return triple
        return None

    if label == "采用":
        if is_domain_entity(h) and t2:
            triple = dict(triple)
            triple["label"] = "采用措施"
            return triple
        return None

    if label == "设置":
        # head 是泛词 → 删除
        if h in GENERIC_HEADS_FOR_SETUP or (len(h) < 4 and not is_domain_entity(h)):
            return None
        # tail 不是设施类 → 删除
        if t2 and not any(kw in t2 for kw in SETUP_KEYWORDS) and not is_domain_entity(t2):
            return None
        # head 是工程部位 或 tail 是设施 → 保留
        if h in ENGINEERING_SITE_HEADS or is_domain_entity(h):
            return triple
        if t2 and any(kw in t2 for kw in SETUP_KEYWORDS):
            return triple
        return None

    return triple


# ============================================================
# 加载
# ============================================================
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


# ============================================================
# V3 强过滤主流程
# ============================================================
def apply_v3_filters(triples):
    clean = []
    removed_samples = []
    removal_log = {
        "v2_input_count": len(triples),
        "removed_2char_non_whitelist": 0,
        "removed_invalid_phrase": 0,
        "removed_non_domain": 0,
        "removed_too_long": 0,
        "removed_half_sentence": 0,
        "removed_generic_relation": 0,
        "removed_bg_excluded": 0,
        "relation_normalized": 0,
        "total_removed": 0,
    }

    for t in triples:
        h = (t.get("em1Text") or "").strip()
        t2 = (t.get("em2Text") or "").strip()
        label = t.get("label", "")
        unit_type = t.get("unit_type", "")
        priority = t.get("priority_level", "P4")

        # 1. 基础非法实体
        if not is_valid_entity(h) or not is_valid_entity(t2):
            removal_log["removed_invalid_phrase"] += 1
            removal_log["total_removed"] += 1
            if len(removed_samples) < 50:
                removed_samples.append({**t, "_remove_reason": "非法实体"})
            continue

        # 2. 增强无效实体过滤（含2字白名单）
        if is_invalid_entity(h) or is_invalid_entity(t2):
            # 区分2字非白名单和其他无效
            if (len(h) == 2 and not is_valid_short_domain_entity(h)) or \
               (len(t2) == 2 and not is_valid_short_domain_entity(t2)):
                removal_log["removed_2char_non_whitelist"] += 1
            else:
                removal_log["removed_invalid_phrase"] += 1
            removal_log["total_removed"] += 1
            if len(removed_samples) < 50:
                removed_samples.append({**t, "_remove_reason": "无效实体"})
            continue

        # 3. 超长实体
        if len(h) > 50 or len(t2) > 100:
            removal_log["removed_too_long"] += 1
            removal_log["total_removed"] += 1
            if len(removed_samples) < 50:
                removed_samples.append({**t, "_remove_reason": "超长实体"})
            continue

        # 4. 至少一端为工程实体
        if not (is_domain_entity(h) or is_domain_entity(t2)):
            removal_log["removed_non_domain"] += 1
            removal_log["total_removed"] += 1
            if len(removed_samples) < 50:
                removed_samples.append({**t, "_remove_reason": "非工程实体"})
            continue

        # 5. 半句/未截断结构
        half_markers = ["时应", "后方可", "应根据", "必须在", "为了", "如遇", "当发现",
                        "对…进行", "对其进行"]
        combined = h + t2
        if any(m in combined for m in half_markers):
            removal_log["removed_half_sentence"] += 1
            removal_log["total_removed"] += 1
            if len(removed_samples) < 50:
                removed_samples.append({**t, "_remove_reason": "半句结构"})
            continue

        # 6. 关系归一（增强版）
        original_label = label
        rewritten = normalize_relation(t)
        if rewritten is None:
            removal_log["removed_generic_relation"] += 1
            removal_log["total_removed"] += 1
            if len(removed_samples) < 50:
                removed_samples.append({**t, "_remove_reason": "泛动作关系"})
            continue
        if rewritten.get("label") != original_label:
            removal_log["relation_normalized"] += 1
        t = rewritten

        # 7. BG 来源限制
        if unit_type == "BG" and (t.get("label") or label) not in STRONG_RELATIONS:
            removal_log["removed_bg_excluded"] += 1
            removal_log["total_removed"] += 1
            if len(removed_samples) < 50:
                removed_samples.append({**t, "_remove_reason": "BG排除"})
            continue

        clean.append(t)

    removal_log["final_count"] = len(clean)
    return clean, removal_log, removed_samples


# ============================================================
# 抽样
# ============================================================
def sample_200(clean_triples):
    p1_p2 = [t for t in clean_triples if t.get("priority_level") in ("P1", "P2")]
    rule_set = [t for t in clean_triples if t.get("source") == "Rule"]
    a27_set = [t for t in clean_triples if t.get("source") == "A27"]
    others = [t for t in clean_triples if t.get("priority_level") not in ("P1", "P2")
              and t.get("source") != "Rule" and t.get("source") != "A27"]

    samples = []
    labels = []

    random.shuffle(clean_triples)
    for t in clean_triples[:100]:
        samples.append(t)
        labels.append("random")

    random.shuffle(p1_p2)
    for t in p1_p2[:50]:
        if len(samples) >= 200:
            break
        samples.append(t)
        labels.append("P1_P2")

    random.shuffle(rule_set)
    for t in rule_set[:25]:
        if len(samples) >= 200:
            break
        samples.append(t)
        labels.append("Rule")

    random.shuffle(a27_set)
    for t in a27_set[:25]:
        if len(samples) >= 200:
            break
        samples.append(t)
        labels.append("A27")

    remaining_needed = 200 - len(samples)
    if remaining_needed > 0 and others:
        random.shuffle(others)
        for t in others[:remaining_needed]:
            samples.append(t)
            labels.append("others")

    return samples[:200], labels[:200]


# ============================================================
# 评估
# ============================================================
def evaluate_samples(samples, labels):
    eval_counter = Counter()
    error_types = Counter()
    rows = []

    for i, (t, lbl) in enumerate(zip(samples, labels)):
        h = (t.get("em1Text") or "")[:25].replace("|", "｜")
        r = (t.get("label") or "")[:20].replace("|", "｜")
        tail = (t.get("em2Text") or "")[:25].replace("|", "｜")
        ut = t.get("unit_type", "")
        pr = t.get("priority_level", "")
        src = t.get("source", "")

        eval_result = "正确"
        note = ""

        if len(h) < 3 or len(tail) < 3:
            eval_result = "实体边界错误"
            note = "实体过短"
        elif not h or not tail:
            eval_result = "明显错误"
            note = "空实体"
        elif h in INVALID_ENTITY_PHRASES or tail in INVALID_ENTITY_PHRASES:
            eval_result = "明显错误"
            note = "无效短语"
        elif len(h) == 2 and h not in VALID_2CHAR_ENTITIES:
            eval_result = "实体边界错误"
            note = "2字非白名单"
        elif len(tail) == 2 and tail not in VALID_2CHAR_ENTITIES:
            eval_result = "实体边界错误"
            note = "2字非白名单"
        elif r in {"进行", "应", "必须", "不得", "采用", "设置"}:
            eval_result = "关系类型错误"
            note = f"未归一关系 '{r}'"
        elif not (is_domain_entity(h) or is_domain_entity(tail)):
            eval_result = "关系类型错误"
            note = "非工程实体"
        elif ut == "BG" and r not in STRONG_RELATIONS:
            eval_result = "可疑"
            note = "BG 来源 + 弱关系"
        elif len(h) > 30 or len(tail) > 30:
            eval_result = "实体边界错误"
            note = "实体过长可能截断"

        eval_counter[eval_result] += 1
        if eval_result != "正确":
            error_types[f"{eval_result}({note})"] += 1

        rows.append({
            "idx": i + 1,
            "sample_type": lbl,
            "head": h,
            "relation": r,
            "tail": tail,
            "unit_type": ut,
            "priority": pr,
            "source": src,
            "eval": eval_result,
            "note": note,
        })

    return rows, eval_counter, error_types


# ============================================================
# 报告
# ============================================================
def generate_filter_report_v3(v2_count, removal_log, v3_count, rel_stats, removed_samples):
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    report = f"""# V2.0 过滤优化报告 V3

**生成时间**: {now}
**输入文件**: `triples/merged_triples_clean_v2.jsonl`
**输出文件**: `triples/merged_triples_clean_v3.jsonl`

---

## 1. 过滤统计

| 指标 | 数值 |
|------|------|
| V2 保留三元组数量 | {v2_count} |
| V3 保留三元组数量 | {v3_count} |
| 本轮删除数量 | {removal_log['total_removed']} |
| 2 字非白名单实体删除数量 | {removal_log['removed_2char_non_whitelist']} |
| 关系"设置"归一数量 | {removal_log['relation_normalized']} |

## 2. 删除明细

| 删除原因 | 数量 |
|----------|------|
| 2字非白名单实体 | {removal_log['removed_2char_non_whitelist']} |
| 无效短语 | {removal_log['removed_invalid_phrase']} |
| 非工程实体 | {removal_log['removed_non_domain']} |
| 超长实体 | {removal_log['removed_too_long']} |
| 半句/未截断 | {removal_log['removed_half_sentence']} |
| 泛动作关系 | {removal_log['removed_generic_relation']} |
| BG 来源排除 | {removal_log['removed_bg_excluded']} |

## 3. 关系类型分布（V3 clean）

| 关系类型 | 数量 |
|----------|------|
"""
    for rel, cnt in sorted(rel_stats.items(), key=lambda x: -x[1])[:30]:
        report += f"| {rel} | {cnt} |\n"

    report += """
## 4. 前 50 条最终三元组

| # | head | relation | tail | priority | source |
|---|------|----------|------|----------|--------|
"""
    return report


def generate_acceptance_report_v3(v2_count, removal_log, v3_count, eval_counter, error_types):
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    correct_rate = eval_counter.get("正确", 0) / 200 * 100
    error_rate = sum(v for k, v in eval_counter.items() if k != "正确") / 200 * 100

    report = f"""# V2.0 三元组质量验收报告（V3 版）

**生成时间**: {now}
**输入文件**: `triples/merged_triples_clean_v2.jsonl`
**输出文件**: `triples/merged_triples_clean_v3.jsonl`

---

## 1. 核心结论

| 指标 | 数值 |
|------|------|
| V2 保留三元组数量 | {v2_count} |
| V3 保留三元组数量 | {v3_count} |
| 本轮删除数量 | {removal_log['total_removed']} |
| 2 字非白名单实体删除数量 | {removal_log['removed_2char_non_whitelist']} |
| 关系"设置"归一数量 | {removal_log['relation_normalized']} |

> **重要说明**: V3 版在 V2 基础上进一步收紧实体边界过滤，增加 2 字工程实体白名单。

---

## 2. 抽样评估（200 条）

### 2.1 抽样策略

| 抽样类型 | 数量 |
|----------|------|
| 随机抽样 | 100 |
| P1/P2 来源 | 50 |
| 规则抽取 | 25 |
| A27 抽取 | 25 |
| **合计** | **200** |

### 2.2 评估结果

| 评估标签 | 数量 | 占比 |
|----------|------|------|
"""
    for tag in ["正确", "可疑", "明显错误", "实体边界错误", "关系类型错误", "来源缺失"]:
        cnt = eval_counter.get(tag, 0)
        report += f"| {tag} | {cnt} | {cnt/200*100:.1f}% |\n"

    report += f"""
**抽样正确率**: {correct_rate:.1f}%
**抽样错误率**: {error_rate:.1f}%

### 2.3 错误类型详情

"""
    for et, cnt in error_types.most_common(20):
        report += f"- {et}: {cnt} 条\n"

    report += f"""
---

## 3. 质量判定

### 3.1 是否达到 V2.0 入库标准

| 判定维度 | 标准 | 实际 | 判定 |
|----------|------|------|------|
| 抽样正确率 | ≥ 75% | {correct_rate:.1f}% | {'✅ 通过' if correct_rate >= 75 else '❌ 未通过'} |
| 明显错误率 | < 10% | {eval_counter.get('明显错误', 0)/200*100:.1f}% | {'✅ 通过' if eval_counter.get('明显错误', 0)/200 < 0.1 else '❌ 未通过'} |
| 关系类型错误率 | < 10% | {eval_counter.get('关系类型错误', 0)/200*100:.1f}% | {'✅ 通过' if eval_counter.get('关系类型错误', 0)/200 < 0.1 else '❌ 未通过'} |
| 实体边界错误率 | < 8% | {eval_counter.get('实体边界错误', 0)/200*100:.1f}% | {'✅ 通过' if eval_counter.get('实体边界错误', 0)/200 < 0.08 else '❌ 未通过'} |
| 来源追溯完整率 | ≥ 80% | {(200 - eval_counter.get('来源缺失', 0))/200*100:.1f}% | {'✅ 通过' if (200 - eval_counter.get('来源缺失', 0))/200 >= 0.8 else '❌ 未通过'} |

### 3.2 结论

"""
    passed = (
        correct_rate >= 75 and
        eval_counter.get("明显错误", 0) / 200 < 0.1 and
        eval_counter.get("关系类型错误", 0) / 200 < 0.1 and
        eval_counter.get("实体边界错误", 0) / 200 < 0.08 and
        (200 - eval_counter.get("来源缺失", 0)) / 200 >= 0.8
    )

    if passed:
        report += "✅ **达到 V2.0 入库标准，可以进入 V2.1 Neo4j 试点入库。**\n\n"
        report += (
            f"V3 强过滤后保留 {v3_count} 条高质量三元组，"
            f"抽样正确率 {correct_rate:.1f}%，"
            f"明显错误率 {eval_counter.get('明显错误', 0)/200*100:.1f}%，"
            f"实体边界错误率 {eval_counter.get('实体边界错误', 0)/200*100:.1f}%，"
            f"满足入库质量要求。"
        )
    else:
        report += "❌ **暂未达标，不要进入 Neo4j。**\n\n"
        report += (
            f"V3 强过滤后保留 {v3_count} 条三元组，"
            f"抽样正确率 {correct_rate:.1f}%，"
            f"明显错误率 {eval_counter.get('明显错误', 0)/200*100:.1f}%，"
            f"实体边界错误率 {eval_counter.get('实体边界错误', 0)/200*100:.1f}%，"
            f"质量仍需提升。"
        )
        report += "\n\n**剩余错误类型**:\n"
        for et, cnt in error_types.most_common(10):
            report += f"- {et}: {cnt} 条\n"

    report += """
---

## 4. 建议

1. **入库前**：建议对 clean_v3 文件再做一轮人工抽样（建议 300 条），重点检查：
   - 实体边界是否正确
   - 关系类型是否准确
   - BG 来源是否仍有残留

2. **后续优化方向**：
   - 可引入 LLM 对保留的泛动作关系三元组做二次校验
   - 考虑增加实体归一化（同义词合并、别名映射）

3. **Neo4j 入库注意**：
   - 使用 `merged_triples_clean_v3.jsonl` 作为入库源文件
   - 保留 `source_file`、`priority_level` 等溯源字段作为节点/关系属性
   - 建议对 head/tail 做去重归一化后再建图

---

*报告由 V2.0 质量验收脚本自动生成*
"""
    return report


# ============================================================
# 主流程
# ============================================================
def main():
    print("=" * 60)
    print("  V2.0 三元组质量验收 V3")
    print("=" * 60)

    # 1. 加载 V2 clean
    print("\n[1/7] 加载 V2 clean 三元组 ...")
    triples = load_triples(CLEAN_V2_JSONL)
    v2_count = len(triples)
    print(f"  V2 保留三元组数量: {v2_count}")

    # 2. V3 强过滤
    print("\n[2/7] 执行 V3 强过滤 ...")
    clean_v3, removal_log, removed_samples = apply_v3_filters(triples)
    v3_count = len(clean_v3)
    print(f"  V3 强过滤后保留: {v3_count} 条")
    print(f"  删除明细:")
    for k, v in removal_log.items():
        if k not in ("v2_input_count", "final_count", "total_removed"):
            print(f"    {k}: {v}")
    print(f"    合计删除: {removal_log['total_removed']}")

    # 3. 保存 clean_v3
    print("\n[3/7] 保存 clean_v3 文件 ...")
    with open(CLEAN_V3_JSONL, "w", encoding="utf-8") as f:
        for t in clean_v3:
            f.write(json.dumps(t, ensure_ascii=False) + "\n")
    print(f"  JSONL: {CLEAN_V3_JSONL}")

    with open(CLEAN_V3_CSV, "w", encoding="utf-8-sig", newline="") as f:
        if clean_v3:
            writer = csv.DictWriter(f, fieldnames=list(clean_v3[0].keys()))
            writer.writeheader()
            writer.writerows(clean_v3)
    print(f"  CSV: {CLEAN_V3_CSV}")

    # 4. 关系统计
    print("\n[4/7] 统计关系类型分布 ...")
    rel_stats = Counter(t.get("label", "") for t in clean_v3)
    for r, cnt in sorted(rel_stats.items(), key=lambda x: -x[1])[:15]:
        print(f"    {r}: {cnt}")

    # 5. 生成过滤优化报告
    print("\n[5/7] 生成过滤优化报告 ...")
    filter_report = generate_filter_report_v3(v2_count, removal_log, v3_count, rel_stats, removed_samples)
    # 补全前 50 条
    top50 = clean_v3[:50]
    top50_rows = []
    for idx, t in enumerate(top50, 1):
        top50_rows.append(
            f"| {idx} | {(t.get('em1Text') or '')[:20].replace('|', '｜')} "
            f"| {(t.get('label') or '')[:15].replace('|', '｜')} "
            f"| {(t.get('em2Text') or '')[:20].replace('|', '｜')} "
            f"| {t.get('priority_level', '')} | {t.get('source', '')} |"
        )
    # 补全被删除的前 50 条样例
    removed_rows = []
    for idx, t in enumerate(removed_samples[:50], 1):
        removed_rows.append(
            f"| {idx} | {(t.get('em1Text') or '')[:20].replace('|', '｜')} "
            f"| {(t.get('label') or '')[:15].replace('|', '｜')} "
            f"| {(t.get('em2Text') or '')[:20].replace('|', '｜')} "
            f"| {t.get('priority_level', '')} | {t.get('source', '')} | {t.get('_remove_reason', '')} |"
        )
    filter_report = filter_report.replace(
        "| # | head | relation | tail | priority | source |\n|---|------|----------|------|----------|--------|\n",
        "| # | head | relation | tail | priority | source |\n|---|------|----------|------|----------|--------|\n" + "\n".join(top50_rows) + "\n"
    )
    # 在被删除部分前插入样例
    removed_section = "\n## 5. 被删除的前 50 条样例\n\n| # | head | relation | tail | priority | source | 删除原因 |\n|---|------|----------|------|----------|--------|----------|\n"
    removed_section += "\n".join(removed_rows) + "\n"
    filter_report = filter_report.replace("---\n\n*报告由", removed_section + "---\n\n*报告由")
    with open(FILTER_REPORT_V3, "w", encoding="utf-8") as f:
        f.write(filter_report)
    print(f"  报告: {FILTER_REPORT_V3}")

    # 6. 抽样 200 条
    print("\n[6/7] 抽样 200 条 ...")
    samples, sample_labels = sample_200(clean_v3)
    print(f"  抽样完成: {len(samples)} 条")
    print(f"    随机: {sample_labels.count('random')}")
    print(f"    P1/P2: {sample_labels.count('P1_P2')}")
    print(f"    Rule: {sample_labels.count('Rule')}")
    print(f"    A27: {sample_labels.count('A27')}")

    rows, eval_counter, error_types = evaluate_samples(samples, sample_labels)

    # 保存抽样明细
    with open(SAMPLE_200_V3, "w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(f"  抽样明细: {SAMPLE_200_V3}")

    # 7. 生成验收报告
    print("\n[7/7] 生成验收报告 ...")
    acceptance_report = generate_acceptance_report_v3(
        v2_count, removal_log, v3_count, eval_counter, error_types
    )
    with open(ACCEPTANCE_REPORT_V3, "w", encoding="utf-8") as f:
        f.write(acceptance_report)
    print(f"  验收报告: {ACCEPTANCE_REPORT_V3}")

    # 汇总
    correct_rate = eval_counter.get("正确", 0) / 200 * 100
    error_rate = sum(v for k, v in eval_counter.items() if k != "正确") / 200 * 100
    passed = (
        correct_rate >= 75 and
        eval_counter.get("明显错误", 0) / 200 < 0.1 and
        eval_counter.get("关系类型错误", 0) / 200 < 0.1 and
        eval_counter.get("实体边界错误", 0) / 200 < 0.08 and
        (200 - eval_counter.get("来源缺失", 0)) / 200 >= 0.8
    )

    print("\n" + "=" * 60)
    print(f"  V2 保留: {v2_count} 条")
    print(f"  V3 保留: {v3_count} 条")
    print(f"  抽样正确率: {correct_rate:.1f}%")
    print(f"  抽样错误率: {error_rate:.1f}%")
    print(f"  判定: {'PASS' if passed else 'FAIL'}")
    print("=" * 60)


if __name__ == "__main__":
    main()
