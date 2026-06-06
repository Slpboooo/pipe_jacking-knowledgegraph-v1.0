# -*- coding: utf-8 -*-
"""
Filter module for knowledge graph data validation.

Validates extracted triples against BERT tokenization to ensure
entities are properly tokenizable and within sentence bounds.
"""
from typing import Any, Dict, List, Set

from transformers import AutoTokenizer

from modules.utils.logger import logger

# 非法实体列表：单字、虚词、半句
INVALID_ENTITIES: Set[str] = {
    # 单字
    "为", "因", "涌", "顶", "桩", "钟", "穿", "压", "水", "采", "口", "重", "。",
    "的", "在", "了", "和", "与", "或", "是", "中", "于", "对", "等", "及", "从",
    "被", "把", "给", "向", "用", "以", "因", "而", "但", "却", "又", "再",
    # 明显半句
    "在开", "因是", "为3米", "考虑管土摩阻力和迎面", "顶进设",
}

# 非法模式：实体中包含这些字符
INVALID_PATTERNS: List[str] = [
    "【", "】", "P1", "P2", "P3", "P4", "\n", "\r"
]

# 需要过滤的泛关系类型
BROAD_RELATIONS: Set[str] = {
    "监测环境对象",  # 太宽泛，容易乱连
}


def auto_filter(
    items: List[Dict[str, Any]],
    model_name_or_path: str
) -> List[Dict[str, Any]]:
    """
    Filter invalid triples based on BERT tokenization and strong rules.

    Removes triples where:
    - Entity tokens are empty after tokenization
    - Entity tokens exceed 15 tokens
    - Entity tokens don't appear in tokenized sentence
    - Entity length < 2
    - Entity contains newlines
    - Entity contains 【、】、P1、P2、P3、P4
    - Entity is a single character or function word
    - Entity is a partial clause
    - Relation is a broad/generic type
    - Duplicate triples

    Args:
        items: List of knowledge graph items with relationMentions.
        model_name_or_path: BERT model name or path for tokenization.

    Returns:
        Filtered items with invalid relations removed.
    """
    tokenizer = AutoTokenizer.from_pretrained(model_name_or_path)

    # 统计信息
    stats = {
        "total_relations": 0,
        "filtered_by_length": 0,
        "filtered_by_newline": 0,
        "filtered_by_pattern": 0,
        "filtered_by_invalid_word": 0,
        "filtered_by_broad_relation": 0,
        "filtered_by_duplicates": 0,
        "filtered_by_not_in_sentence": 0,
        "filtered_by_token_length": 0,
        "final_count": 0,
    }
    
    seen_triples: Set[str] = set()  # 用于去重

    for example in items:
        sent_tokens = tokenizer.tokenize(example["sentText"])

        relations: List[Dict[str, Any]] = []
        for relation in example["relationMentions"]:
            stats["total_relations"] += 1
            em1 = relation.get("em1Text", "")
            em2 = relation.get("em2Text", "")
            label = relation.get("label", "")
            
            # 构建三元组标识用于去重
            triple_key = f"{em1}|{em2}|{label}"
            
            # 规则1: 实体长度小于2
            if len(em1) < 2 or len(em2) < 2:
                stats["filtered_by_length"] += 1
                continue
            
            # 规则2: 实体包含换行符
            if "\n" in em1 or "\n" in em2 or "\r" in em1 or "\r" in em2:
                stats["filtered_by_newline"] += 1
                continue
            
            # 规则3: 实体包含非法字符
            for pattern in INVALID_PATTERNS:
                if pattern in em1 or pattern in em2:
                    stats["filtered_by_pattern"] += 1
                    continue
            
            # 规则4: 实体是单字或虚词
            if em1 in INVALID_ENTITIES or em2 in INVALID_ENTITIES:
                stats["filtered_by_invalid_word"] += 1
                continue
            
            # 规则5: 实体是明显半句（检查尾部截断）
            for invalid in INVALID_ENTITIES:
                if em1.endswith(invalid) or em2.endswith(invalid):
                    stats["filtered_by_invalid_word"] += 1
                    continue
            
            # 规则6: 关系类型是泛关系
            if label in BROAD_RELATIONS:
                stats["filtered_by_broad_relation"] += 1
                continue
            
            # 规则7: 去重
            if triple_key in seen_triples:
                stats["filtered_by_duplicates"] += 1
                continue
            seen_triples.add(triple_key)
            
            # BERT tokenization 验证
            sub_tokens = tokenizer.tokenize(em1)
            obj_tokens = tokenizer.tokenize(em2)
            
            if len(sub_tokens) == 0 or len(obj_tokens) == 0:
                stats["filtered_by_token_length"] += 1
                continue
            
            if len(sub_tokens) > 15 or len(obj_tokens) > 15:
                stats["filtered_by_token_length"] += 1
                continue
            
            # 检查实体是否在句子中
            sub_start = _find_token_position(sent_tokens, sub_tokens)
            if sub_start == -1:
                logger.debug(f"Subject not in sentence: {em1}")
                stats["filtered_by_not_in_sentence"] += 1
                continue
            
            obj_start = _find_token_position(sent_tokens, obj_tokens)
            if obj_start == -1:
                logger.debug(f"Object not in sentence: {em2}")
                stats["filtered_by_not_in_sentence"] += 1
                continue
            
            relations.append({
                "em1Text": em1,
                "em2Text": em2,
                "label": label,
                "em1Start": sub_start,
                "em1End": sub_start + len(sub_tokens) - 1,
                "em2Start": obj_start,
                "em2End": obj_start + len(obj_tokens) - 1
            })
            stats["final_count"] += 1

        example["relationMentions"] = relations
    
    # 输出统计信息
    total_filtered = stats["total_relations"] - stats["final_count"]
    filter_ratio = (total_filtered / stats["total_relations"] * 100) if stats["total_relations"] > 0 else 0
    
    logger.info(f"过滤统计:")
    logger.info(f"  原始三元组数: {stats['total_relations']}")
    logger.info(f"  过滤后三元组数: {stats['final_count']}")
    logger.info(f"  删除数量: {total_filtered} ({filter_ratio:.1f}%)")
    logger.info(f"  - 实体长度<2: {stats['filtered_by_length']}")
    logger.info(f"  - 含换行符: {stats['filtered_by_newline']}")
    logger.info(f"  - 含非法字符: {stats['filtered_by_pattern']}")
    logger.info(f"  - 单字/虚词/半句: {stats['filtered_by_invalid_word']}")
    logger.info(f"  - 泛关系: {stats['filtered_by_broad_relation']}")
    logger.info(f"  - 重复三元组: {stats['filtered_by_duplicates']}")
    logger.info(f"  - 不在句子中: {stats['filtered_by_not_in_sentence']}")
    logger.info(f"  - token长度异常: {stats['filtered_by_token_length']}")

    return items


