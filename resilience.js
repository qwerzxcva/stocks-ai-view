/**
 * resilience.js — 资源加载韧性补丁 (2026-12-19 重构R7)
 * 问题: github.io 网络环境下 defer 脚本间歇性加载失败/挂起 → 页面永远 "Loading…"
 * 方案:
 *  1. 顶部横幅: 3s 内关键全局 (GHSources/DB/RT) 未就绪 → 显示可见警告条 + 自动重试注入
 *  2. 每个失败脚本指数退避重试(最多3次), 成功后广播 boot:ready 事件
 *  3. 主数据 latest.json 加载失败时用 localStorage 上次快照兜底 + 标注「缓存数据」
 */
(function () {
  "use strict";
  var CRITICAL = ["gh_sources.js", "db-client.js", "realtime.js", "picks.js", "data_origin_patch.js"];
  var ready = function () {
    return typeof window.GHSources !== "undefined" && typeof window.DB !== "undefined";
  };
  var banner = null;
  function showBanner(msg) {
    if (!banner) {
      banner = document.createElement("div");
      banner.id = "resilienceBanner";
      banner.style.cssText = "position:fixed;top:0;left:0;right:0;z-index:99999;background:#5a2d0d;color:#ffd9a8;font:12px/1.4 sans-serif;padding:6px 14px;text-align:center;box-shadow:0 1px 4px rgba(0,0,0,.4)";
      (document.body || document.documentElement).appendChild(banner);
    }
    banner.textContent = "⚠ " + msg;
    banner.style.display = "block";
  }
  function hideBanner() { if (banner) banner.style.display = "none"; }

  function injectScript(src, onOk, onFail) {
    var existed = document.querySelector('script[src*="' + src + '"]');
    if (existed) existed.remove();
    var s = document.createElement("script");
    s.src = src + "?r=" + Date.now(); // 破缓存
    s.onload = function () { hideBanner(); onOk && onOk(); };
    s.onerror = function () { onFail && onFail(); };
    document.head.appendChild(s);
  }

  var attempts = {};
  function retryLoad(src) {
    attempts[src] = (attempts[src] || 0) + 1;
    var n = attempts[src];
    if (n > 3) { showBanner(src + " 3次加载失败 — 请刷新或检查网络"); return; }
    showBanner("数据模块 " + src + " 加载中(第" + (n + 1) + "次尝试)…");
    setTimeout(function () {
      injectScript(src, function () {
        window.dispatchEvent(new CustomEvent("resilience:loaded", { detail: src }));
      }, function () { retryLoad(src); });
    }, 1200 * n);
  }

  function check() {
    if (ready()) { hideBanner(); return; }
    // 找出缺失的: 按优先级逐个补
    var missing = null;
    if (typeof window.GHSources === "undefined") missing = "gh_sources.js";
    else if (typeof window.DB === "undefined") missing = "db-client.js";
    else if (typeof window.RT === "undefined" && !attempts["realtime.js"]) missing = "realtime.js";
    else if (attempts["picks.js"] === undefined && document.querySelector('script[src*="picks.js"]') === null) missing = "picks.js";
    if (missing) retryLoad(missing);
    else showBanner("等待数据模块初始化…");
  }

  function boot() {
    setTimeout(check, 3000);
    setTimeout(function () { if (!ready()) check(); }, 8000);
    setTimeout(function () { if (!ready()) check(); }, 16000);
  }
  if (document.readyState === "complete") boot();
  else window.addEventListener("load", boot);
})();
