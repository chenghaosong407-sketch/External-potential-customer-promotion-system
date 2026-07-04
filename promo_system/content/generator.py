"""文案生成引擎：素材 + 平台模板 → 待审核草稿。"""

import datetime
import re

from ..config import DRAFTS_DIR
from ..llm import ask
from .materials import load_materials
from .prompts import PLATFORM_TEMPLATES, PRODUCT_FACTS, STYLE_GUIDE


def generate(platform: str, topic: str = "", material_keyword: str = "") -> str:
    """生成指定平台的文案，写入 data/drafts/ 审核队列，返回草稿路径。"""
    if platform not in PLATFORM_TEMPLATES:
        raise ValueError(
            f"未知平台 {platform!r}，可选：{', '.join(PLATFORM_TEMPLATES)}"
        )

    materials = load_materials(material_keyword)
    system = f"{PRODUCT_FACTS}\n{STYLE_GUIDE}"

    user_parts = [PLATFORM_TEMPLATES[platform]]
    if topic:
        user_parts.append(f"本篇主题：{topic}")
    if materials:
        user_parts.append(f"可用素材（优先引用其中的真实细节）：\n{materials}")
    else:
        user_parts.append(
            "当前没有本地素材，请基于高考作文评分标准的通用知识写干货内容，不要虚构具体学生案例。"
        )

    text = ask(system=system, user="\n\n".join(user_parts))

    slug = re.sub(r"[^\w一-鿿-]", "", topic.replace(" ", "-"))[:24] or "auto"
    stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    path = DRAFTS_DIR / f"{stamp}-{platform}-{slug}.md"
    path.write_text(
        f"<!-- platform: {platform} | topic: {topic} | status: 待审核 -->\n\n{text}\n",
        encoding="utf-8",
    )
    return str(path)
