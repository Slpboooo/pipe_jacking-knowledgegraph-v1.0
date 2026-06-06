# KnowledgeGraph-v5.0 - 知识图谱构建系统

基于原始文本的知识图谱构建系统，支持实体抽取、关系抽取、图谱补全和智能问答。

## 功能特性

- **知识图谱构建** - 从原始文本自动抽取实体和关系
- **全量实体归一** - 实体标准化和消歧
- **图谱补全** - 使用 SPN4RE 模型迭代扩展知识图谱
- **智能问答** - 基于知识图谱的对话系统
- **图谱可视化** - 交互式知识图谱展示

## 系统架构

```
原始文本 → 数据预处理 → 种子图谱构建 → 图谱迭代补全 → 最终图谱
                                       ↓
                              Flask API 服务
                                       ↓
                              Vue 3 前端界面
```

## 快速开始

### 环境要求

- Python 3.8+
- PyTorch 1.10+
- PaddlePaddle 2.4+
- CUDA 11.6+ (GPU版本)
- Node.js 16+

### 1. 安装依赖

```bash
# 创建虚拟环境
conda create -n kg python=3.8.16
conda activate kg

# 安装 PyTorch
pip install torch==1.12.0+cu116 torchvision==0.13.0+cu116 -f https://download.pytorch.org/whl/torch_stable.html

# 安装 PaddlePaddle
pip install paddlepaddle-gpu==2.4.2.post116 -f https://www.paddlepaddle.org.cn/whl/linux/mkl/avx/stable.html

# 安装其他依赖
pip install -r requirements.txt
```

### 2. 配置环境

```bash
cp .env.example .env
# 编辑 .env 文件
```

主要配置项：

```bash
# 使用微调模型 (true/false)
USE_FINETUNED_MODEL=false

# 微调模型路径 (如果使用微调模型)
FINETUNED_MODEL_PATH=/path/to/your/finetuned/model

# Paddle 缓存目录
PADDLE_HOME=D:/paddlenlp_cache

# ChatGLM 模型
CHATGLM_MODEL_PATH=THUDM/chatglm-6b
```

### 3. 准备数据

将原始文本数据放入 `data/raw_data/raw_data.txt`

### 4. 构建知识图谱

```bash
# 运行知识图谱构建流程
python main.py --project my_project --gpu 0

# 从检查点恢复
python main.py --project my_project --resume checkpoint_path --gpu 0
```

### 5. 启动服务

```bash
# 后端服务
cd server
python main.py

# 前端界面
cd chat-kg
npm install
npm run dev
```

## 项目结构

```
KnowledgeGraph-v5.0/
├── main.py                 # 主入口 - 知识图谱构建
├── config/                  # 配置管理
│   └── settings.py
├── modules/                 # 核心模块
│   ├── knowledge_graph_builder.py   # 图谱构建器
│   ├── model_trainer.py            # SPN4RE 训练器
│   ├── prepare/                     # 数据预处理
│   ├── SPN4RE/                     # 关系抽取模型
│   ├── Uie-finetune/               # UIE 微调
│   └── utils/                      # 工具函数
├── server/                  # Flask 后端
│   ├── app/                 # Flask 应用
│   │   ├── utils/          # 工具模块
│   │   └── views/          # API 视图
│   └── main.py
├── chat-kg/                # Vue 3 前端
├── data/                    # 数据目录
│   ├── raw_data/           # 原始文本
│   └── schema/             # 关系 Schema
└── release/
    └── v1.0/              # V5.0 验证数据
```

## 配置说明

| 变量名 | 默认值 | 说明 |
|--------|--------|------|
| USE_FINETUNED_MODEL | false | 是否使用微调模型 |
| FINETUNED_MODEL_PATH | - | 微调模型路径 |
| PADDLE_HOME | D:/paddlenlp_cache | Paddle 缓存目录 |
| CHATGLM_MODEL_PATH | THUDM/chatglm-6b | ChatGLM 模型 |
| BERT_MODEL_NAME | bert-base-chinese | BERT 模型 |
| MAX_ITERATION | 10 | 最大迭代次数 |
| EXTEND_RATIO_THRESHOLD | 0.01 | 扩展率阈值 |

## 命令行参数

```bash
python main.py [OPTIONS]

Options:
  --project TEXT    项目名称 (default: project_v1)
  --resume TEXT     从检查点恢复
  --gpu TEXT        GPU ID (default: 0)
```

## API 接口

| 端点 | 方法 | 描述 |
|------|------|------|
| /chat | POST | 对话请求 |
| /graph | GET | 获取知识图谱 |
| /entity/\<name\> | GET | 查询实体 |

## License

MIT License
