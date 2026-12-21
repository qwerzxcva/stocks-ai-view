#!/usr/bin/env python3
"""策略路由器: 周期阶段(E19) × 主线确认(E18+E20) → 选股策略路由
新顺序: 先周期定位 → 再主线归因 → 最后个股因子过滤(旧体系顺序颠倒修复)
"""
import json, sys
sys.path.insert(0, '/tmp/rebuild')
from e19_cycle import locate

def route(history, mainlines, candidate_pools):
    """history: E19输入; mainlines: E18/E20输出[{theme,confirm,verdict}]; 
    candidate_pools: {theme: [个股dict]}"""
    cycle = locate(history)
    phase = cycle['phase']
    act = cycle['strategy_route']
    top = mainlines[0] if mainlines else None
    picks = {'phase': phase, 'action': act.get('action'), 'position': act.get('position'), 'mainline': top['theme'] if top else None, 'buys': [], 'forbid': act.get('forbid', '')}
    if not top or top.get('verdict') != '主线确认':
        picks['buys'] = []
        picks['note'] = '无主线确认, 空仓或只做持仓管理'
        return picks
    pool = candidate_pools.get(top['theme'], [])
    if 'N4' in phase:
        # N4: 只买两类 - 主线抗跌龙头(高位未破位) + 低位补涨新龙头(3日内首次异动+涨幅温和)
        leaders = [x for x in pool if x.get('type') == 'leader' and (x.get('near_high') or 0) >= 0.9]
        laggards = [x for x in pool if x.get('type') == 'laggard' and (x.get('chg5') or 0) < 8]
        picks['buys'] = leaders[:2] + laggards[:2]
    elif 'N2' in phase:
        buys = [x for x in pool if (x.get('chg_pct') or 0) > 0]
        picks['buys'] = buys[:3]
    elif 'N3' in phase:
        buys = [x for x in pool if (x.get('lianban') or 1) <= 1 and (x.get('chg_pct') or 0) < 5]
        picks['buys'] = buys[:2]
        picks['note'] = 'N3只做低位首板'
    else:
        picks['buys'] = pool[:1]
    return picks

if __name__ == '__main__':
    hist = [{'date':'d1','zt':48,'zb':12,'seal_rate':74,'max_lb':3,'amt_yi':12000,'up_count':1800},
            {'date':'d2','zt':50,'zb':17,'seal_rate':71,'max_lb':3,'amt_yi':13564,'up_count':1600},
            {'date':'d3','zt':50,'zb':17,'seal_rate':71,'max_lb':3,'amt_yi':13564,'up_count':1600}]
    ml = [{'theme':'抗量子密码','confirm':15.2,'verdict':'主线确认'}]
    pools = {'抗量子密码': [
        {'code':'002268','name':'电科网安','type':'leader','near_high':0.95,'price':31.2},
        {'code':'002017','name':'东信和平','type':'leader','near_high':0.88,'chg_pct':5.6},
        {'code':'000610','name':'西安旅游','type':'laggard','chg5':3.2,'price':7.05},
        {'code':'002045','name':'国光电器','type':'follower','chg_pct':9.97}]}
    print(json.dumps(route(hist, ml, pools), ensure_ascii=False, indent=1))
