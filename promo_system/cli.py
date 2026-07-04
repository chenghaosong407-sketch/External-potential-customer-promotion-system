"""命令行入口。

python -m promo_system.cli calendar
python -m promo_system.cli generate --platform xiaohongshu --topic "议论文开头三种高分写法"
python -m promo_system.cli drafts
python -m promo_system.cli publish --draft data/drafts/xxx.md
python -m promo_system.cli reply
python -m promo_system.cli trial --essay path/to/essay.txt
"""

import argparse
import sys
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(prog="promo_system", description="作文批改系统推广自动化")
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("calendar", help="生成未来一周内容日历")

    g = sub.add_parser("generate", help="生成指定平台文案（进入审核队列）")
    g.add_argument("--platform", required=True,
                   help="xiaohongshu / gongzhonghao / zhihu / douyin / pengyouquan / jiazhangqun")
    g.add_argument("--topic", default="", help="选题标题")
    g.add_argument("--material", default="", help="素材文件名关键词过滤")

    sub.add_parser("drafts", help="列出审核队列中的草稿")

    p = sub.add_parser("publish", help="发布已审核的草稿")
    p.add_argument("--draft", required=True, help="草稿文件路径")

    sub.add_parser("reply", help="启动获客对话机器人（命令行模拟）")

    t = sub.add_parser("trial", help="试批改漏斗演示")
    t.add_argument("--essay", required=True, help="作文文本文件路径")

    args = parser.parse_args()

    if args.cmd == "calendar":
        from .publish.scheduler import make_calendar
        print(f"内容日历已生成：{make_calendar()}")

    elif args.cmd == "generate":
        from .content.generator import generate
        path = generate(args.platform, args.topic, args.material)
        print(f"文案已生成，待审核：{path}")

    elif args.cmd == "drafts":
        from .publish.queue import list_drafts
        for path, platform, status in list_drafts():
            print(f"[{status}] {platform:14s} {path.name}")

    elif args.cmd == "publish":
        from .publish.queue import publish
        print(publish(args.draft))

    elif args.cmd == "reply":
        _run_reply_loop()

    elif args.cmd == "trial":
        _run_trial(args.essay)


def _run_reply_loop():
    from .reply.bot import ReplyBot
    from .trial.grader import trial_report

    bot = ReplyBot()
    print("获客对话机器人已启动（输入 exit 退出）。模拟用户发消息：\n")
    while True:
        try:
            text = input("用户> ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if not text or text.lower() == "exit":
            break
        result = bot.respond(text)
        print(f"顾问> {result['reply']}\n")
        if result["essay"]:
            print("…（检测到作文，开始试批改）…\n")
            report = trial_report(result["essay"])
            print(report["free"])
            print(report["locked_preview"])


def _run_trial(essay_path: str):
    from .trial.grader import trial_report

    essay = Path(essay_path).read_text(encoding="utf-8")
    report = trial_report(essay)
    print("========== 免费部分（发给用户） ==========\n")
    print(report["free"])
    print("\n========== 锁定预览（发给用户） ==========\n")
    print(report["locked_preview"])
    print("\n========== 完整报告（付费后发送，仅自己可见） ==========\n")
    print(report["full"])


if __name__ == "__main__":
    sys.exit(main())
