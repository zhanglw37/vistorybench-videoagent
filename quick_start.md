# Quick Start: 评测你的视频 (Mac CPU版本)

## 当前状态

✅ **已完成**:
1. 视频文件已组织到正确的目录结构
2. 配置文件已更新为CPU模式

📍 **视频位置**:
```
data/outputs/vimax_camel/nanobanana/en/20251130_022715/shots/01/
```
已有17个视频文件 (shot_00.mp4 到 shot_16.mp4)

## 快速运行 (三种方式)

### 方式1: 自动化脚本 (推荐)

```bash
cd /Users/livia/vscode-proj/NLP-Video_Agent-Project/vistorybench
./run_evaluation.sh
```

这个脚本会自动:
- 创建/激活conda环境
- 安装依赖
- 提取视频首帧
- 运行评测

### 方式2: 手动步骤

```bash
cd /Users/livia/vscode-proj/NLP-Video_Agent-Project/vistorybench

# 1. 激活环境 (如果还没有创建，先创建)
conda create -n vistorybench python=3.11
conda activate vistorybench

# 2. 安装依赖
pip install torch==2.2.1 torchvision==0.17.1 torchaudio==2.2.1
pip install -r requirements.txt

# 3. 提取首帧
python extract_first_frames.py

# 4. 运行评测 - 美学质量
python bench_run.py \
  --method vimax_camel \
  --mode nanobanana \
  --language en \
  --timestamp 20251130_022715 \
  --metrics aesthetic

# 5. 运行评测 - 多样性
python bench_run.py \
  --method vimax_camel \
  --mode nanobanana \
  --language en \
  --timestamp 20251130_022715 \
  --metrics diversity
```

### 方式3: 使用vistorybench内置工具提取首帧

如果上面的脚本不work，可以用vistorybench自带的工具:

```bash
cd /Users/livia/vscode-proj/NLP-Video_Agent-Project/vistorybench

# 提取视频首帧
python vistorybench/data_process/outputs_read/video2image.py \
  --output_path data/outputs/vimax_camel/nanobanana/en/20251130_022715 \
  --method_name vimax_camel
```

## 可以运行的指标 (Mac CPU)

### ✅ 可以运行 (不需要参考图片):

1. **aesthetic** - 美学质量评分
   - 评估生成图像的视觉美感
   - CPU上运行较快

2. **diversity** - 多样性评分 (Inception Score)
   - 评估生成图像的多样性
   - CPU上可能较慢

### ⚠️ 可能有问题的指标:

3. **csd_self** - 自身风格一致性
   - 需要CSD预训练权重
   - 需要下载权重: `data/pretrain/csd/csd_vit-large.pth`

4. **prompt_align** - 提示词对齐
   - 需要GPT API
   - 需要创建 `.env` 文件并设置 `API_KEY`

### ❌ 需要参考图片的指标 (暂不可用):

- **cids** - 角色身份一致性 (需要数据集中的参考图片)

## 查看结果

评测完成后，结果保存在:
```
data/bench_results/vimax_camel/nanobanana/en/20251130_022715/
```

查看汇总结果:
```bash
cat data/bench_results/vimax_camel/nanobanana/en/20251130_022715/summary.json
```

查看详细结果:
```bash
# 美学评分
cat data/bench_results/vimax_camel/nanobanana/en/20251130_022715/aesthetic/aesthetic_results.json

# 多样性评分
cat data/bench_results/vimax_camel/nanobanana/en/20251130_022715/diversity/diversity_results.json
```

## 故障排除

### 问题1: opencv-python 安装失败
```bash
# 尝试单独安装
pip install opencv-python==4.9.0.80
```

### 问题2: 内存不足
```bash
# 一次只运行一个指标
python bench_run.py --method vimax_camel --mode nanobanana --language en --timestamp 20251130_022715 --metrics aesthetic
```

### 问题3: Torch CPU版本问题
```bash
# 确保安装CPU版本
pip uninstall torch torchvision torchaudio
pip install torch==2.2.1 torchvision==0.17.1 torchaudio==2.2.1
```

## 下一步 (可选)

如果你想运行 **prompt_align** 评测:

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
