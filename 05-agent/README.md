# 本地实时 Agent 训练手册（Qwen + Ollama）

> 目标：在本机部署一个可实时响应（流式输出）的 Agent，并逐步用于真实任务训练。

## 1) 能力边界（首版）

- 支持：实时对话、上下文总结、操作步骤生成
- 暂不做：自动执行高风险系统命令
- 安全默认：先建议，再执行；关键命令先 dry-run

## 2) 技术栈（最小化）

- 模型服务：Ollama
- 模型：`qwen2.5:7b`、`qwen2.5:14b`、`qwen2.5-coder:14b`
- Agent 服务：FastAPI + SSE 流式输出
- 路由策略：关键词 + 失败升级（7b -> 14b -> coder）

## 3) 安装步骤

```bash
# 1) 本地模型
brew install ollama
brew services start ollama
ollama pull qwen2.5:7b
ollama pull qwen2.5:14b
ollama pull qwen2.5-coder:14b

# 2) Python 依赖（建议在虚拟环境）
python3 -m venv .venv
source .venv/bin/activate
pip install -r 05-agent/starter/requirements.txt
```

## 4) 启动方式

```bash
uvicorn main:app --app-dir 05-agent/starter --host 127.0.0.1 --port 8000 --reload
```

健康检查：

```bash
curl http://127.0.0.1:8000/health
```

## 5) 实时调用（SSE）

```bash
curl -N -X POST http://127.0.0.1:8000/chat/stream \
  -H "Content-Type: application/json" \
  -d '{"prompt":"请用3条给出今天的工作计划"}'
```

## 6) 路由规则（与训练目标一致）

- 短问答/轻任务：`qwen2.5:7b`
- 通用多轮：`qwen2.5:14b`
- 操作/代码：`qwen2.5-coder:14b`

当出现“答非所问/命令错误”时，自动升级模型。

## 7) 训练检查清单

- [ ] 首次启动成功（health=ok）
- [ ] SSE 实时输出正常
- [ ] 三类任务（对话/上下文/操作）均可完成
- [ ] 出现错误时能自动升级模型
- [ ] 每日记录一次延迟与可执行率

## 8) 下一步

- 接入任务日志与会话持久化
- 加入命令白名单
- 将评测题集接入自动回归
