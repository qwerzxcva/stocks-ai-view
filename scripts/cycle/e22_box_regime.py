#!/usr/bin/env python3
"""E22 箱体位阶引擎 (借鉴'小羊观势'方法论, 2026-12-22)
核心规则(全部机械化, 不主观预判):
1. 箱体突破后, 原箱体上沿变支撑 — 支撑守住=持有, 跌破=减仓(减错了也得减)
2. 均线粘合后放量阴线跌破所有短中长期均线 = 无条件减仓
3. 小周期(30分钟)趋势线跌破 = 减仓; 前低区域(10500-10530)只做观察位
4. 触压力位上不去 = 减仓第一信号(不等跌破)
5. 大盘指数与等权指数(全A)分离时, 以等权(全A)为准 — 全A才是持仓者的真实市场
6. '支撑得到就小玩一下, 没有就休息' = 支撑确认交易法: 只在箱体下沿+支撑确认后开仓
输出: {index, box, status, action}
"""
BOXES = {
  '全A': {'box_low': 1239, 'box_high': 1260, 'note': '跌破1239=重回震荡下沿, 守住1260=强势'},
  '深证30min': {'trend_break': 10692, 'low_zone': (10500, 10530), 'note': '跌破10692=30分钟上升趋势结束'},
  '上证': {'box_low': 3600, 'note': '消费银行石油加持的箱体底'},
}
def judge(idx, px):
    b = BOXES.get(idx)
    if not b: return None
    if 'box_high' in b:
        if px >= b['box_high']: return {'status':'突破确认', 'action':'持有/支撑确认可加仓'}
        if px >= b['box_low']: return {'status':'箱体内', 'action':'震荡市, 半仓以下, 只做支撑确认票'}
        return {'status':'跌破箱体', 'action':'减仓(减错了也得减), 等下沿企稳'}
    if 'trend_break' in b:
        if px >= b['trend_break']: return {'status':'趋势线上', 'action':'持有'}
        return {'status':'跌破趋势线', 'action':'减仓'}
    if px >= b['box_low']: return {'status':'箱体底上方', 'action':'持有防守仓'}
    return {'status':'破位', 'action':'减仓'}
if __name__ == '__main__':
    import sys, json
    for idx, px in [('全A', 1252), ('上证', 3603)]:
        print(idx, json.dumps(judge(idx, px), ensure_ascii=False))
