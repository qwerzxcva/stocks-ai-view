#!/usr/bin/env python3
"""E20 竞价归因: 9:25竞价按题材聚合抢筹强度 → 当日主线
输入: {stock_code: (theme, gap_pct,竞价额)} → {theme: {gap_pct, count, top_stock}}
"""
import json
from collections import defaultdict

def attribute(stocks):
    """stocks: [{code,name,theme,gap_pct}] → 题材聚合"""
    agg = defaultdict(lambda: {'gap_sum': 0, 'n': 0, 'top': None, 'top_gap': 0})
    for s in stocks or []:
        th = s.get('theme')
        if not th: continue
        g = s.get('gap_pct') or 0
        a = agg[th]
        a['gap_sum'] += g; a['n'] += 1
        if g > a['top_gap']:
            a['top_gap'] = g; a['top'] = f"{s.get('name')}({s.get('code')})"
    out = []
    for th, a in agg.items():
        if a['n'] >= 2 or a['top_gap'] >= 4:  # 至少2只同题材或单票抢筹4%+
            out.append({'theme': th, 'avg_gap': round(a['gap_sum']/a['n'], 2), 'count': a['n'],
                        'top': a['top'], 'top_gap': round(a['top_gap'], 2),
                        'strength': round((a['gap_sum']/a['n'])*0.5 + a['top_gap']*0.5, 2)})
    out.sort(key=lambda x: -x['strength'])
    return out

if __name__ == '__main__':
    demo = [{'code':'688489','name':'三未信安','theme':'抗量子密码','gap_pct':14.0},
            {'code':'002584','name':'海能达','theme':'抗量子密码','gap_pct':10.0},
            {'code':'002017','name':'东信和平','theme':'抗量子密码','gap_pct':4.0},
            {'code':'000988','name':'华工科技','theme':'算力','gap_pct':1.5}]
    print(json.dumps(attribute(demo), ensure_ascii=False, indent=1))
