"""全局配置：路径与环境变量。"""

import os
from pathlib import Path

try:
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:
    pass

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
MATERIALS_DIR = DATA_DIR / "materials"   # 批改报告、案例等本地素材
DRAFTS_DIR = DATA_DIR / "drafts"         # 待人工审核的文案草稿
LEADS_DIR = DATA_DIR / "leads"           # 对话机器人登记的线索

# Claude API
CLAUDE_MODEL = os.getenv("CLAUDE_MODEL", "claude-opus-4-8")

# 微信公众号（可选：配置后 publish 可直推草稿箱）
WECHAT_APPID = os.getenv("WECHAT_APPID", "")
WECHAT_SECRET = os.getenv("WECHAT_SECRET", "")

# 作文批改系统的接口地址（试批改漏斗调用；未配置时使用内置 LLM 批改）
GRADER_API_URL = os.getenv("GRADER_API_URL", "")

# 定价（展示在报告解锁提示中）
PRICE_SINGLE = os.getenv("PRICE_SINGLE", "9.9")
PRICE_MONTHLY = os.getenv("PRICE_MONTHLY", "69")

for _d in (MATERIALS_DIR, DRAFTS_DIR, LEADS_DIR):
    _d.mkdir(parents=True, exist_ok=True)
