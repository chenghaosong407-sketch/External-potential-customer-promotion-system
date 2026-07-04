"""微信公众号官方 API 适配器：把文章推入草稿箱（人工在后台确认群发）。

需要在公众号后台开通开发者权限，并把服务器 IP 加入白名单。
"""

import time

import requests

from ..config import WECHAT_APPID, WECHAT_SECRET

_token_cache = {"token": "", "expires_at": 0.0}


def configured() -> bool:
    return bool(WECHAT_APPID and WECHAT_SECRET)


def _access_token() -> str:
    if _token_cache["expires_at"] > time.time() + 60:
        return _token_cache["token"]
    resp = requests.get(
        "https://api.weixin.qq.com/cgi-bin/token",
        params={
            "grant_type": "client_credential",
            "appid": WECHAT_APPID,
            "secret": WECHAT_SECRET,
        },
        timeout=10,
    ).json()
    if "access_token" not in resp:
        raise RuntimeError(f"获取公众号 access_token 失败：{resp}")
    _token_cache.update(
        token=resp["access_token"],
        expires_at=time.time() + int(resp.get("expires_in", 7200)),
    )
    return _token_cache["token"]


def _markdown_to_html(md: str) -> str:
    """极简 Markdown → HTML（公众号草稿需要 HTML 正文）。"""
    lines = []
    for ln in md.splitlines():
        s = ln.strip()
        if not s:
            continue
        if s.startswith("### "):
            lines.append(f"<h3>{s[4:]}</h3>")
        elif s.startswith("## "):
            lines.append(f"<h2>{s[3:]}</h2>")
        elif s.startswith("# "):
            lines.append(f"<h1>{s[2:]}</h1>")
        else:
            lines.append(f"<p>{s}</p>")
    return "\n".join(lines)


def push_draft(title: str, content_markdown: str, author: str = "作文批改研究室") -> dict:
    resp = requests.post(
        "https://api.weixin.qq.com/cgi-bin/draft/add",
        params={"access_token": _access_token()},
        json={
            "articles": [
                {
                    "title": title[:64],
                    "author": author,
                    "content": _markdown_to_html(content_markdown),
                    "digest": content_markdown[:100],
                    "need_open_comment": 1,
                }
            ]
        },
        timeout=15,
    ).json()
    if resp.get("errcode"):
        raise RuntimeError(f"推送公众号草稿失败：{resp}")
    return resp
