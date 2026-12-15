# Lexin AI Learning Lab

这是我的本地 AI 学习练习仓库，目标是：

> 在普通机器（以 Mac mini M4 Pro 为例）上，把轻量模型跑到“速度、质量、成本”平衡最优。

---

## 1) 仓库结构

- `01-notes/`：学习笔记与路线图
- `02-prompts/`：高复用提示词模板（含省 token 模式）
- `03-experiments/`：实验脚本与 A/B 测试说明
- `04-eval/`：评测模板与结果记录
- `docs/`：GitHub Pages 页面

---

## 2) 第一次操作（推荐先看）

- 首次完整流程（30~60 分钟）：
  - [`03-experiments/ollama-ab-test.md`](03-experiments/ollama-ab-test.md)
- 一键概览：安装 → 拉模型 → 跑 benchmark → 填 CSV → 提交 GitHub

快速命令版（Qwen 路由）：

```bash
# 1. 安装并启动 Ollama
brew install ollama
brew services start ollama

# 2. 拉取推荐模型（Qwen）
ollama pull qwen2.5:7b
ollama pull qwen2.5:14b
ollama pull qwen2.5-coder:14b

# 3. 执行 benchmark（可先沿用现有脚本）
python3 03-experiments/benchmark_ollama.py \
  --models qwen2.5:7b qwen2.5:14b qwen2.5-coder:14b \
  --runs 3
```
---

## 3) 推荐模型池（Qwen）

- 低延迟任务：`qwen2.5:7b`
- 通用主力：`qwen2.5:14b`
- 操作/代码任务：`qwen2.5-coder:14b`
- 复杂问题兜底（可选）：`qwen2.5:32b`

路由说明：[`02-prompts/qwen-routing.md`](02-prompts/qwen-routing.md)
评测清单：[`03-experiments/qwen-eval-checklist.md`](03-experiments/qwen-eval-checklist.md)

---

## 4) A/B 评测方法

使用同一批问题对比多个模型，记录：

- 首字时间（可选）
- 总耗时（秒）
- 主观质量（1-5）
- 输出长度（字符）

模板见：`04-eval/baseline-template.csv`

---

## 5) GitHub Pages

- 目标地址：`https://kylehuang0323-ai.github.io/lexin-ai-learning-lab/`
- 部署方式：推送到 `main` 后自动触发 GitHub Actions 发布 `docs/`

> 如果页面首次未生效：到 GitHub 仓库 `Settings -> Pages`，把 Source 设为 **GitHub Actions**。

---

## 6) 本周计划（建议）

- Day 1：跑通模型 + 记录基线
- Day 2：做 4 模型 A/B
- Day 3：整理省 token 提示词
- Day 4：接入 RAG 最小原型
- Day 5：复盘并固定默认模型路由
