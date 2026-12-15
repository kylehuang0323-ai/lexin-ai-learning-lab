# 第一次操作流程（Mac mini + Ollama）

> 目标：你第一次进入这个仓库时，按本文档可在 **30~60 分钟**内完成一轮本地模型 A/B 测试，并产出可追踪结果。

---

## 0) 你会得到什么

完成后你将拥有：

1. 本机可运行的 3 个 Qwen 本地模型
2. 一次标准化 benchmark 输出
3. 一份可复用的评测记录（CSV）
4. 一次完整 Git 提交（可在其他机器查看）

---

## 0.5) 新机器先准备仓库（关键）

> 如果你在新 Mac 上执行 `cd ~/lexin-ai-learning-lab` 报 `no such file or directory`，通常是仓库还没 clone 或路径不在家目录。

先执行：

```bash
cd ~
ls | grep lexin-ai-learning-lab
```

- 如果没有输出（未 clone）：

```bash
git clone https://github.com/kylehuang0323-ai/lexin-ai-learning-lab.git
cd lexin-ai-learning-lab
```

- 如果有输出但无法进入，查真实路径：

```bash
find ~ -type d -name "lexin-ai-learning-lab" 2>/dev/null | head -n 5
```

最后确认你在仓库根目录：

```bash
pwd
ls
```

---

## 1) 前置检查（2 分钟）

在 macOS 终端执行：

```bash
uname -m
sw_vers -productVersion
which brew
python3 --version
```

预期：
- `uname -m` 显示 `arm64`
- `which brew` 有路径（例如 `/opt/homebrew/bin/brew`）
- `python3` 可用

如果 `brew` 不可用，先执行：

```bash
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
echo 'eval "$(/opt/homebrew/bin/brew shellenv)"' >> ~/.zprofile
eval "$(/opt/homebrew/bin/brew shellenv)"
```

---

## 2) 启动 Ollama（5 分钟）

```bash
brew install ollama
brew services start ollama
ollama --version
```

检查服务：

```bash
curl http://localhost:11434/api/tags
```

预期：返回 JSON（即使模型列表为空也正常）。

---

## 3) 拉取模型（10~30 分钟，取决于网络）

```bash
ollama pull qwen2.5:7b
ollama pull qwen2.5:14b
ollama pull qwen2.5-coder:14b
```

查看是否已下载：

```bash
ollama list
```

---

## 4) 跑一次交互测试（3 分钟）

```bash
ollama run qwen2.5:14b
```

输入：

```text
【省token模式】结论先行；最多5条；每条不超过20字；不要背景解释；输出中文。
请给出“如何降低LLM token消耗”的实操建议。
```

退出：`/bye`

---

## 5) 跑标准 benchmark（5~15 分钟）

在仓库根目录执行：

```bash
python3 03-experiments/benchmark_ollama.py \
  --models qwen2.5:7b qwen2.5:14b qwen2.5-coder:14b \
  --runs 3
```

预期：输出每次运行耗时，并打印一个汇总表（平均耗时/字符数）。

---

## 6) 填写评测结果（5 分钟）

打开：`04-eval/baseline-template.csv`

按模型填写：
- `latency_sec`：可填平均耗时
- `quality_score_1_to_5`：主观质量分（见下）
- `notes`：优缺点（例如“快但偏短”、“质量高但慢”）

### 质量评分建议（1-5）
- 5：结构清晰、可直接执行
- 4：基本可用，少量补充
- 3：部分可用，存在遗漏
- 2：偏题或步骤不完整
- 1：不可用

---

## 7) 提交到 GitHub（3 分钟）

```bash
git add .
git commit -m "feat: first benchmark on mac mini"
git push origin main
```

推送后可在以下地址查看：
- 仓库：<https://github.com/kylehuang0323-ai/lexin-ai-learning-lab>
- 页面：<https://kylehuang0323-ai.github.io/lexin-ai-learning-lab/>

---

## 8) 常见问题（快速定位）

### Q0: `cd ~/lexin-ai-learning-lab` 提示 `no such file or directory`
先回家目录检查：
```bash
cd ~
ls | grep lexin-ai-learning-lab
```
没有结果就先 clone：
```bash
git clone https://github.com/kylehuang0323-ai/lexin-ai-learning-lab.git
cd lexin-ai-learning-lab
```

### Q1: `command not found: brew`
先完成第 1 节的 Homebrew 安装与 `shellenv` 配置。

### Q2: `Failed to connect to localhost:11434`
执行：
```bash
brew services start ollama
```
再重试。

### Q3: 模型拉取很慢
优先切网络/VPN；先拉 `qwen2.5:7b` + `qwen2.5:14b` 也能先开始测试。

### Q4: `python3` 不存在
安装 Xcode Command Line Tools：
```bash
xcode-select --install
```

---

## 9) 第二轮优化建议（可选）

- 将 `--runs 3` 升到 `--runs 5`
- 替换 prompt 为你的真实工作任务
- 固定默认路由：`qwen2.5:7b -> qwen2.5:14b -> qwen2.5-coder:14b`
- 进入实时 Agent 训练：`05-agent/README.md`
