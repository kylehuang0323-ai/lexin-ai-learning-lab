#!/usr/bin/env python3
import argparse
import json
import time
import urllib.request

DEFAULT_PROMPT = "请用不超过5条，给出如何降低LLM token消耗的实操建议。"


def call_ollama(model: str, prompt: str) -> dict:
    url = "http://localhost:11434/api/generate"
    payload = {
        "model": model,
        "prompt": prompt,
        "stream": False,
        "options": {
            "temperature": 0.2
        }
    }
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})

    start = time.perf_counter()
    with urllib.request.urlopen(req, timeout=300) as resp:
        body = resp.read().decode("utf-8")
    elapsed = time.perf_counter() - start

    result = json.loads(body)
    answer = result.get("response", "")
    return {
        "elapsed": elapsed,
        "chars": len(answer),
        "answer": answer,
    }


def main():
    parser = argparse.ArgumentParser(description="Benchmark local Ollama models")
    parser.add_argument("--models", nargs="+", required=True, help="Model names")
    parser.add_argument("--runs", type=int, default=3, help="Runs per model")
    parser.add_argument("--prompt", default=DEFAULT_PROMPT, help="Prompt text")
    args = parser.parse_args()

    print("# Ollama Benchmark Result")
    print(f"Prompt: {args.prompt}")
    print("")
    print("| Model | Runs | Avg Latency(s) | Min(s) | Max(s) | Avg Chars |")
    print("|---|---:|---:|---:|---:|---:|")

    for model in args.models:
        latencies = []
        chars = []
        for i in range(args.runs):
            try:
                res = call_ollama(model, args.prompt)
                latencies.append(res["elapsed"])
                chars.append(res["chars"])
                print(f"- [{model}] run {i+1}/{args.runs}: {res['elapsed']:.2f}s, {res['chars']} chars")
            except Exception as e:
                print(f"- [{model}] run {i+1}/{args.runs} failed: {e}")

        if latencies:
            avg = sum(latencies) / len(latencies)
            avg_chars = sum(chars) / len(chars)
            print(f"| {model} | {len(latencies)} | {avg:.2f} | {min(latencies):.2f} | {max(latencies):.2f} | {avg_chars:.0f} |")
        else:
            print(f"| {model} | 0 | - | - | - | - |")


if __name__ == "__main__":
    main()
