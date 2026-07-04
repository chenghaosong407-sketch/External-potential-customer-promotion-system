"""草稿审核队列。

流程：generate 生成的草稿带 `status: 待审核` 标记 →
人工打开文件确认/修改 → publish 发布并把标记改为 `status: 已发布`。

发布方式：
- 公众号：配置了 WECHAT_APPID/SECRET 时直推官方草稿箱 API
- 其他平台（小红书/抖音/知乎）无开放发布 API，脚本模拟发布违反平台规则、
  有封号风险，因此输出整理好的「待发布文案包」由人工粘贴发布。
"""

import re
from pathlib import Path

from ..config import DRAFTS_DIR
from . import wechat_mp

HEADER_RE = re.compile(r"<!--\s*platform:\s*(\w+).*?status:\s*(\S+)\s*-->")


def list_drafts() -> list[tuple[Path, str, str]]:
    """返回 [(路径, 平台, 状态)]。"""
    out = []
    for p in sorted(DRAFTS_DIR.glob("*.md")):
        m = HEADER_RE.search(p.read_text(encoding="utf-8")[:300])
        if m:
            out.append((p, m.group(1), m.group(2)))
    return out


def publish(draft_path: str) -> str:
    path = Path(draft_path)
    text = path.read_text(encoding="utf-8")
    m = HEADER_RE.search(text[:300])
    if not m:
        raise ValueError("不是有效草稿：缺少 platform/status 头部标记")
    platform, status = m.group(1), m.group(2)
    if status == "已发布":
        return f"跳过：{path.name} 已发布过"

    body = HEADER_RE.sub("", text, count=1).strip()

    if platform == "gongzhonghao" and wechat_mp.configured():
        title = next(
            (ln.lstrip("# ").strip() for ln in body.splitlines() if ln.strip()),
            "作文批改干货",
        )
        wechat_mp.push_draft(title=title, content_markdown=body)
        result = f"已推入公众号草稿箱：{title}"
    else:
        result = (
            f"[{platform}] 无自动发布接口，文案已就绪，请复制以下内容手动发布：\n"
            + "=" * 40 + f"\n{body}\n" + "=" * 40
        )

    path.write_text(text.replace("status: 待审核", "status: 已发布", 1), encoding="utf-8")
    return result
