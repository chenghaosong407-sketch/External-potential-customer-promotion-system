"""Claude API 封装：所有模块统一从这里调用模型。"""

import anthropic

from .config import CLAUDE_MODEL

_client = None


def client() -> anthropic.Anthropic:
    global _client
    if _client is None:
        _client = anthropic.Anthropic()
    return _client


def ask(system: str, user: str, max_tokens: int = 4096) -> str:
    """单轮生成，返回文本。"""
    response = client().messages.create(
        model=CLAUDE_MODEL,
        max_tokens=max_tokens,
        thinking={"type": "adaptive"},
        system=system,
        messages=[{"role": "user", "content": user}],
    )
    return "".join(b.text for b in response.content if b.type == "text")


def chat(system: str, messages: list[dict], max_tokens: int = 2048) -> str:
    """多轮对话（reply 机器人使用），messages 为 [{role, content}, ...]。"""
    response = client().messages.create(
        model=CLAUDE_MODEL,
        max_tokens=max_tokens,
        thinking={"type": "adaptive"},
        system=system,
        messages=messages,
    )
    return "".join(b.text for b in response.content if b.type == "text")
