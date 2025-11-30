# ViStoryBench 评测完整流程 (Mac CPU版本)

本指南从环境安装到运行评测的完整流程,适用于Mac系统且无CUDA支持。

---

## 📋 现状总结

✅ **已完成**:
1. ✓ 视频已组织好 (17个shot视频在正确位置)
2. ✓ 配置文件已设置为CPU模式 (`config.yaml`)

⚠️ **需要完成**:
1. 安装Python依赖包
2. 提取视频首帧
3. 运行评测

---

## 🛠️ 第一步: 安装环境和依赖

### 方式A: 使用Conda (强烈推荐)

```bash
# 1. 进入vistorybench目录
cd /Users/livia/vscode-proj/NLP-Video_Agent-Project/vistorybench

# 2. 初始化 git submodules (重要！必须先执行)
git submodule update --init --recursive

# 3. 创建conda环境
conda create -n vistorybench python=3.11 -y

# 4. 激活环境
conda activate vistorybench

# 5. 安装PyTorch (CPU版本 for Mac)
pip install torch==2.2.1 torchvision==0.17.1 torchaudio==2.2.1

# 6. 安装其他依赖
pip install -r requirements.txt

# 7. 验证安装
python check_setup.py
```

### 方式B: 使用现有Python环境

```bash
cd /Users/livia/vscode-proj/NLP-Video_Agent-Project/vistorybench

# 初始化 git submodules
git submodule update --init --recursive

pip install torch==2.2.1 torchvision==0.17.1 torchaudio==2.2.1
pip install -r requirements.txt

python check_setup.py
```

### 安装太慢？使用国内镜像

```bash
pip install torch==2.2.1 torchvision==0.17.1 torchaudio==2.2.1
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

---

## 📂 第二步: 组织视频数据

### 当前视频位置

✅ **已完成！** 你的视频已经被自动组织到:
```
data/outputs/vimax_camel/nanobanana/en/20251130_022715/shots/01/
├── shot_00.mp4
├── shot_01.mp4
├── ...
└── shot_16.mp4
```

共17个视频文件。

### 如果需要重新组织

如果你有新的视频需要评测，运行:
```bash
python organize_outputs.py
```

---

## 🖼️ 第三步: 提取视频首帧

ViStoryBench需要从视频中提取首帧图片进行评测。

```bash
# 确保在vistorybench目录
cd /Users/livia/vscode-proj/NLP-Video_Agent-Project/vistorybench

# 确保在正确的环境 (如果使用conda)
conda activate vistorybench

# 提取首帧 (注意：在 vistorybench 环境中使用 python 而不是 python3)
python extract_first_frames.py
```

这会在同一目录下创建 `shot_XX.png` 文件。

---

## 🚀 第四步: 运行评测

### 四个指标说明

根据你的需求 (Mac CPU + 无参考图片), 各指标情况如下:

| 指标 | 是否可用 | 说明 |
|------|---------|------|
| **aesthetic** | ✅ 推荐 | 美学质量评分，CPU运行快 |
| **diversity** | ✅ 可用 | 多样性/Inception Score，CPU较慢但可用 |
| **csd_self** | ⚠️ 需配置 | 自身风格一致性，需下载预训练权重 |
| **prompt_align2** | ⚠️ 需配置 | 提示词对齐，需OpenAI API密钥 |

### 快速开始: 运行aesthetic和diversity

```bash
cd /Users/livia/vscode-proj/NLP-Video_Agent-Project/vistorybench

# 确保环境已激活
conda activate vistorybench

# 运行美学质量评测 (最快)
python bench_run.py \
  --method vimax_camel \
  --mode nanobanana \
  --language en \
  --timestamp 20251130_022715 \
  --metrics aesthetic

# 运行多样性评测
python bench_run.py \
  --method vimax_camel \
  --mode nanobanana \
  --language en \
  --timestamp 20251130_022715 \
  --metrics diversity
```

### 同时运行多个指标

```bash
python bench_run.py \
  --method vimax_camel \
  --mode nanobanana \
  --language en \
  --timestamp 20251130_022715 \
  --metrics aesthetic diversity
```

### 使用自动化脚本 (一键运行)

```bash
./run_evaluation.sh
```

这个脚本会自动完成环境检查、首帧提取和评测运行。

---

## 📊 第五步: 查看结果

评测完成后，结果保存在:
```
data/bench_results/vimax_camel/nanobanana/en/20251130_022715/
```

### 查看汇总结果

```bash
cat data/bench_results/vimax_camel/nanobanana/en/20251130_022715/summary.json
```

### 查看详细结果

```bash
# 美学评分详情
cat data/bench_results/vimax_camel/nanobanana/en/20251130_022715/aesthetic/aesthetic_results.json

