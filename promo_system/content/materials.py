"""本地素材库读取。

把批改报告、学生案例、产品截图说明等文件放入 data/materials/
（支持 .md / .txt），文案引擎会自动读取并作为生成的事实素材。
"""

from pathlib import Path

from ..config import MATERIALS_DIR

MAX_CHARS_PER_FILE = 4000
MAX_TOTAL_CHARS = 16000


def load_materials(keyword: str = "") -> str:
    """读取素材目录，可按关键词过滤文件名，返回拼接后的素材文本。"""
    files = sorted(
        p for p in MATERIALS_DIR.rglob("*")
        if p.suffix in (".md", ".txt") and p.is_file()
    )
    if keyword:
        files = [p for p in files if keyword in p.name] or files

    chunks, total = [], 0
    for p in files:
        text = p.read_text(encoding="utf-8", errors="ignore").strip()[:MAX_CHARS_PER_FILE]
        if not text:
            continue
        block = f"<素材 文件名={p.name}>\n{text}\n</素材>"
        if total + len(block) > MAX_TOTAL_CHARS:
            break
        chunks.append(block)
        total += len(block)
    return "\n\n".join(chunks)


def list_materials() -> list[Path]:
    return sorted(
        p for p in MATERIALS_DIR.rglob("*")
        if p.suffix in (".md", ".txt") and p.is_file()
    )
