import json
import os
import urllib.request

def ask(content):
    """Send only the inputs explicitly selected by the user."""
    key = os.getenv("ANTHROPIC_API_KEY")
    model = os.getenv("ANTHROPIC_MODEL")
    if not key or not model:
        raise ValueError("Set ANTHROPIC_API_KEY and ANTHROPIC_MODEL to use Claude.")
    body = {"model": model, "max_tokens": 1800, "messages": [{"role":"user","content":content}]}
    request = urllib.request.Request("https://api.anthropic.com/v1/messages",
        data=json.dumps(body).encode(), headers={"content-type":"application/json",
        "x-api-key":key, "anthropic-version":"2023-06-01"})
    with urllib.request.urlopen(request, timeout=90) as response:
        blocks = json.load(response)["content"]
    return "\n".join(b["text"] for b in blocks if b["type"]=="text")

def read_json(reply):
    return json.loads(reply.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip())

