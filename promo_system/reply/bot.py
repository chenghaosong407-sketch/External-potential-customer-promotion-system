"""获客对话机器人。

以库的形式提供 ReplyBot（可接入企业微信/公众号消息回调），
cli.py 中提供命令行模拟对话用于测试话术。

自动完成：FAQ 应答、试批改引导、线索登记（写入 data/leads/）、
识别到用户发来作文时触发 trial 模块。
"""

import datetime
import json
import re

from ..config import LEADS_DIR, PRICE_MONTHLY, PRICE_SINGLE
from ..content.prompts import PRODUCT_FACTS, REPLY_SYSTEM
from ..llm import chat

LEAD_RE = re.compile(r"\[LEAD:(\{.*?\})\]")
TRIAL_RE = re.compile(r"\[ACTION:TRIAL\]")

# 一段文本超过该长度且包含多个段落时，视为用户直接粘贴了作文
ESSAY_MIN_CHARS = 300


class ReplyBot:
    def __init__(self, session_id: str = "default"):
        self.session_id = session_id
        self.history: list[dict] = []
        self.system = REPLY_SYSTEM.format(
            product_facts=PRODUCT_FACTS,
            price_single=PRICE_SINGLE,
            price_monthly=PRICE_MONTHLY,
        )

    def respond(self, user_text: str) -> dict:
        """返回 {"reply": 给用户的回复, "trial_requested": bool, "essay": str|None}"""
        self.history.append({"role": "user", "content": user_text})
        raw = chat(self.system, self.history)

        # 提取并落盘线索
        for m in LEAD_RE.finditer(raw):
            self._save_lead(m.group(1))

        trial = bool(TRIAL_RE.search(raw)) or self._looks_like_essay(user_text)
        reply = TRIAL_RE.sub("", LEAD_RE.sub("", raw)).strip()

        self.history.append({"role": "assistant", "content": reply})
        return {
            "reply": reply,
            "trial_requested": trial,
            "essay": user_text if trial and self._looks_like_essay(user_text) else None,
        }

    @staticmethod
    def _looks_like_essay(text: str) -> bool:
        return len(text) >= ESSAY_MIN_CHARS and text.count("\n") >= 1

    def _save_lead(self, payload: str):
        try:
            data = json.loads(payload)
        except json.JSONDecodeError:
            return
        data["session_id"] = self.session_id
        data["time"] = datetime.datetime.now().isoformat(timespec="seconds")
        path = LEADS_DIR / f"{datetime.date.today().isoformat()}.jsonl"
        with path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(data, ensure_ascii=False) + "\n")
