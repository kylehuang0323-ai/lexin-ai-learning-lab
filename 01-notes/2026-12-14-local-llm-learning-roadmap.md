# 本地实时 Agent 学习路线图（v2）

日期：2026-12-15

## 学习目标

1. 在本机稳定跑通 Qwen 本地模型（7b / 14b / coder）
2. 建立可执行的模型路由策略（对话、上下文、操作分层）
3. 搭建一个可实时响应的本地 Agent（流式输出 + 基础安全护栏）
4. 通过评测数据持续迭代，而不是靠体感选型

## 机器基线

- 设备：Mac mini M4 Pro / 64GB / 2TB
- 推理框架：Ollama
- 主模型：`qwen2.5:14b`
- 快速模型：`qwen2.5:7b`
- 操作模型：`qwen2.5-coder:14b`

## 训练阶段

### Phase A：模型基线（1~2 天）
- 拉取 3 个 Qwen 模型
- 完成 `03-experiments/ollama-ab-test.md`
- 记录首轮 benchmark 与主观质量分

### Phase B：路由固化（1 天）
- 应用 `02-prompts/qwen-routing.md`
- 跑 `03-experiments/qwen-eval-checklist.md`
- 确定默认升级规则（7b -> 14b -> coder）

### Phase C：实时 Agent（2~3 天）
- 按 `05-agent/README.md` 启动 starter
- 验证流式对话（SSE）
- 加入命令白名单 + dry-run 策略

### Phase D：工作流化（持续）
- 增加文件监听或定时任务入口
- 对真实工作任务做回归评测
- 每周复盘并更新路由与提示词

## 每周复盘模板

- 本周默认模型：
- 升级触发条件是否需要调整：
- 可执行率（%）：
- 平均响应时延（秒）：
- 误操作/风险事件：
- 下周优化点：
