"""报告拆分与打码。

原则：马赛克部分必须"看得见结构、看不见内容"——
保留各节标题让用户知道锁住了什么，正文替换为 ▓ 块。
"""

import re

from ..config import PRICE_MONTHLY, PRICE_SINGLE

LOCK_MARK = "<!--LOCK-->"

UNLOCK_FOOTER = """
──────────────────────────
🔓 解锁完整报告（逐段精批 + 升格示范 + 专属提分动作）
   · 单篇解锁：¥{single}
   · 月卡（8 篇批改）：¥{monthly}
回复「解锁」获取付款方式，付款后 1 分钟内发送完整报告。
──────────────────────────
"""


def split_report(full_report: str) -> tuple[str, str]:
    """按 LOCK 标记拆分，返回（免费部分, 打码后的锁定部分预览）。"""
    if LOCK_MARK in full_report:
        free, locked = full_report.split(LOCK_MARK, 1)
    else:
        mid = len(full_report) // 2
        cut = full_report.find("\n\n", mid)
        cut = cut if cut != -1 else mid
        free, locked = full_report[:cut], full_report[cut:]

    preview = _mask(locked.strip())
    footer = UNLOCK_FOOTER.format(single=PRICE_SINGLE, monthly=PRICE_MONTHLY)
    return free.strip(), preview + footer


def _mask(text: str) -> str:
    """保留标题行，正文按行打码（保留少量首字增加真实感）。"""
    out = []
    for line in text.splitlines():
        s = line.strip()
        if not s:
            out.append("")
        elif s.startswith("#"):
            out.append(f"{line}　🔒")
        else:
            visible = s[:4]
            out.append(visible + "▓" * min(max(len(s) - 4, 6), 30))
    return re.sub(r"\n{3,}", "\n\n", "\n".join(out))
