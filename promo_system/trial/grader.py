"""试批改：生成完整批改报告 → 拆分为免费半份 + 付费锁定半份。

批改来源二选一：
1. 配置 GRADER_API_URL 时，调用你已开发的作文批改系统接口
   （约定：POST {"essay": "..."}，返回 {"report": "..."}，字段可按实际接口调整）
2. 未配置时，使用内置 LLM 按固定结构批改（可独立跑通整个漏斗演示）
"""

import requests

from ..config import GRADER_API_URL
from ..llm import ask
from .mask import split_report

GRADER_SYSTEM = """\
你是资深高考语文阅卷教师，按新高考卷作文评分标准批改学生作文。
严格按以下结构输出批改报告（各节标题必须与下面完全一致）：

## 总评与得分档位
（判定基础等级+发展等级档位，给出预估分数区间，3~5 句总评）

## 审题立意分析
## 第一处精批
（引用原文一处，指出问题，给出改法）

<!--LOCK-->

## 逐段精批
（对每一段：引用关键句 → 问题 → 修改示范）

## 升格示范
（选最薄弱的一段，给出升格后的完整段落）

## 你的三个提分动作
（针对这篇作文暴露的问题，给出三条下一篇就能执行的训练建议）
"""


def grade(essay: str) -> str:
    """返回完整批改报告（含 <!--LOCK--> 分隔标记）。"""
    if GRADER_API_URL:
        resp = requests.post(GRADER_API_URL, json={"essay": essay}, timeout=120)
        resp.raise_for_status()
        report = resp.json()["report"]
        # 外部接口若不带 LOCK 标记，按启发式在中点插入
        if "<!--LOCK-->" not in report:
            mid = _midpoint(report)
            report = report[:mid] + "\n\n<!--LOCK-->\n\n" + report[mid:]
        return report
    return ask(system=GRADER_SYSTEM, user=essay, max_tokens=8000)


def trial_report(essay: str) -> dict:
    """执行试批改，返回 {"free": 免费部分, "locked_preview": 打码预览, "full": 完整报告}。"""
    full = grade(essay)
    free, locked_preview = split_report(full)
    return {"free": free, "locked_preview": locked_preview, "full": full}


def _midpoint(text: str) -> int:
    """在接近文本中点的段落边界处切分。"""
    target = len(text) // 2
    cut = text.find("\n\n", target)
    return cut if cut != -1 else target