# 多样性评分详情
cat data/bench_results/vimax_camel/nanobanana/en/20251130_022715/diversity/diversity_results.json
```

---

## 🔧 进阶配置 (可选)

### 配置CSD评测 (csd_self)

1. 下载CSD预训练权重:
```bash
mkdir -p data/pretrain/csd
# 从 https://drive.google.com/file/d/1SETgjkj6oUIbjgwxgtXw2I2t4quRzG-3/view 下载
# 保存为 data/pretrain/csd/csd_vit-large.pth
```

2. 运行评测:
```bash
python bench_run.py \
  --method vimax_camel \
  --mode nanobanana \
  --language en \
  --timestamp 20251130_022715 \
  --metrics csd
```

### 配置Prompt Align评测 (prompt_align2)

1. 创建 `.env` 文件:
```bash
cd /Users/livia/vscode-proj/NLP-Video_Agent-Project/vistorybench

cat > .env << EOF
API_KEY="你的OpenAI-API-Key"
BASE_URL="https://api.openai.com/v1"
MODEL_ID="gpt-4"
EOF
```

2. 运行评测:
```bash
python bench_run.py \
  --method vimax_camel \
  --mode nanobanana \
  --language en \
  --timestamp 20251130_022715 \
  --metrics prompt_align
```

---

## ❓ 常见问题

### Q1: `ModuleNotFoundError` 错误

**解决方案:**
```bash
# 确保在正确的环境中
conda activate vistorybench

# 重新安装依赖
pip install -r requirements.txt
```

### Q2: OpenCV安装失败

**解决方案:**
```bash
pip install numpy==1.24.4
pip install opencv-python==4.9.0.80
```

### Q3: 评测运行太慢

**解决方案:**
- 一次只运行一个指标
- 先运行 `aesthetic` (最快)
- 关闭其他应用程序释放内存

### Q4: 如何评测新的视频?

**解决方案:**
1. 将新视频放入 `.working_dir/script2video_Camel/` 下新的时间戳目录
2. 修改 `organize_outputs.py` 中的 `timestamp` 变量
3. 运行 `python3 organize_outputs.py`
4. 继续第三步和第四步

---

## 📌 最简单的开始方式

如果只想快速看到结果:

```bash
# 1. 安装环境 (只需执行一次)
cd /Users/livia/vscode-proj/NLP-Video_Agent-Project/vistorybench
git submodule update --init --recursive  # 初始化子模块
conda create -n vistorybench python=3.11 -y
conda activate vistorybench
pip install torch==2.2.1 torchvision==0.17.1 torchaudio==2.2.1
pip install -r requirements.txt

# 2. 提取首帧
python extract_first_frames.py

# 3. 运行最快的aesthetic评测
python bench_run.py \
  --method vimax_camel \
  --mode nanobanana \
  --language en \
  --timestamp 20251130_022715 \
  --metrics aesthetic

# 4. 查看结果
cat data/bench_results/vimax_camel/nanobanana/en/20251130_022715/summary.json
```

---

## 📁 完整目录结构

```
vistorybench/
├── config.yaml                 # ✓ 已配置为CPU
├── requirements.txt
├── organize_outputs.py         # 组织视频数据
├── extract_first_frames.py     # 提取首帧
├── run_evaluation.sh          # 自动化评测脚本
├── check_setup.py             # 环境检查工具
├── SETUP_GUIDE.md             # 本文档
│
├── data/
│   ├── outputs/               # 生成的视频输出
│   │   └── vimax_camel/
│   │       └── nanobanana/
│   │           └── en/
│   │               └── 20251130_022715/
│   │                   └── shots/
│   │                       └── 01/
│   │                           ├── shot_00.mp4  # ✓ 已组织
│   │                           ├── shot_00.png  # 待提取
│   │                           └── ...
│   │
│   ├── bench_results/         # 评测结果
│   │   └── vimax_camel/
│   │       └── nanobanana/
│   │           └── en/
│   │               └── 20251130_022715/
│   │                   ├── summary.json
│   │                   ├── aesthetic/
│   │                   └── diversity/
│   │
│   └── pretrain/              # 预训练权重 (可选)
│       └── csd/
│
└── vistorybench/              # 核心代码
    ├── bench_run.py
    └── ...
```
