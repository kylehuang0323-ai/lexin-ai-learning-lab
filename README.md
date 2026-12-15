# Lexin AI Learning Lab

这是我的本地 AI 学习练习仓库，目标是：

> 在普通机器（以 Mac mini M4 Pro 为例）上，使用 Qwen 本地模型逐步训练出一个可实时工作的本地 Agent（兼顾速度、质量、成本与可执行性）。

---

## 1) 仓库结构

- `01-notes/`：学习笔记与路线图
- `02-prompts/`：高复用提示词模板（含省 token 模式）
- `03-experiments/`：实验脚本与 A/B 测试说明
- `04-eval/`：评测模板与结果记录
- `05-agent/`：本地实时 Agent 训练与 starter
- `docs/`：GitHub Pages 页面

---

## 2) 第一次操作（推荐先看）

- 首次完整流程（30~60 分钟）：
  - [`03-experiments/ollama-ab-test.md`](03-experiments/ollama-ab-test.md)
- 一键概览：安装 → 拉模型 → 跑 benchmark → 填 CSV → 提交 GitHub

快速命令版（Qwen 路由）：

```bash
# 0. 新机器先拉仓库（如果你还没 clone）
cd ~
git clone https://github.com/kylehuang0323-ai/lexin-ai-learning-lab.git
cd lexin-ai-learning-lab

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

## 4) 训练路径（按“本地实时 Agent”思路）

执行型 Agent 的可跟做流程（推荐直接照着跑）：[`05-agent/README.md`](05-agent/README.md)

### Phase A：模型基线（1~2 天）
- 跑通 `qwen2.5:7b / 14b / coder:14b`
- 用同一批任务做 A/B
- 记录耗时、质量、可执行率

### Phase B：路由固化（1 天）
- 固定默认路由：`7b -> 14b -> coder`
- 固定系统提示词与省 token 前缀
- 固定升级触发条件（答非所问/命令错误）

### Phase C：实时 Agent（2~3 天）
- 启动本地 FastAPI + SSE/WebSocket 服务
- 接入 Ollama 流式输出
- 加入安全护栏（白名单 + dry-run）

### Phase D：工作流化（持续）
- 接入文件监听/定时任务
- 引入评测回归集
- 每周复盘并更新默认路由

参考：[`05-agent/README.md`](05-agent/README.md)

---

## 5) A/B 评测方法

使用同一批问题对比多个模型，记录：

- 首字时间（可选）
- 总耗时（秒）
- 主观质量（1-5）
- 输出长度（字符）
- 可执行率（步骤是否可直接执行）

模板见：`04-eval/baseline-template.csv`

---

## 6) GitHub Pages

- 目标地址：`https://kylehuang0323-ai.github.io/lexin-ai-learning-lab/`
- 部署方式：推送到 `main` 后自动触发 GitHub Actions 发布 `docs/`

> 如果页面首次未生效：到 GitHub 仓库 `Settings -> Pages`，把 Source 设为 **GitHub Actions**。

---

## 7) 本周计划（建议）

- Day 1：跑通 Qwen 模型 + 记录基线
- Day 2：完成 Qwen A/B 与路由定档
- Day 3：搭建本地实时 Agent starter
- Day 4：加入安全护栏与执行日志
- Day 5：复盘并形成下周迭代清单
