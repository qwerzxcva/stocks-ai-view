# 三账号股票体系分工方案 v2 (2026-12-21)

## 总原则
主仓= qwerzxcva (大号, 代码+引擎+前端)
镜像/备胎 = dufuwuxin, jiegengxiangjianxue (数据分片+镜像, 防封)

## qwerzxcva (主仓 - 大脑)
| 仓 | 角色 | 状态 |
|----|------|------|
| stocks-ai-view | ★主前端+引擎代码 (index+m.html+scripts/cycle新体系) | 活跃 每日推 |
| t1 | 日K全史数据 (857MB) | 数据源 |
| t2 | 分钟线+监控记录 | 数据源 |
| t3 | 新闻/消息面/热点 | 数据源 |
| db-cnflow-0 | 国内资金流worker | worker |
| knowledge | 知识库 | 静态 |
| hist-feat-1 | 历史特征分片1 | 归档 |

## dufuwuxin (镜像A - 备胎1)
| 仓 | 角色 | 处置 |
|----|------|------|
| stocks-ai-view-c | 主前端镜像(-c) | 每日同步 |
| stocks-edge | 策略/回测副本 | 保留 |
| hist-feat-2 | 历史特征分片2 | 归档 |
| db-daily-2/3 | 日线分片2/3 | 数据 |

## jiegengxiangjianxue (镜像B - 备胎2)
| 仓 | 角色 | 处置 |
|----|------|------|
| stocks-ai-view-b | 主前端镜像(-b) | 每日同步 |
| stocks-dashboard | 旧版残页(用户判不必存在) | **删除** |
| skapp-data | 推股数据契约 | 保留 |
| skapp-app | APP壳 | 保留 |
| db-hk-0 | 港股worker | worker |
| db-daily-0/1 | 日线分片0/1 | 数据 |
| db-min-0/1 | 分钟分片0/1 | 数据 |
| db-fin-0 | 财务数据 | 数据 |
| hist-feat-3 | 历史特征分片3 | 归档 |
| small-reed | 非股票(题库站) | 不动 |

## 重复与去重
1. stocks-ai-view/-b/-c: index.html三份内容相同(299240B旧版) — 主仓已有新版m.html+cycle引擎, b/c镜像由每日sync job同步 (已有)
2. stocks-dashboard: 与主前端功能重叠且残缺 → 删除
3. db-daily-0/1/2/3/4/5: 六个日线分片继续各自独立(防封设计, 不合并)
4. hist-feat-1/2/3: 三分片继续独立

## 新体系归属
- E18/E19/E20/strategy_router → qwerzxcva/stocks-ai-view/scripts/cycle/ (已推 ddcf6de)
- 回测训练 → qwerzxcva/t2 (分钟) + t1 (日K)
- 前端展示 → 主仓, b/c镜像自动同步
