import re
from zhconv import convert

# 打开并删除文本中的特殊字符
def clean_to_sentence(file_path):
    with open(file_path, 'r', encoding='utf-8') as f_in:
        lines = f_in.readlines()
    # 逐行处理，去除空行，每行作为一个独立样本
    clean_lines = []
    for line in lines:
        line = line.strip()
        if not line:
            continue
        # 保留中文、英文、数字、字母、标点符号，将繁体转换为简体
        pattern = re.compile('[^\u4e00-\u9fa5a-zA-Z0-9，。？！、''；：《》【】（）：\-/""\t]')
        clean_line = pattern.sub('', line)
        clean_line = convert(clean_line, 'zh-cn')
        if clean_line:
            clean_lines.append(clean_line)
    return clean_lines

# 直接返回每行作为独立句子，不再合并
def add_sentences(sentences, max_line_length=480):
    return sentences

# 将文本按照句子分割 - 修复：每行作为独立样本，不再合并多行
def process_text(input_file, max_line_length):
    sentences = clean_to_sentence(input_file)
    formatted_output = add_sentences(sentences, max_line_length)
    return formatted_output
