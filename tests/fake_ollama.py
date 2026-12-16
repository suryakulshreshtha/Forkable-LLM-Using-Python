"""A small stand-in for the Ollama server, used only by the tests.

It speaks enough of the HTTP API for the real 'ollama', 'openai' and
'langchain-ollama' libraries to talk to it. Its answers are scripted.

✅ It proves the code sends the right requests and handles the replies.
❌ It says nothing about how good a real model's answers are.
"""
from __future__ import annotations

import hashlib
import json
import math
import re
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

STAMP = "2026-01-01T00:00:00Z"
STOPWORDS = set("a an and are be by can do does for how in is it of on or the to what when".split())
DIMENSIONS = 256


def embed(text: str) -> list[float]:
    """Bag-of-words hashing, so texts sharing words end up close together."""
    text = re.sub(r"^(task: search result \| query:|title: none \| text:)", "", text)
    vector = [0.0] * DIMENSIONS
    for word in re.findall(r"[a-z0-9]+", text.lower()):
        if word in STOPWORDS:
            continue
        word = word.rstrip("s") or word
        slot = int(hashlib.sha256(word.encode()).hexdigest(), 16) % DIMENSIONS
        vector[slot] += 1.0
    length = math.sqrt(sum(v * v for v in vector)) or 1.0
    return [v / length for v in vector]


def fake_suite(prompt: str) -> str:
    requirement = (re.findall(r"REQ-\d+", prompt) or ["REQ-000"])[0]
    text = prompt.split(f"{requirement}:", 1)[-1]
    numbers = " and ".join(re.findall(r"\d+", text)) or "the stated values"
    cases = [
        {"id": "TC-001", "title": "Valid input is accepted", "type": "positive",
         "steps": [f"Use a value within {numbers}"], "expected": "The action succeeds"},
        {"id": "TC-002", "title": "Invalid input is rejected", "type": "negative",
         "steps": [f"Use a value outside {numbers}"], "expected": "An error is shown"},
    ]
    return json.dumps({"requirement_id": requirement, "cases": cases})


def pick_tool(question: str, tool_names: list[str]) -> dict:
    requirement = re.search(r"REQ-\d+", question)
    numbers = re.findall(r"\d+", question)
    if "boundary" in question.lower() and len(numbers) >= 2 and "boundary_values" in tool_names:
        name, args = "boundary_values", {"minimum": int(numbers[-2]), "maximum": int(numbers[-1])}
    elif requirement and "get_requirement" in tool_names:
        name, args = "get_requirement", {"requirement_id": requirement.group(0)}
    else:
        words = re.findall(r"[a-zA-Z]+", question) or ["ticket"]
        name, args = "search_requirements", {"keyword": words[-1].rstrip("s")}
    return {"function": {"name": name, "arguments": args}}


class _Handler(BaseHTTPRequestHandler):
    server: "FakeOllama"

    def log_message(self, *args) -> None:  # keep test output quiet
        pass

    def _send(self, payload: bytes, content_type: str = "application/json", status: int = 200) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def _json(self, data: dict, status: int = 200) -> None:
        self._send(json.dumps(data).encode(), status=status)

    def do_HEAD(self) -> None:
        self.send_response(200)
        self.end_headers()

    def do_GET(self) -> None:
        if self.path == "/api/version":
            self._json({"version": "0.0.0-fake"})
        elif self.path == "/api/tags":
            self._json({"models": [{"model": m, "name": m} for m in self.server.models]})
        else:
            self._send(b"Ollama is running", "text/plain")

    def do_POST(self) -> None:
        length = int(self.headers.get("Content-Length", 0))
        body = json.loads(self.rfile.read(length) or b"{}")
        self.server.requests.append((self.path, body))
        if self.path == "/api/chat":
            self._chat(body)
        elif self.path == "/api/embed":
            texts = body["input"] if isinstance(body["input"], list) else [body["input"]]
            self._json({"model": body["model"], "embeddings": [embed(t) for t in texts]})
        elif self.path == "/api/create":
            self.server.models.append(body["model"])
            self._json({"status": "success"})
        elif self.path == "/v1/chat/completions":
            reply = self._reply(body)
            self._json({
                "id": "chatcmpl-fake", "object": "chat.completion", "created": 0, "model": body["model"],
                "choices": [{"index": 0, "finish_reason": "stop",
                             "message": {"role": "assistant", "content": reply["content"]}}],
            })
        else:
            self._json({"error": f"unknown path {self.path}"}, status=404)

    def _reply(self, body: dict) -> dict:
        if self.server.scripted:
            return {"role": "assistant", "content": "", **self.server.scripted.pop(0)}
        messages = body.get("messages", [])
        last = messages[-1] if messages else {"role": "user", "content": ""}
        question = next((m["content"] for m in reversed(messages) if m["role"] == "user"), "")
        if body.get("format"):
            return {"role": "assistant", "content": fake_suite(question)}
        if body.get("tools") and last["role"] != "tool":
            names = [t["function"]["name"] for t in body["tools"]]
            return {"role": "assistant", "content": "", "tool_calls": [pick_tool(question, names)]}
        if last["role"] == "tool":
            return {"role": "assistant", "content": f"Based on the tool: {last['content']}"}
        return {"role": "assistant", "content": f"FAKE ANSWER to: {question[-200:]}"}

    def _chat(self, body: dict) -> None:
        message = self._reply(body)
        base = {"model": body["model"], "created_at": STAMP}
        final = {**base, "done": True, "done_reason": "stop", "eval_count": 1, "prompt_eval_count": 1}
        if not body.get("stream", True):
            self._json({**final, "message": message})
            return
        chunks = []
        if message.get("tool_calls"):
            chunks.append({**base, "done": False, "message": message})
        else:
            for piece in re.findall(r"\S+\s*", message["content"]):
                chunks.append({**base, "done": False, "message": {"role": "assistant", "content": piece}})
        chunks.append({**final, "message": {"role": "assistant", "content": ""}})
        payload = "".join(json.dumps(c) + "\n" for c in chunks).encode()
        self._send(payload, "application/x-ndjson")


class FakeOllama(ThreadingHTTPServer):
    """Use as a context manager: with FakeOllama() as server: server.url"""

    daemon_threads = True

    def __init__(self, models: list[str] | None = None) -> None:
        super().__init__(("127.0.0.1", 0), _Handler)
        self.models = list(models) if models is not None else ["ministral-3:3b", "embeddinggemma:latest"]
        self.requests: list[tuple[str, dict]] = []
        self.scripted: list[dict] = []
        self._thread = threading.Thread(target=self.serve_forever, daemon=True)

    @property
    def url(self) -> str:
        return f"http://127.0.0.1:{self.server_address[1]}"

    def sent(self, path: str) -> list[dict]:
        return [body for seen, body in self.requests if seen == path]

    def __enter__(self) -> "FakeOllama":
        self._thread.start()
        return self

    def __exit__(self, *exc) -> None:
        self.shutdown()
        self.server_close()
