# 高中作文批改系统 · 推广获客自动化系统

为已开发完成的「高中作文 AI 批改系统」提供一整套推广获客自动化能力：
**文案自动生成 → 内容日历排期 → 审核发布 → 获客对话自动应答 → 试批改转化漏斗**。

📄 完整策略请先读：[docs/推广落地方案.md](docs/推广落地方案.md)
（含渠道矩阵、私域/学校合作路径、定价与转化漏斗、合规风险、90 天节奏）

## 系统能力

| 模块 | 功能 |
|---|---|
| `content` | 读取本地素材（真实批改报告等），按平台模板生成小红书/公众号/知乎/抖音口播/朋友圈/家长群文案 |
| `publish` | 生成一周内容日历；草稿审核队列；公众号文章经官方 API 直推草稿箱，其余平台输出文案包人工一键发布 |
| `reply` | 获客对话机器人：FAQ 应答、试批改引导、线索自动登记（jsonl）、付费跟单话术 |
| `trial` | 试批改漏斗：调用批改接口 → 报告前半免费展示、后半结构可见内容打码 → 引导付费解锁 |

> 关于「全自动发帖」：小红书/抖音/知乎没有开放发布 API，脚本模拟发布违反平台规则且有封号风险。
> 本系统把耗时的选题、写稿、排期全部自动化，发布环节保留人工一键确认——账号安全优先。

## 快速开始

```bash
pip install -r requirements.txt
cp .env.example .env        # 填入 ANTHROPIC_API_KEY

# 素材放入 data/materials/（批改报告、案例，.md/.txt）

python -m promo_system.cli calendar                                    # 生成一周内容日历
python -m promo_system.cli generate --platform xiaohongshu --topic "48分和54分的作文差在哪"
python -m promo_system.cli drafts                                      # 查看审核队列
python -m promo_system.cli publish --draft data/drafts/xxx.md          # 审核后发布
python -m promo_system.cli reply                                       # 对话机器人（命令行模拟）
python -m promo_system.cli trial --essay 学生作文.txt                   # 试批改漏斗演示
```

## 接入你的批改系统

在 `.env` 配置 `GRADER_API_URL`（约定 `POST {"essay": "..."} → {"report": "..."}`），
试批改漏斗即调用你的系统出报告；未配置时使用内置 LLM 批改，可独立跑通全流程演示。

`reply` 模块的 `ReplyBot` 类可直接接入企业微信 / 公众号消息回调，实现私信自动应答。
