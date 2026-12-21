#!/usr/bin/env python3
"""E18 催化强度因子: 题材近10日新闻频次×政策级别×竞价确认
核心: 强主线有催化更强/无催化分歧; 弱题材无催化A杀
"""
import json
from collections import defaultdict

# 催化等级权重
LEVEL_W = {'policy_national': 3.0, 'policy_ministry': 2.0, 'tech_breakthrough': 2.5, 'industry_event': 1.2, 'news_normal': 0.5}

def theme_catalyst(news_by_theme, days=10):
    """news_by_theme: {theme: [(date, level, title)]} → 每10日催化分"""
    score = {}
    for theme, items in news_by_theme.items():
        s = 0; recent = []
        for date, level, title in items:
            w = LEVEL_W.get(level, 0.5)
            s += w
            recent.append(f"{date}:{title[:20]}")
        # 频次加速: 最近3日占比高→催化正在发酵
        score[theme] = {'score': round(s, 1), 'items': len(items)}
    return score

def mainline_confirm(theme_scores, auction_strength):
    """主线确认: 催化分 × 竞价抢筹强度 归因
    auction_strength: {theme: 抢筹涨幅%}
    """
    merged = []
    for theme, st in (auction_strength or {}).items():
        cat = theme_scores.get(theme, {}).get('score', 0)
        strength = st.get('gap_pct', 0)
        confirm = cat * 0.4 + strength * 2.0
        merged.append({'theme': theme, 'catalyst': cat, 'auction': strength, 'confirm': round(confirm, 1),
                       'verdict': '主线确认' if confirm >= 8 else ('观察' if confirm >= 5 else '弱')})
    merged.sort(key=lambda x: -x['confirm'])
    return merged

if __name__ == '__main__':
    ts = theme_catalyst({'抗量子密码': [('1219','policy_national','微软量子迁移'),('1220','tech_breakthrough','国芯量子加密')], '机器人': [('1220','industry_event','宇树新品')]})
    print(json.dumps(ts, ensure_ascii=False))
    m = mainline_confirm(ts, {'抗量子密码': {'gap_pct': 6.5}, '机器人': {'gap_pct': 2.0}})
    print(json.dumps(m, ensure_ascii=False, indent=1))
