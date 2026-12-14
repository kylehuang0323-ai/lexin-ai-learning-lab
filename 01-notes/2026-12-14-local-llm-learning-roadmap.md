# 本地轻量模型学习路线图（v1）

日期：2026-12-14

## 学习目标

1. 在本机稳定跑通小/中模型
2. 为真实工作任务建立模型路由策略
3. 用评测数据决定默认模型，而不是靠体感

## 机器基线

- 设备：Mac mini M4 Pro / 64GB / 2TB
- 推理框架：Ollama（后续可对比 MLX）

## 模型分层（非 Qwen2.5）

- 快速层：`phi4-mini`
- 主力层：`glm4`
- 代码层：`deepseek-coder-v2`
- 兜底层：`deepseek-r1:14b`

## 一周执行计划

### Day 1
- 跑通 4 个模型
- 完成首次问答对比

### Day 2
- 用 `03-experiments/benchmark_ollama.py` 做 A/B
- 填写 `04-eval/baseline-template.csv`

### Day 3
- 优化提示词（限制输出长度、固定格式）
- 比较 token 与耗时变化

### Day 4
- 加入最小 RAG（可先用 10 篇文档）

### Day 5
- 固化默认路由策略
- 写本周复盘

## 复盘模板

- 本周最稳模型：
- 最快模型：
- 最省 token 策略：
- 下周优化点：
