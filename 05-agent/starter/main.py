from __future__ import annotations

import asyncio
import json
import os
import re
from pathlib import Path
from typing import Any, AsyncIterator

import httpx
from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

app = FastAPI(title="Local Ops Agent Starter")
OLLAMA_CHAT_URL = "http://127.0.0.1:11434/api/chat"
WORKDIR = Path(os.getenv("AGENT_WORKDIR", os.getcwd())).resolve()
MAX_OUTPUT_CHARS = 6000

READ_ONLY_COMMAND_PREFIXES = (
    "pwd",
    "ls",
    "find ",
    "grep ",
    "cat ",
    "head ",
    "tail ",
    "wc ",
    "python3 --version",
    "pip --version",
    "git status",
    "git diff",
    "git log",
    "ollama list",
    "ollama ps",
    "ollama show ",
    "uname -a",
    "sw_vers",
)

WRITE_COMMAND_PREFIXES = (
    "git add ",
    "git commit ",
    "git push",
)

BLOCKED_TOKENS = (
    "sudo ",
    " rm ",
    "rm -",
    "mv ",
    "cp ",
    "chmod ",
    "chown ",
    "shutdown",
    "reboot",
    "diskutil erase",
    "mkfs",
    "dd ",
    "kill ",
    ";",
    "&&",
    "|",
    ">",
    "<",
)

OP_KEYWORDS = (
    "脚本",
    "代码",
    "命令",
    "shell",
    "python",
    "自动化",
    "bash",
    "terminal",
)


class ChatRequest(BaseModel):
    prompt: str


class ReadFileRequest(BaseModel):
    path: str
    max_chars: int = Field(default=3000, ge=200, le=20000)


class WriteFileRequest(BaseModel):
    path: str
    content: str
    overwrite: bool = True
    confirm: bool = False


class ShellRequest(BaseModel):
    command: str
    timeout_sec: int = Field(default=30, ge=1, le=180)
    allow_write: bool = False
    confirm: bool = False


class AgentTaskRequest(BaseModel):
    task: str
    max_steps: int = Field(default=6, ge=1, le=12)
    allow_write: bool = False
    allow_shell: bool = False


def truncate_text(text: str, limit: int = MAX_OUTPUT_CHARS) -> str:
    if len(text) <= limit:
        return text
    return text[:limit] + "\n...[truncated]"


def route_model(prompt: str) -> str:
    text = prompt.lower()
    if any(k in text for k in OP_KEYWORDS):
        return "qwen2.5-coder:14b"
    if len(prompt) < 120:
        return "qwen2.5:7b"
    return "qwen2.5:14b"


def route_agent_model(task: str) -> str:
    text = task.lower()
    if any(k in text for k in OP_KEYWORDS):
        return "qwen2.5-coder:14b"
    return "qwen2.5:14b"


def resolve_path(user_path: str) -> Path:
    if not user_path.strip():
        raise ValueError("path 不能为空")
    raw = Path(user_path.strip())
    candidate = raw if raw.is_absolute() else (WORKDIR / raw)
    resolved = candidate.resolve()
    if resolved != WORKDIR and WORKDIR not in resolved.parents:
        raise ValueError("路径越界：仅允许工作目录内文件")
    return resolved


def command_allowed(command: str, allow_write: bool) -> tuple[bool, str]:
    clean = " ".join(command.strip().split())
    if not clean:
        return False, "命令不能为空"

    low = f" {clean.lower()} "
    for token in BLOCKED_TOKENS:
        if token in low:
            return False, f"命令包含风险符号/关键字: {token.strip()}"

    lower = clean.lower()
    if any(lower.startswith(p) for p in READ_ONLY_COMMAND_PREFIXES):
        return True, "read-only"

    if any(lower.startswith(p) for p in WRITE_COMMAND_PREFIXES):
        if allow_write:
            return True, "write-allowed"
        return False, "该命令属于写操作，需要 allow_write=true"

    return False, "命令不在白名单"


def tool_read_file(path: str, max_chars: int) -> dict[str, Any]:
    try:
        p = resolve_path(path)
        if not p.exists():
            return {"ok": False, "error": "文件不存在", "path": str(p)}
        if p.is_dir():
            return {"ok": False, "error": "目标是目录，不是文件", "path": str(p)}
        text = p.read_text(encoding="utf-8", errors="replace")
        rel = str(p.relative_to(WORKDIR))
        return {
            "ok": True,
            "path": rel,
            "content": truncate_text(text, max_chars),
            "truncated": len(text) > max_chars,
        }
    except Exception as exc:
        return {"ok": False, "error": str(exc)}


