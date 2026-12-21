#!/usr/bin/env python3
"""E19 情绪周期定位器: N1启动→N2主升→N3补涨→N4龙头穿越→N5主杀→N6止跌
输入: 涨停数/连板高度/炸板率/封板率/成交额, 历史序列
输出: {phase, confidence, evidence, strategy_route}
"""
import json

def locate(history):
    """history: [{date, zt, zb, seal_rate, max_lb, amt_yi, up_count}] 按日期升序, 最近一条为今日"""
    if not history or len(history) < 3:
        return {'phase': 'unknown', 'confidence': 0, 'evidence': ['数据不足'], 'strategy_route': {}}
    t = history[-1]; p1 = history[-2]; p2 = history[-3]
    ev = []
    # 特征
    zt_up = t['zt'] > p1['zt']
    lb_high = t['max_lb'] >= 5
    lb_mid = t['max_lb'] in (3, 4)
    seal_ok = t['seal_rate'] >= 65
    amt_up = t['amt_yi'] > p1['amt_yi'] * 1.05
    amt_hot = t['amt_yi'] >= 13000
    zb_high = t['zb'] > t['zt'] * 0.5
    kill = t['zt'] < p1['zt'] * 0.6 and t['max_lb'] < p1['max_lb']
    stop_down = t['zt'] <= p1['zt'] * 1.1 and p1['zt'] < p2['zt'] * 0.7
    # N5 主杀: 涨停腰斩+高度塌陷
    if kill:
        return {'phase': 'N5主杀', 'confidence': 0.8, 'evidence': [f"涨停{t['zt']}→{p1['zt']}腰斩", f"高度{t['max_lb']}塌陷"], 'strategy_route': {'action': '空仓观望', 'buy': '只看N6止跌信号', 'position': 0}}
    # N4 龙头穿越: 高度维持或新高+封板健康+缩量分化(涨停下但总龙头新高)
    if lb_high and seal_ok and t['zt'] >= p1['zt'] * 0.8:
        return {'phase': 'N4龙头穿越', 'confidence': 0.7, 'evidence': [f"高度{t['max_lb']}维持", f"封板率{t['seal_rate']}%"], 'strategy_route': {'action': '重主线龙头+低位补涨', 'buy': '两类: 主线抗跌龙头 / 低位补涨新龙头(3日内首次异动)', 'position': 0.6, 'forbid': '追跟风杂毛'}}
    # N2主升: 涨停增+高度上行+封板率健康+量放大
    if zt_up and (lb_high or lb_mid) and seal_ok and amt_up:
        return {'phase': 'N2主升', 'confidence': 0.7, 'evidence': [f"涨停{p1['zt']}→{t['zt']}", f"额{t['amt_yi']}亿放大"], 'strategy_route': {'action': '重主线', 'buy': '主线人气票/中军, 主升期买分歧转一致', 'position': 0.7}}
    # N3补涨: 高度见顶平台+涨停仍多+炸板升高
    if lb_mid and t['zt'] >= 40 and zb_high:
        return {'phase': 'N3补涨', 'confidence': 0.6, 'evidence': [f"高度{t['max_lb']}平台", f"炸板{t['zb']}偏高"], 'strategy_route': {'action': '只做低位首板补涨', 'buy': '主线内低位首板, 禁止接力高位', 'position': 0.4, 'forbid': '高位板/断板票'}}
    # N1启动: 前期冰点后涨停回升
    if p1['zt'] <= 25 and t['zt'] > p1['zt'] * 1.3:
        return {'phase': 'N1启动', 'confidence': 0.6, 'evidence': [f"{p1['zt']}→{t['zt']}回升"], 'strategy_route': {'action': '试探主线', 'buy': '主线首板/低位试错', 'position': 0.3}}
    # N6止跌
    if stop_down:
        return {'phase': 'N6止跌', 'confidence': 0.5, 'evidence': ['涨停跌后企稳'], 'strategy_route': {'action': '轻仓试新主线', 'buy': '新催化首板', 'position': 0.3}}
    return {'phase': 'N3尾段/分歧', 'confidence': 0.4, 'evidence': [f"涨停{t['zt']}", f"高度{t['max_lb']}", f"封板率{t['seal_rate']}%"], 'strategy_route': {'action': '防守为主', 'buy': '只买当日主线中军回踩, 不追高', 'position': 0.3, 'forbid': '一切追高'}}

if __name__ == '__main__':
    demo = [{'date': 'd1', 'zt': 48, 'zb': 12, 'seal_rate': 74, 'max_lb': 3, 'amt_yi': 12000, 'up_count': 1800},
            {'date': 'd2', 'zt': 50, 'zb': 17, 'seal_rate': 71, 'max_lb': 3, 'amt_yi': 13564, 'up_count': 1600}]
    print(json.dumps(locate(demo), ensure_ascii=False, indent=1))