def _find_token_position(
    sentence_tokens: List[str],
    entity_tokens: List[str]
) -> int:
    """
    Find the starting position of entity tokens within sentence tokens.

    Args:
        sentence_tokens: Tokenized sentence.
        entity_tokens: Tokenized entity to find.

    Returns:
        Starting index if found, -1 otherwise.
    """
    for i in range(len(sentence_tokens) - len(entity_tokens) + 1):
        if sentence_tokens[i:i + len(entity_tokens)] == entity_tokens:
            return i
    return -1


def strong_filter_triples(triples: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Apply strong filtering rules to a list of triples.
    
    This function is used for post-processing triples before output.
    
    Args:
        triples: List of triples with em1Text, em2Text, label.
        
    Returns:
        Filtered triples.
    """
    stats = {
        "total": len(triples),
        "filtered_by_length": 0,
        "filtered_by_newline": 0,
        "filtered_by_pattern": 0,
        "filtered_by_invalid_word": 0,
        "filtered_by_broad_relation": 0,
        "filtered_by_duplicates": 0,
    }
    
    seen_triples: Set[str] = set()
    filtered: List[Dict[str, Any]] = []
    
    for triple in triples:
        em1 = triple.get("em1Text", "")
        em2 = triple.get("em2Text", "")
        label = triple.get("label", triple.get("relation", ""))
        
        triple_key = f"{em1}|{em2}|{label}"
        
        # 规则1: 实体长度小于2
        if len(em1) < 2 or len(em2) < 2:
            stats["filtered_by_length"] += 1
            continue
        
        # 规则2: 实体包含换行符
        if "\n" in em1 or "\n" in em2:
            stats["filtered_by_newline"] += 1
            continue
        
        # 规则3: 实体包含非法字符
        skip = False
        for pattern in INVALID_PATTERNS:
            if pattern in em1 or pattern in em2:
                stats["filtered_by_pattern"] += 1
                skip = True
                break
        if skip:
            continue
        
        # 规则4: 实体是单字或虚词
        if em1 in INVALID_ENTITIES or em2 in INVALID_ENTITIES:
            stats["filtered_by_invalid_word"] += 1
            continue
        
        # 规则5: 关系类型是泛关系
        if label in BROAD_RELATIONS:
            stats["filtered_by_broad_relation"] += 1
            continue
        
        # 规则6: 去重
        if triple_key in seen_triples:
            stats["filtered_by_duplicates"] += 1
            continue
        seen_triples.add(triple_key)
        
        filtered.append(triple)
    
    # 输出统计
    final_count = len(filtered)
    total_filtered = stats["total"] - final_count
    filter_ratio = (total_filtered / stats["total"] * 100) if stats["total"] > 0 else 0
    
    print(f"\n强过滤统计:")
    print(f"  原始三元组数: {stats['total']}")
    print(f"  过滤后三元组数: {final_count}")
    print(f"  删除数量: {total_filtered} ({filter_ratio:.1f}%)")
    print(f"  - 实体长度<2: {stats['filtered_by_length']}")
    print(f"  - 含换行符: {stats['filtered_by_newline']}")
    print(f"  - 含非法字符: {stats['filtered_by_pattern']}")
    print(f"  - 单字/虚词/半句: {stats['filtered_by_invalid_word']}")
    print(f"  - 泛关系: {stats['filtered_by_broad_relation']}")
    print(f"  - 重复三元组: {stats['filtered_by_duplicates']}")
    
    return filtered
