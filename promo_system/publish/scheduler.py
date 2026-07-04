"""内容日历：让模型基于素材和近期主题，规划未来一周各平台的发文计划。"""

import datetime

from ..config import DRAFTS_DIR
from ..llm import ask
from ..content.materials import load_materials
from ..content.prompts import PRODUCT_FACTS

CALENDAR_PROMPT = """\
为「高中作文 AI 批改系统」规划未来 7 天的内容发布日历。

渠道与频率约定：
- 小红书(xiaohongshu)：每周 4 篇
- 公众号(gongzhonghao)：每周 1 篇（深度长文）
- 抖音/视频号(douyin)：每周 2 条
- 知乎(zhihu)：每周 2 答
- 朋友圈(pengyouquan)：每周 3 条

要求：
1. 选题围绕：真实批改案例拆解、评分标准干货、高频失分点、时事作文押题、备考节点（联考/模考/高考倒计时）
2. 同一素材做跨平台二次分发（一个案例 = 小红书图文 + 抖音口播 + 知乎回答），在表中注明复用关系
3. 输出 Markdown 表格，列：日期 | 平台 | 选题标题 | 内容要点 | 生成命令
   生成命令格式：python -m promo_system.cli generate --platform <平台> --topic "<选题>"
今天是 {today}。
"""


def make_calendar() -> str:
    materials = load_materials()
    user = CALENDAR_PROMPT.format(today=datetime.date.today().isoformat())
    if materials:
        user += f"\n\n可用素材：\n{materials}"
    plan = ask(system=PRODUCT_FACTS, user=user, max_tokens=6000)

    path = DRAFTS_DIR / f"calendar-{datetime.date.today().isoformat()}.md"
    path.write_text(plan, encoding="utf-8")
    return str(path)
