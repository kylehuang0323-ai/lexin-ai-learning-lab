# 本地执行型 Agent 操作手册（Qwen + Ollama）

> 目标：在你的 Mac 上搭建一个“能执行操作”的本地 Agent：
> - 支持实时对话（流式输出）
> - 支持本地工具调用（读文件 / 写文件 / 跑命令）
> - 支持任务驱动执行（Agent Loop）
> - 默认带安全闸门（白名单 + 显式确认）

---

## 0) 你会得到什么

完成后你将有一个本地服务（`http://127.0.0.1:8000`），可执行以下能力：

1. `POST /chat/stream`：实时对话
2. `POST /ops/read_file`：读文件
3. `POST /ops/write_file`：写文件（需 `confirm=true`）
4. `POST /ops/run_shell`：执行白名单命令（需 `confirm=true`）
5. `POST /agent/execute`：根据任务自动规划并调用工具

---

## 1) 新机器先准备仓库

```bash
cd ~
git clone https://github.com/kylehuang0323-ai/lexin-ai-learning-lab.git
cd lexin-ai-learning-lab
```

如果你已 clone，直接：

```bash
cd ~/lexin-ai-learning-lab
```

---

## 2) 安装运行环境（一次即可）

```bash
# 安装模型服务
brew install ollama
brew services start ollama

# 拉取模型（Qwen 路线）
ollama pull qwen2.5:7b
ollama pull qwen2.5:14b
ollama pull qwen2.5-coder:14b

# Python 依赖
python3 -m venv .venv
source .venv/bin/activate
pip install -r 05-agent/starter/requirements.txt
```

确认模型就绪：

```bash
ollama list
```

---

## 3) 启动 Agent 服务

```bash
source .venv/bin/activate
uvicorn main:app --app-dir 05-agent/starter --host 127.0.0.1 --port 8000 --reload
```

新开一个终端页，验证：

```bash
curl http://127.0.0.1:8000/health
curl http://127.0.0.1:8000/config
```

预期：返回 `status: ok`，并看到当前 `workdir` 与白名单命令前缀。

---

## 4) 第一步：先验证实时对话（流式）

```bash
curl -N -X POST http://127.0.0.1:8000/chat/stream \
  -H "Content-Type: application/json" \
  -d '{"prompt":"请用3条给出今天的工作计划"}'
```

你会看到逐段 `chunk` 返回，最后 `[DONE]`。

---

## 5) 第二步：验证工具能力（像助手执行动作）

### 5.1 读文件（安全，直接可用）

```bash
curl -s -X POST http://127.0.0.1:8000/ops/read_file \
  -H "Content-Type: application/json" \
  -d '{"path":"README.md","max_chars":1200}'
```

### 5.2 写文件（必须确认）

```bash
curl -s -X POST http://127.0.0.1:8000/ops/write_file \
  -H "Content-Type: application/json" \
  -d '{"path":"04-eval/agent-note.txt","content":"first local ops agent write test\n","overwrite":true,"confirm":true}'
```

### 5.3 跑命令（必须确认，且命令要在白名单）

```bash
curl -s -X POST http://127.0.0.1:8000/ops/run_shell \
  -H "Content-Type: application/json" \
  -d '{"command":"git status","timeout_sec":30,"allow_write":false,"confirm":true}'
```

---

## 6) 第三步：跑“自动执行任务”

> 这是最接近“像我一样执行”的入口：`/agent/execute`

### 6.1 只读任务（默认最安全）

```bash
curl -s -X POST http://127.0.0.1:8000/agent/execute \
  -H "Content-Type: application/json" \
  -d '{
    "task":"读取 README.md 并用3条总结当前仓库训练路线",
    "max_steps":6,
    "allow_write":false,
    "allow_shell":false
  }'
```

### 6.2 允许写入的任务

```bash
curl -s -X POST http://127.0.0.1:8000/agent/execute \
  -H "Content-Type: application/json" \
  -d '{
    "task":"基于 README.md 生成 04-eval/today-plan.md，包含3条今日训练任务",
    "max_steps":8,
    "allow_write":true,
    "allow_shell":false
  }'
```

### 6.3 允许命令执行的任务

```bash
curl -s -X POST http://127.0.0.1:8000/agent/execute \
  -H "Content-Type: application/json" \
  -d '{
    "task":"检查当前仓库 git 状态并总结需要提交的变更",
    "max_steps":8,
    "allow_write":false,
    "allow_shell":true
  }'
```

---

## 7) 安全策略（建议保持默认）

- 默认 `allow_write=false`、`allow_shell=false`
- 高风险动作一律需要显式开启
- 命令执行受白名单限制（禁止 `sudo`、`rm`、重定向、管道等）
- 文件读写限制在仓库工作目录内（防止越权）

---

## 8) 每日训练流程（你可以照着打卡）

1. 启动服务并跑 `health`
2. 用 `/chat/stream` 做一次任务拆解
3. 用 `/agent/execute` 跑 1 个只读任务 + 1 个写入任务
4. 记录：耗时、成功率、是否需要人工干预
5. 提交改动到 GitHub

---

## 9) 常见问题

### Q1: `cd ~/lexin-ai-learning-lab` 不存在
先 clone：

```bash
cd ~
git clone https://github.com/kylehuang0323-ai/lexin-ai-learning-lab.git
```

### Q2: `Failed to connect localhost:11434`

```bash
brew services start ollama
```

### Q3: `/ops/run_shell` 返回 blocked
说明命令不在白名单或包含风险符号。先改为只读命令（如 `git status`、`ollama list`）验证。

### Q4: `/agent/execute` 步骤耗尽
增大 `max_steps`（例如 8~10），或把任务拆小后再跑。
