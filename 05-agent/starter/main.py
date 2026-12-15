from __future__ import annotations

import json
from typing import AsyncIterator

import httpx
from fastapi import FastAPI
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

app = FastAPI(title="Local Realtime Agent Starter")
OLLAMA_URL = "http://127.0.0.1:11434/api/chat"


class ChatRequest(BaseModel):
    prompt: str


def route_model(prompt: str) -> str:
    text = prompt.lower()
    op_keywords = ["脚本", "代码", "命令", "shell", "python", "自动化"]
    if any(k in text for k in op_keywords):
        return "qwen2.5-coder:14b"
    if len(prompt) < 120:
        return "qwen2.5:7b"
    return "qwen2.5:14b"


@app.get("/health")
async def health() -> dict:
    return {"status": "ok"}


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
        async with httpx.AsyncClient(timeout=90.0) as client:
            async with client.stream("POST", OLLAMA_URL, json=payload) as resp:
                resp.raise_for_status()
                async for line in resp.aiter_lines():
                    if not line:
                        continue
                    try:
                        data = json.loads(line)
                    except json.JSONDecodeError:
                        continue
                    chunk = data.get("message", {}).get("content", "")
                    done = data.get("done", False)
                    if chunk:
                        yield f"data: {json.dumps({'chunk': chunk}, ensure_ascii=False)}\\n\\n"
                    if done:
                        break
        yield "data: [DONE]\\n\\n"

    return StreamingResponse(event_generator(), media_type="text/event-stream")