def tool_write_file(path: str, content: str, overwrite: bool) -> dict[str, Any]:
    try:
        p = resolve_path(path)
        if p.exists() and not overwrite:
            return {"ok": False, "error": "文件已存在且 overwrite=false", "path": str(p)}
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content, encoding="utf-8")
        rel = str(p.relative_to(WORKDIR))
        return {"ok": True, "path": rel, "bytes": len(content.encode("utf-8"))}
    except Exception as exc:
        return {"ok": False, "error": str(exc)}


async def tool_run_shell(command: str, timeout_sec: int, allow_write: bool) -> dict[str, Any]:
    allowed, reason = command_allowed(command, allow_write=allow_write)
    if not allowed:
        return {"ok": False, "error": f"blocked: {reason}"}

    proc = await asyncio.create_subprocess_exec(
        "bash",
        "-lc",
        command,
        cwd=str(WORKDIR),
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
    )

    try:
        stdout_b, stderr_b = await asyncio.wait_for(proc.communicate(), timeout=timeout_sec)
    except TimeoutError:
        proc.kill()
        await proc.communicate()
        return {"ok": False, "error": f"timeout after {timeout_sec}s"}

    stdout = stdout_b.decode("utf-8", errors="replace")
    stderr = stderr_b.decode("utf-8", errors="replace")

    return {
        "ok": proc.returncode == 0,
        "returncode": proc.returncode,
        "stdout": truncate_text(stdout),
        "stderr": truncate_text(stderr),
    }


async def ollama_chat_once(model: str, messages: list[dict[str, str]]) -> str:
    payload = {"model": model, "stream": False, "messages": messages}
    async with httpx.AsyncClient(timeout=120.0) as client:
        resp = await client.post(OLLAMA_CHAT_URL, json=payload)
        resp.raise_for_status()
        data = resp.json()
        return data.get("message", {}).get("content", "")


def parse_json_action(text: str) -> dict[str, Any] | None:
    cleaned = text.strip()
    if cleaned.startswith("```"):
        cleaned = re.sub(r"^```(?:json)?", "", cleaned, flags=re.IGNORECASE).strip()
        cleaned = re.sub(r"```$", "", cleaned).strip()

    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        pass

    match = re.search(r"\{.*\}", cleaned, re.S)
    if not match:
        return None

    try:
        return json.loads(match.group(0))
    except json.JSONDecodeError:
        return None


def summarize_tool_result(result: dict[str, Any], limit: int = 1800) -> str:
    raw = json.dumps(result, ensure_ascii=False)
    return truncate_text(raw, limit)


@app.get("/health")
async def health() -> dict[str, Any]:
    return {"status": "ok", "workdir": str(WORKDIR)}


@app.get("/config")
async def config() -> dict[str, Any]:
    return {
        "workdir": str(WORKDIR),
        "read_only_prefixes": list(READ_ONLY_COMMAND_PREFIXES),
        "write_prefixes": list(WRITE_COMMAND_PREFIXES),
    }


@app.post("/chat/stream")
async def chat_stream(req: ChatRequest) -> StreamingResponse:
    model = route_model(req.prompt)

    payload = {
        "model": model,
        "stream": True,
        "messages": [
            {
                "role": "system",
                "content": "你是企业本地AI助手。结论先行，最多5条，不确定项标注需确认。",
            },
            {"role": "user", "content": req.prompt},
        ],
    }

    async def event_generator() -> AsyncIterator[str]:
        yield f"data: {json.dumps({'model': model}, ensure_ascii=False)}\\n\\n"
        async with httpx.AsyncClient(timeout=120.0) as client:
            async with client.stream("POST", OLLAMA_CHAT_URL, json=payload) as resp:
                resp.raise_for_status()
                async for line in resp.aiter_lines():
                    if not line:
                        continue
                    try:
                        data = json.loads(line)
                    except json.JSONDecodeError:
                        continue
                    chunk = data.get("message", {}).get("content", "")
                    if chunk:
                        yield f"data: {json.dumps({'chunk': chunk}, ensure_ascii=False)}\\n\\n"
                    if data.get("done", False):
                        break
        yield "data: [DONE]\\n\\n"

    return StreamingResponse(event_generator(), media_type="text/event-stream")


@app.post("/ops/read_file")
async def ops_read_file(req: ReadFileRequest) -> dict[str, Any]:
    return tool_read_file(req.path, req.max_chars)


