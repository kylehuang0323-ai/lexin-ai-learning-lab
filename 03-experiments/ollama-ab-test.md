# Ollama 模型 A/B 测试说明

## 目标

在相同问题集下，对比多个模型的速度与质量，选择默认模型路由。

## 推荐对比组合

- `phi4-mini`
- `glm4`
- `deepseek-coder-v2`
- `deepseek-r1:14b`

## 运行步骤

1. 确保 Ollama 服务已启动：

```bash
brew services start ollama
```

2. 拉取模型：

```bash
ollama pull phi4-mini
ollama pull glm4
ollama pull deepseek-coder-v2
ollama pull deepseek-r1:14b
```

3. 执行脚本：

```bash
python3 03-experiments/benchmark_ollama.py \
  --models phi4-mini glm4 deepseek-coder-v2 deepseek-r1:14b \
  --runs 3
```

4. 将结果填入：`04-eval/baseline-template.csv`

## 质量评分建议（1-5）

- 5：结构清晰、可直接执行
- 4：基本可用，少量补充
- 3：部分可用，存在遗漏
- 2：偏题或步骤不完整
- 1：不可用
