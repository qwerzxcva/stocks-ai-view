#!/usr/bin/env python3
"""incremental_bulk.py — 快速日K增量: 腾讯 fqkline 只拉最近 N 根, append 到 bulk。

2026-12-19 修复: t1 day_qfq 停在 2026-11-11, 引擎链扫到 11-09 的 K 线,
build_picks_latest 的 asof gate 连环拒绝 → 30+ 下游数据文件停更。
bulk_collect --resume 拉新浪全史太慢 (4200 只 > 40 分钟), 本脚本:
  - 腾讯 newfqkline 640 根上限内拉最近 80 根 (1 请求/只, ~0.1s)
  - 只 append 本地缺的日期 (kline 竖线格式, 与 engine_v5 兼容)
  - 分片: --shard i --n-shards 3 (md5 与 bulk_collect 同协议)
"""
import argparse, glob, hashlib, json, os, sys, time, urllib.request, gzip

HERE = os.path.dirname(os.path.abspath(__file__))
try:
    from paths import BULK
except Exception:
    BULK = os.environ.get("STOCKS_KLINE_BULK") or "/root/workspace/stocks-data-kline/data/bulk"

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120",
      "Referer": "https://gu.qq.com/"}

TX_FQ = ("https://web.ifzq.gtimg.cn/appstock/app/newfqkline/get?"
         "param={sym},day,,,{n},qfq")


def prefixed(code):
    c = str(code).zfill(6)
    if c[0] in "6": return "sh" + c
    if c[0] in "03": return "sz" + c
    if c[0] in "489": return "bj" + c
    return "sz" + c


def shard_of(code, n_shards):
    return int(hashlib.md5(str(code).zfill(6).encode()).hexdigest(), 16) % n_shards


def load_codes():
    """从 bulk 现有 code 集 (与引擎扫描范围一致)。"""
    codes = set()
    for p in glob.glob(os.path.join(BULK, "day_qfq_*.csv*")):
        op = gzip.open if p.endswith(".gz") else open
        try:
            with op(p, "rt", encoding="utf-8", errors="replace") as f:
                for line in f:
                    if line.startswith("#") or "|" not in line and "," not in line:
                        continue
                    head = line.split("|")[0].split(",")[0].strip()
                    b = head[2:] if head[:2] in ("sh", "sz", "bj") else head
                    if len(b) == 6 and b.isdigit():
                        codes.add(b)
        except Exception:
            continue
    return sorted(codes)


def existing_dates(code):
    have = set()
    bare = str(code).zfill(6)
    for p in glob.glob(os.path.join(BULK, "day_qfq_%s.csv*" % bare[:2])):
        op = gzip.open if p.endswith(".gz") else open
        try:
            with op(p, "rt", encoding="utf-8", errors="replace") as f:
                for line in f:
                    if line.startswith("#"):
                        continue
                    head, _, rest = line.partition("|")
                    hb = head[2:] if head[:2] in ("sh", "sz", "bj") else head
                    if hb != bare:
                        continue
                    parts = (rest.strip().split(",") if "," in rest
                             else rest.strip().split("|"))
                    if parts and len(parts[0]) == 10:
                        have.add(parts[0])
        except Exception:
            continue
    return have


def fetch_recent(sym, n=80):
    url = TX_FQ.format(sym=sym, n=n)
    for _ in range(2):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=15) as r:
                d = json.loads(r.read().decode("utf-8", "ignore"))
            node = (d.get("data") or {}).get(sym) or {}
            rows = node.get("qfqday") or node.get("day") or []
            out = []
            for r2 in rows:
                # [date, open, close, high, low, volume, ...]
                if len(r2) >= 6:
                    out.append([r2[0], float(r2[1]), float(r2[2]),
                                float(r2[3]), float(r2[4]),
                                float(r2[5] or 0)])
            return out
        except Exception:
            time.sleep(1)
    return None


def append_rows(code, rows):
    if not rows:
        return 0
    bare = str(code).zfill(6)
    p = os.path.join(BULK, "day_qfq_%s.csv" % bare[:2])
    os.makedirs(BULK, exist_ok=True)
    sym = prefixed(code)
    n = 0
    with open(p, "a", encoding="utf-8") as f:
        for r in rows:
            f.write("%s|%s|%s|%s|%s|%s|%s\n" % (sym, r[0], r[1], r[2], r[3], r[4], r[5]))
            n += 1
    return n


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--shard", type=int, default=0)
    ap.add_argument("--n-shards", type=int, default=3)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--sleep", type=float, default=0.08)
    ap.add_argument("--lookback", type=int, default=80)
    ap.add_argument("--out-report", default="")
    a = ap.parse_args()

    codes = load_codes()
    mine = [c for c in codes if shard_of(c, a.n_shards) == a.shard]
    if a.limit:
        mine = mine[:a.limit]
    print("[incbulk] BULK=%s codes=%d mine=%d" % (BULK, len(codes), len(mine)))
    ok = add = skip = fail = 0
    latest_seen = ""
    t0 = time.time()
    for i, code in enumerate(mine):
        rows = fetch_recent(prefixed(code), a.lookback)
        if not rows:
            fail += 1
            continue
        if rows[-1][0] > latest_seen:
            latest_seen = rows[-1][0]
        have = existing_dates(code)
        new = [r for r in rows if r[0] not in have]
        if new:
            append_rows(code, new)
            add += len(new)
            ok += 1
        else:
            skip += 1
        if (i + 1) % 200 == 0:
            print("[incbulk] %d/%d ok=%d add=%d skip=%d fail=%d latest=%s %.0fs"
                  % (i + 1, len(mine), ok, add, skip, fail, latest_seen, time.time() - t0))
        time.sleep(a.sleep)
    print("[incbulk] DONE codes=%d updated=%d rows_added=%d unchanged=%d fail=%d latest=%s %.0fs"
          % (len(mine), ok, add, skip, fail, latest_seen, time.time() - t0))
    if a.out_report:
        with open(a.out_report, "w") as f:
            json.dump({"updated": ok, "rows": add, "unchanged": skip,
                       "fail": fail, "latest": latest_seen}, f)


if __name__ == "__main__":
    main()
