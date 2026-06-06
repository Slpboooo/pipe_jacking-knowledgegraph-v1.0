# -*- coding: utf-8 -*-
"""
V2.0 规则三元组抽取与合并清洗模块（强过滤版）

功能:
  - 复用 modules/pipejacking/rule_triple_extractor.py 增强版抽取
  - 复用 modules/pipejacking/exporters.py 清洗逻辑
  - 合并 A27 结果 + 规则抽取结果，去重并补来源追溯
  - V2 增强：工程实体白名单、无效实体黑名单、实体归一化、泛动作关系重写过滤
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Dict, List, Set, Tuple

PROJECT_ROOT = Path(__file__).parent.parent.resolve()
sys.path.insert(0, str(PROJECT_ROOT))

# ============================================================
# 工程实体白名单（至少一端命中才允许保留）
# ============================================================
DOMAIN_ENTITY_KEYWORDS = {
    # 管材/设备
    "顶管", "管道", "管节", "管径", "管材", "套管", "工作井", "接收井", "顶进井",
    "基坑", "沟槽", "工作坑", "接收坑", "顶管机", "掘进机", "刀盘", "主千斤顶",
    "千斤顶", "中继间", "中继站", "导轨", "顶铁", "后座墙", "洞口", "止水圈",
    "泥浆套", "注浆孔", "注浆管", "钢板桩", "钢支撑", "围檩", "腰梁", "锚杆",
    "土钉", "旋喷桩", "灌注桩", "支护结构", "围护体",
    # 地层/地质
    "粉砂", "粉土", "粉质黏土", "淤泥", "砂层", "杂填土", "地层", "地下水",
    "承压水", "水位", "河道", "河底",
    # 周边环境
    "北大沙河", "北太平河", "道路", "公路", "路面", "建筑物", "构筑物", "管线",
    "燃气管线", "污水管线", "供水管线", "天然气管线", "电缆",
    # 监测/控制参数
    "沉降", "位移", "倾斜", "报警值", "控制值", "允许值", "监测点",
    "泥水压力", "土压力", "注浆压力", "顶进力", "顶进速度", "纠偏", "沉降观测",
    # 施工动作/措施
    "注浆", "补浆", "封堵", "加固", "支护", "开挖", "回填", "防护", "围护",
    "监测", "验收", "检测", "试验", "测量", "纠偏", "置换", "养护", "清理",
    "维修", "调整", "连接", "吊装",
    # 降水/排水
    "降水", "排水",
}

# 数值单位（命中即视为参数实体）
UNIT_PATTERN = re.compile(
    r'\d+\s*(mm|cm|m|MPa|kPa|%|m³|kN|t|h|d|米|毫米|兆帕|千帕|吨|小时|天)'
)

# ============================================================
# 无效实体黑名单
# ============================================================
INVALID_ENTITY_PHRASES = {
    "一般", "同时", "其中", "并", "且不", "如发现", "如遇", "必要时", "不得已时",
    "方可", "即可", "为了", "以便", "负责", "工作", "原则", "其他", "项技术指标",
    "情况", "范围内", "在施工前", "施工中", "顶进时", "施工时", "安装完毕",
    "使用前", "完成后", "及时", "立即", "定期", "每天", "应根据", "必须在",
    "对其", "对相", "并做好相", "能适", "为及时有效地处急响",
}

# 开头即无效短语（不包含工程关键词时删除）
INVALID_ENTITY_PREFIXES = [
    "在施工前", "施工中", "顶进时", "施工时", "安装完毕", "使用前", "完成后",
    "应及时", "应立即", "应定期", "应每天", "应根据", "必须在", "应对", "对其进行",
]

# ============================================================
# 强关系白名单（优先保留）
# ============================================================
STRONG_RELATIONS = {
    "穿越", "下穿", "邻近", "水平净距", "竖向净距", "管径", "管材", "井深",
    "顶进长度", "覆土厚度", "埋深", "报警值", "控制值", "允许值", "不得小于",
    "不宜小于", "存在风险", "诱发风险", "影响", "控制", "采用措施", "强制要求",
    "规范要求", "禁止", "监测频率", "布置间距", "基础形式", "支护形式", "施工工法",
}

# ============================================================
# 原有无效实体集合
# ============================================================
INVALID_ENTITIES: Set[str] = {
    "为", "因", "涌", "顶", "桩", "钟", "穿", "压", "水", "采", "口", "重",
    "的", "了", "和", "与", "或", "在", "于", "是", "有", "对", "从", "到",
    "上", "下", "中", "内", "外", "前", "后", "左", "右", "时", "前",
    "间", "旁", "侧", "处", "部", "周", "围",
    "为一", "因为", "于是", "因此", "所以", "但是", "而且", "并且", "或者",
    "为3米", "为5米", "考虑管土摩阻力和迎面", "在开", "因是",
}

INVALID_CHARS = ["【", "】", "\n", "\r", "\t"]

# 顶管领域关键词（用于判断是否为领域内知识）
DOMAIN_KEYWORDS = [
    "顶管", "工作井", "接收井", "管节", "中继间", "刀盘", "泥浆",
    "注浆", "顶进", "覆土", "管径", "净距", "穿越", "下穿", "邻近",
    "沉降", "涌水", "涌砂", "监测", "报警", "燃气", "管线", "桥墩",
    "地质", "地层", "地下水", "坡度", "轴线", "纠偏", "管道", "钢管",
    "盾构", "井壁", "导轨", "触变泥浆", "减阻", "出土", "管道安装",
    "土压", "泥水平衡", "管材", "钢筋", "混凝土", "基坑", "支护",
    "渗漏", "位移", "支撑", "开挖", "竖井", "沉井", "钢板桩",
]


# ============================================================
# 基础校验
# ============================================================
def is_valid_entity(entity: str) -> bool:
    if not entity or len(entity.strip()) < 2:
        return False
    for c in INVALID_CHARS:
        if c in entity:
            return False
    if entity in INVALID_ENTITIES:
        return False
    return True


def is_domain_text(text: str) -> bool:
    """判断是否为领域相关文本：含中文则视为领域文本"""
    return bool(re.search(r"[\u4e00-\u9fff]", text))


def clean_entity(entity: str) -> str:
    entity = entity.strip()
    while entity and entity[-1] in "，。、；：！？.。":
        entity = entity[:-1]
    while entity and entity[0] in "，。、；：！？.。":
        entity = entity[1:]
    return entity


# ============================================================
# V2 新增：工程实体白名单判断
# ============================================================
def is_domain_entity(entity: str) -> bool:
    """判断是否为明确工程实体或参数实体"""
    if not entity:
        return False
    for kw in DOMAIN_ENTITY_KEYWORDS:
        if kw in entity:
            return True
    if UNIT_PATTERN.search(entity):
        return True
    return False


# ============================================================
# V2 新增：无效实体黑名单
# ============================================================
def is_invalid_entity(entity: str) -> bool:
    """无效实体黑名单判断"""
    if not entity or len(entity.strip()) < 2:
        return True
    e = entity.strip()
    # 完全命中黑名单
    if e in INVALID_ENTITY_PHRASES:
        return True
    # 开头命中无效前缀且不含工程关键词
    for prefix in INVALID_ENTITY_PREFIXES:
        if e.startswith(prefix) and not is_domain_entity(e):
            return True
    return False


# ============================================================
# V2 新增：实体归一化
# ============================================================
def normalize_entity(entity: str) -> str:
    """实体归一化：删除编号/符号残留/尾部无意义词，按标点截断"""
    if not entity:
        return ""
    e = entity.strip()

    # 1. 删除开头编号
    e = re.sub(r'^[（(]?\s*[①②③④⑤⑥⑦⑧⑨⑩]\s*[）)]?', '', e)
    e = re.sub(r'^\d+[）\)]\s*', '', e)
    e = re.sub(r'^[（(]\d+[）)]\s*', '', e)
    e = re.sub(r'^[a-z]\.\s*', '', e, flags=re.IGNORECASE)
    e = re.sub(r'^\d+\.\s*', '', e)

    # 2. 删除开头残留符号
    e = re.sub(r'^[）、，；：\r\n\s]+', '', e)

    # 3. 按标点截断，保留最像工程实体的一段
    parts = re.split(r'[，。；：、]', e)
    best = parts[0] if parts else e
    for part in parts:
        part = part.strip()
        if not part:
            continue
        if is_domain_entity(part) or UNIT_PATTERN.search(part):
            best = part
            break
        if len(part) > len(best):
            best = part
    e = best.strip()

    # 4. 删除尾部无意义词
    tail_remove = ["时", "后", "前", "过程中", "期间", "后方可", "时应", "并", "且"]
    for suffix in tail_remove:
        if e.endswith(suffix):
            e = e[:len(e) - len(suffix)].strip()

    return e


# ============================================================
# V2 新增：泛动作关系重写过滤
# ============================================================
# tail 含以下关键词之一，才允许保留 "进行" 关系
ACTION_KEYWORDS_FOR_ACTION = {
    "注浆", "补浆", "封堵", "加固", "支护", "开挖", "回填", "降水", "排水",
    "监测", "检测", "验收", "试验", "测量", "纠偏", "置换", "养护", "清理",
    "维修", "调整", "防护", "连接", "吊装",
}

# "采用" 的 tail 需为工法/材料/设备/措施
ADOPTION_KEYWORDS = {
    "旋喷", "高压旋喷", "钢板桩", "钢板", "钢支撑", "混凝土", "钢筋", "泥浆",
    "注浆", "降水", "排水", "支护", "加固", "监测", "检测", "防水", "密封",
    "焊接", "吊装", "运输", "施工工艺", "施工方法", "工法", "措施", "方案",
    "水泥砂浆", "粉煤灰", "聚硫密封膏", "胶粘剂", "橡胶密封",
}

# "设置" 的 tail 需为设施/设备/监测点/防护措施
SETUP_KEYWORDS = {
    "监测点", "观测孔", "防护栏杆", "围挡", "排水设施", "警示标志", "支撑",
    "垫木", "标识", "照明", "消防", "门禁", "监控", "降水井", "潜水泵",
    "排水管", "电缆", "电线", "管道", "阀门", "封堵", "止水圈",
}


def rewrite_generic_relations(triple: Dict) -> Dict:
    """
    对泛动作关系进行二次判断和归一化。
    返回修改后的 triple，若应删除则返回 None。
    """
    label = triple.get("label", "")
    h = (triple.get("em1Text") or "").strip()
    t2 = (triple.get("em2Text") or "").strip()

    # 强关系直接保留
    if label in STRONG_RELATIONS:
        return triple

    if label == "进行":
        # 默认删除，除非 tail 是明确施工动作
        if t2 and any(kw in t2 for kw in ACTION_KEYWORDS_FOR_ACTION) and is_domain_entity(h):
            triple = dict(triple)
            triple["label"] = "施工操作"
            return triple
        return None

    if label == "应":
        if not is_domain_entity(h):
            return None
        triple = dict(triple)
        triple["label"] = "规范要求"
        return triple

    if label == "必须":
        if not is_domain_entity(h):
            return None
        triple = dict(triple)
        triple["label"] = "强制要求"
        return triple

    if label == "不得":
        if not is_domain_entity(h):
            return None
        triple = dict(triple)
        triple["label"] = "禁止"
        return triple

    if label == "采���":
        if is_domain_entity(h) and t2 and any(kw in t2 for kw in ADOPTION_KEYWORDS):
            triple = dict(triple)
            triple["label"] = "采用措施"
            return triple
        return None

    if label == "设置":
        if is_domain_entity(h) and t2 and any(kw in t2 for kw in SETUP_KEYWORDS):
            return triple
        return None

    return triple


# ============================================================
# 核心关系抽取正则规则
# ============================================================
RELATION_PATTERNS = [
    # 空间关系
    (r"([^，。；\s]+?)下穿([^，。；]+?)[。；]", "下穿"),
    (r"([^，。；\s]+?)穿越([^，。；]+?)[。；]", "穿越"),
    (r"([^，。；\s]+?)邻近([^，。；]+?)[。；]", "邻近"),
    (r"([^，。；\s]+?)靠近([^，。；]+?)[。；]", "邻近"),
    # 参数关系
    (r"([^，。；\s]+?)管径为?([^，。；\s]+?)[。；]", "管径"),
    (r"([^，。；\s]+?)覆土[为厚度]?([^，。；\s]+?)[。；]", "覆土厚度"),
    (r"([^，。；\s]+?)埋深为?([^，。；\s]+?)[。；]", "埋深"),
    (r"([^，。；\s]+?)顶进长度为?([^，。；\s]+?)[。；]", "顶进长度"),
    (r"([^，。；\s]+?)水平净距为?([^，。；\s]+?)[。；]", "水平净距"),
    (r"([^，。；\s]+?)竖向净距为?([^，。；\s]+?)[。；]", "竖向净距"),
    (r"([^，。；\s]+?)净距为?([^，。；\s]+?)[。；]", "净距"),
    # 风险关系
    (r"([^，。；\s]+?)存在([^，。；]+?)风险[。；]", "存在风险"),
    (r"([^，。；\s]+?)易发生([^，。；]+?)[。；]", "诱发风险"),
    (r"([^，。；\s]+?)诱发([^，。；]+?)[。；]", "诱发风险"),
    # 监测控制
    (r"([^，。；\s]+?)报警值为?([^，。；\s]+?)[。；]", "报警值"),
    (r"([^，。；\s]+?)控制值为?([^，。；\s]+?)[。；]", "控制值"),
    (r"([^，。；\s]+?)沉降为?([^，。；\s]+?)[。；]", "沉降值"),
    # 措施关系
    (r"([^，。；\s]+?)采用([^，。；]+?)[。；]", "采用"),
    (r"([^，。；\s]+?)设置([^，。；]+?)[。；]", "设置"),
    (r"([^，。；\s]+?)进行([^，。；]+?)[。；]", "进行"),
    (r"([^，。；\s]+?)需要([^，。；]+?)[。；]", "需要"),
    # 约束规范
    (r"([^，。；\s]+?)必须([^，。；]+?)[。；]", "必须"),
    (r"([^，。；\s]+?)严禁([^，。；]+?)[。；]", "严禁"),
    (r"([^，。；\s]+?)不得([^，。；]+?)[。；]", "不得"),
    (r"([^，。；\s]+?)应(?![该])([^，。；]+?)[。；]", "应"),
    # 顶进控制
    (r"([^，。；\s]+?)顶进速度为?([^，。；\s]+?)[。；]", "顶进速度"),
    (r"([^，。；\s]+?)注浆压力为?([^，。；\s]+?)[。；]", "注浆压力"),
    (r"([^，。；\s]+?)注浆量为?([^，。；\s]+?)[。；]", "注浆量"),
    # 井参数
    (r"([^，。；\s]+?)工作井([^，。；]+?)[。；]", "工作井属性"),
    (r"([^，。；\s]+?)接收井([^，。；]+?)[。；]", "接收井属性"),
]


def extract_rule_triples(units: List[Dict]) -> List[Dict]:
    """规则三元组抽取"""
    triples: List[Dict] = []

    for u in units:
        text = u.get("unit_text", "")
        unit_id = u.get("unit_id", "")

        if not text or len(text) < 5:
            continue

        for pattern, relation in RELATION_PATTERNS:
            try:
                for match in re.finditer(pattern, text):
                    groups = match.groups()
                    if len(groups) < 2:
                        continue

                    h = clean_entity(groups[0])
                    t = clean_entity(groups[1]) if len(groups) > 1 else ""

                    if not is_valid_entity(h) or not is_valid_entity(t):
                        continue
                    if len(h) > 50 or len(t) > 100:
                        continue
                    if not is_domain_text(h + t + text):
                        continue

                    triple = {
                        "source_unit_id": unit_id,
                        "sentText": text,
                        "em1Text": h,
                        "em2Text": t,
                        "label": relation,
                        "extraction_method": "Rule",
                        "confidence": 0.85,
                        "source_file": u.get("source_file", ""),
                        "source_project": u.get("source_project", ""),
                        "source_doc_type": u.get("source_doc_type", ""),
                        "unit_type": u.get("unit_type", "BG"),
                        "priority_level": u.get("level", "P4"),
                    }
                    triples.append(triple)
            except re.error:
                continue

    return triples


def deduplicate_triples(triples: List[Dict]) -> List[Dict]:
    """去重"""
    seen: Set[Tuple] = set()
    unique: List[Dict] = []

    for t in triples:
        key = (t.get("em1Text", ""), t.get("em2Text", ""), t.get("label", ""))
        if key not in seen:
            seen.add(key)
            unique.append(t)

    return unique


# ============================================================
# V2 强清洗：保留原始 clean_invalid_triples 逻辑但扩展
# ============================================================
def clean_invalid_triples(triples: List[Dict]) -> Tuple[List[Dict], Dict]:
    """清洗非法三元组（V2 强过滤版）"""
    stats = {
        "total": len(triples),
        "removed_entity_invalid": 0,
        "removed_non_domain": 0,
        "removed_too_long": 0,
        "removed_invalid_phrase": 0,
        "removed_half_sentence": 0,
        "removed_generic_relation": 0,
        "removed_bg_excluded": 0,
        "relation_normalized": 0,
    }

    cleaned: List[Dict] = []

    for t in triples:
        h = (t.get("em1Text") or "").strip()
        t2 = (t.get("em2Text") or "").strip()
        label = t.get("label", "")
        unit_type = t.get("unit_type", "")
        priority = t.get("priority_level", "P4")

        # 1. 基础非法实体
        if not is_valid_entity(h) or not is_valid_entity(t2):
            stats["removed_entity_invalid"] += 1
            continue

        # 2. 无效实体黑名单
        if is_invalid_entity(h) or is_invalid_entity(t2):
            stats["removed_invalid_phrase"] += 1
            continue

        # 3. 超长实体
        if len(h) > 50 or len(t2) > 100:
            stats["removed_too_long"] += 1
            continue

        # 4. 至少一端为工程实体
        if not (is_domain_entity(h) or is_domain_entity(t2)):
            stats["removed_non_domain"] += 1
            continue

        # 5. 半句/未截断结构
        half_markers = ["时应", "后方可", "应根据", "必须在", "为了", "如遇", "当发现", "对…进行", "对其进行"]
        combined = h + t2
        if any(m in combined for m in half_markers):
            stats["removed_half_sentence"] += 1
            continue

        # 6. 泛动作关系重写过滤
        if label in {"进行", "应", "必须", "不得", "采用", "设置"}:
            rewritten = rewrite_generic_relations(t)
            if rewritten is None:
                stats["removed_generic_relation"] += 1
                continue
            if rewritten.get("label") != label:
                stats["relation_normalized"] += 1
            t = rewritten

        # 7. BG 来源限制：仅强关系保留
        if unit_type == "BG" and (t.get("label") or label) not in STRONG_RELATIONS:
            stats["removed_bg_excluded"] += 1
            continue

        cleaned.append(t)

    stats["final_count"] = len(cleaned)
    return cleaned, stats


# ============================================================
# 原有接口
# ============================================================
def run_rule_extraction(output_root: Path) -> int:
    """规则三元组抽取入口"""
    processed_dir = output_root / "processed_data"
    priority_dir = output_root / "priority_results"
    triples_dir = output_root / "triples"
    triples_dir.mkdir(parents=True, exist_ok=True)

    # 优先使用带优先级的知识单元
    priority_path = priority_dir / "pipejacking_priority_units.jsonl"
    if priority_path.exists():
        print("  使用优先级知识单元抽取 ...")
        units = []
        with open(priority_path, "r", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    units.append(json.loads(line))
    else:
        print("  使用普通知识单元抽取 ...")
        units_path = processed_dir / "batch_knowledge_units_with_source.jsonl"
        if not units_path.exists():
            print("  [WARN] 未找到知识单元")
            return 0
        units = []
        with open(units_path, "r", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    units.append(json.loads(line))

    print(f"  加载知识单元: {len(units)} 条")

    raw_triples = extract_rule_triples(units)
    print(f"  规则抽取: {len(raw_triples)} 条")

    unique_triples = deduplicate_triples(raw_triples)
    print(f"  去重后: {len(unique_triples)} 条")

    cleaned_triples, clean_stats = clean_invalid_triples(unique_triples)
    print(f"  清洗后: {clean_stats['final_count']} 条")
    print(f"    - 非法实体: {clean_stats['removed_entity_invalid']}")
    print(f"    - 无效短语: {clean_stats['removed_invalid_phrase']}")
    print(f"    - 非领域: {clean_stats['removed_non_domain']}")
    print(f"    - 超长: {clean_stats['removed_too_long']}")
    print(f"    - 半句: {clean_stats['removed_half_sentence']}")
    print(f"    - 泛动作: {clean_stats['removed_generic_relation']}")
    print(f"    - BG 排除: {clean_stats['removed_bg_excluded']}")
    print(f"    - 关系归一: {clean_stats['relation_normalized']}")

    # 保存
    rule_jsonl = triples_dir / "rule_triples.jsonl"
    with open(rule_jsonl, "w", encoding="utf-8") as f:
        for t in cleaned_triples:
            f.write(json.dumps(t, ensure_ascii=False) + "\n")
    print(f"  规则三元组: {rule_jsonl}")

    # 关系统计
    rel_stats: Dict[str, int] = {}
    for t in cleaned_triples:
        r = t.get("label", "Unknown")
        rel_stats[r] = rel_stats.get(r, 0) + 1

    print("\n  关系类型 Top10:")
    for r, cnt in sorted(rel_stats.items(), key=lambda x: -x[1])[:10]:
        print(f"    {r}: {cnt}")

    # 保存 CSV
    csv_path = triples_dir / "rule_triples.csv"
    try:
        import csv as csv_mod
        with open(csv_path, "w", encoding="utf-8-sig", newline="") as f:
            if cleaned_triples:
                writer = csv_mod.DictWriter(f, fieldnames=list(cleaned_triples[0].keys()))
                writer.writeheader()
                writer.writerows(cleaned_triples)
        print(f"  CSV 导出: {csv_path}")
    except Exception:
        pass

    return len(cleaned_triples)


def merge_and_clean(output_root: Path) -> Dict:
    """合并 A27 图谱 + 规则抽取，去重并清洗（V2 强过滤版）"""
    triples_dir = output_root / "triples"
    graph_dir = output_root / "graph_results"

    all_triples: List[Dict] = []

    # 1. 加入规则抽取结果
    rule_path = triples_dir / "rule_triples.jsonl"
    if rule_path.exists():
        with open(rule_path, "r", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    t = json.loads(line)
                    t["source"] = "Rule"
                    all_triples.append(t)

    # 2. 加入 A27 图谱结果（如有）
    a27_paths = list(graph_dir.glob("iteration_v*/test_result_refine.json"))
    if not a27_paths:
        a27_paths = list(graph_dir.glob("*.jsonl"))

    for a27_path in a27_paths:
        try:
            with open(a27_path, "r", encoding="utf-8") as f:
                for line in f:
                    if not line.strip():
                        continue
                    item = json.loads(line)
                    for rel in item.get("relationMentions", []):
                        t = {
                            "em1Text": rel.get("em1Text", ""),
                            "em2Text": rel.get("em2Text", ""),
                            "label": rel.get("label", ""),
                            "sentText": item.get("sentText", ""),
                            "source": "A27",
                            "extraction_method": "UIE",
                        }
                        all_triples.append(t)
        except Exception:
            pass

    print(f"  合并总量: {len(all_triples)} 条")

    # 去重
    seen: Set[Tuple] = set()
    unique: List[Dict] = []
    for t in all_triples:
        key = (t.get("em1Text", ""), t.get("em2Text", ""), t.get("label", ""))
        if key not in seen:
            seen.add(key)
            unique.append(t)

    print(f"  去重后: {len(unique)} 条")

    # V2 强清洗
    cleaned, clean_stats = clean_invalid_triples(unique)

    # 按优先级分组保存
    by_priority: Dict[str, List[Dict]] = {"P1": [], "P2": [], "P3": [], "P4": []}
    for t in cleaned:
        lvl = t.get("priority_level", "P4")
        by_priority.get(lvl, by_priority["P4"]).append(t)

    merged_jsonl = triples_dir / "merged_triples.jsonl"
    with open(merged_jsonl, "w", encoding="utf-8") as f:
        for t in cleaned:
            f.write(json.dumps(t, ensure_ascii=False) + "\n")
    print(f"  合并三元组: {merged_jsonl}")

    print("\n  优先级分布:")
    for lvl, tris in by_priority.items():
        print(f"    {lvl}: {len(tris)} 条")

    return {"total": len(cleaned), "by_priority": {k: len(v) for k, v in by_priority.items()}}