@app.post("/ops/write_file")
async def ops_write_file(req: WriteFileRequest) -> dict[str, Any]:
    if not req.confirm:
        raise HTTPException(status_code=400, detail="写操作需要 confirm=true")
    return tool_write_file(req.path, req.content, req.overwrite)


@app.post("/ops/run_shell")
async def ops_run_shell(req: ShellRequest) -> dict[str, Any]:
    if not req.confirm:
        raise HTTPException(status_code=400, detail="命令执行需要 confirm=true")
    return await tool_run_shell(req.command, req.timeout_sec, allow_write=req.allow_write)


@app.post("/agent/execute")
async def agent_execute(req: AgentTaskRequest) -> dict[str, Any]:
    model = route_agent_model(req.task)
    tool_trace: list[dict[str, Any]] = []

    system_prompt = (
        "你是本地执行型Agent。你每一步必须只输出JSON，不要输出解释。"
        "可用动作: "
        "1) final: {\"action\":\"final\",\"final\":\"...\"}; "
        "2) read_file: {\"action\":\"read_file\",\"path\":\"README.md\",\"max_chars\":2000}; "
        "3) write_file: {\"action\":\"write_file\",\"path\":\"04-eval/x.md\",\"content\":\"...\",\"overwrite\":true}; "
        "4) run_shell: {\"action\":\"run_shell\",\"command\":\"git status\",\"timeout_sec\":30}. "
        "规则: 最多执行一个动作后等待工具结果，再决定下一步。"
    )

    messages: list[dict[str, str]] = [
        {"role": "system", "content": system_prompt},
        {
            "role": "user",
            "content": (
                f"任务: {req.task}\n"
                f"限制: allow_write={req.allow_write}, allow_shell={req.allow_shell}.\n"
                "请输出第一步JSON动作。"
            ),
        },
    ]

    for step in range(1, req.max_steps + 1):
        raw = await ollama_chat_once(model=model, messages=messages)
        action = parse_json_action(raw)

        if not action:
            observation = {"ok": False, "error": "模型输出无法解析为JSON", "raw": truncate_text(raw, 800)}
            tool_trace.append({"step": step, "action": "parse_error", "result": observation})
            messages.append({"role": "assistant", "content": raw})
            messages.append(
                {
                    "role": "user",
                    "content": (
                        "你的输出不是有效JSON。请严格按格式仅输出JSON。"
                        "可用动作: final/read_file/write_file/run_shell"
                    ),
                }
            )
            continue

        action_name = str(action.get("action", "")).strip()

        if action_name == "final":
            final_text = str(action.get("final", "")).strip()
            return {
                "status": "completed",
                "model": model,
                "final": final_text,
                "steps_used": step,
                "trace": tool_trace,
            }

        result: dict[str, Any]

        if action_name == "read_file":
            path = str(action.get("path", ""))
            max_chars = int(action.get("max_chars", 2500))
            max_chars = max(200, min(max_chars, 20000))
            result = tool_read_file(path, max_chars)

        elif action_name == "write_file":
            if not req.allow_write:
                result = {"ok": False, "error": "write_file 被策略禁止，请设置 allow_write=true"}
            else:
                result = tool_write_file(
                    path=str(action.get("path", "")),
                    content=str(action.get("content", "")),
                    overwrite=bool(action.get("overwrite", True)),
                )

        elif action_name == "run_shell":
            if not req.allow_shell:
                result = {"ok": False, "error": "run_shell 被策略禁止，请设置 allow_shell=true"}
            else:
                timeout_sec = int(action.get("timeout_sec", 30))
                timeout_sec = max(1, min(timeout_sec, 180))
                result = await tool_run_shell(
                    command=str(action.get("command", "")),
                    timeout_sec=timeout_sec,
                    allow_write=req.allow_write,
                )

        else:
            result = {"ok": False, "error": f"未知动作: {action_name}"}

        tool_trace.append({"step": step, "action": action, "result": result})

        messages.append({"role": "assistant", "content": json.dumps(action, ensure_ascii=False)})
        messages.append(
            {
                "role": "user",
                "content": (
                    "TOOL_RESULT:\n"
                    + summarize_tool_result(result)
                    + "\n若任务已完成，请输出 final；否则输出下一步 JSON 动作。"
                ),
            }
        )

    return {
        "status": "max_steps_reached",
        "model": model,
        "final": "达到最大步数，任务未完成。请增大 max_steps 或拆分任务。",
        "steps_used": req.max_steps,
        "trace": tool_trace,
    }
