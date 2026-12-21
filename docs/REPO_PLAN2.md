# 966MB 调查与三账号审计 v3 (2026-12-21 晚)

## 966MB 结论
- 主头 = qwerzxcva/t1 (857MB). HEAD 树 655MB = bulk 日线归档 (day_qfq_00..09 各20MB + day_qfq_60.csv.gz 81MB + stockdb 38MB + bs_qfq_slice_2014..2017 parquet 各13-19MB)
- 判定: bulk 分片与本地 kline_daily.duckdb 是**时间分层不是重复**: duckdb 只存 2023-06~今 (240万行), 云端 bulk 存 2014~2022 全史. bs_qfq_slice_* = 2016 PIT 测试专用, 与三账号防封分散设计一致
- 决策: **拆分保留** — bulk 历史归档不删 (无重复), t1 仓历史里的旧版本文件造成 857MB 膨胀 → 后续用 API 重建单 commit 仓 (保留 HEAD 树) 一次性瘦身, 风险高故单独批次执行
- data/ 顶层 55MB: all_sources.json 22MB 等每日快照属正常产出, 保留

## 私密仓审计 (type=private 列表 vs GET 404)
- jiegengxiangjianxue 名下 3 个私密仓 (stocks-algo 508MB / stocks 9.9MB / stockdb 97MB, 最后 push 10-28~12-21) 在 user/repos?type=private 列表可见, 但 contents/git/trees/clone 全 404
- 判定: API 缓存残留/仓已转移或删除, **云端已不可访问**; 但本地活副本完整: /tmp/sa_merge=stocks-algo (55 alphas 全在), /home/agentuser/stockdb=stockdb 数据
- 行动: 重建私密仓并重新推送本地副本 (防封, 保持私密), 下批执行

## 最终分工 (补充)
- qwerzxcva: 大脑 (代码+引擎+前端+t1/t2/t3 数据)
- dufuwuxin: 备胎 A (镜像 c + 策略仓, 私密, 凭据未提供不可写)
- jiegengxiangjianxue: 备胎 B (镜像 b + 本地 stocks-algo 副本回推目标)
