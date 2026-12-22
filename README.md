<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/hero-dark-bilingual.svg">
    <source media="(prefers-color-scheme: light)" srcset="./assets/hero-light-bilingual.svg">
    <img src="./assets/hero-light-bilingual.svg" alt="M24VC — 獨立開發者 / Independent Developer。AI 評測工具、Go 桌面應用與 Cloudflare 網站系統。" width="100%">
  </picture>
</p>

<p align="center">
  <a href="https://myblog.m24vc.com/"><b>Blog</b></a>&nbsp;&nbsp;·&nbsp;&nbsp;<a href="https://www.youtube.com/@M24VC"><b>YouTube</b></a>&nbsp;&nbsp;·&nbsp;&nbsp;<a href="https://github.com/M24VC?tab=repositories"><b>Repositories</b></a>
</p>

## 嗨，我是 VC 👋 · Hi, I'm VC

我是台灣的獨立開發者，專注打造 **AI 評測工具**、**Go 桌面應用** 與 **Cloudflare 網站系統**。我喜歡把複雜流程變成快速、直觀、可驗證的軟體。

I'm an independent developer based in Taiwan, building **AI evaluation tools**, **Go desktop apps**, and **Cloudflare-powered web systems**. I like turning messy workflows into software that is fast, visual, and easy to verify.

- **正在開發 · Building** — [Codex Candy Eval Desktop](https://github.com/M24VC/codex-candy-eval-desktop) 與 [Magpie Codex Eval](https://github.com/M24VC/magpie-codex-eval)
- **持續探索 · Exploring** — 本機優先桌面體驗、模型行為分析、SSR/AEO 與 Cloudflare Workers / local-first desktop UX, model behavior, SSR/AEO, and Cloudflare Workers
- **技術寫作 · Writing** — 建站紀錄與實作筆記：[M24VC Blog](https://myblog.m24vc.com/)

---

## GitHub 數據 · GitHub Stats

以下圖表由同一份 GitHub 快照產生，中文、英文與深淺主題始終同步。<br>
These charts are generated from one GitHub snapshot, so Chinese, English, and both themes always stay in sync.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/chart-stats-dark.svg?v=20261223">
    <source media="(prefers-color-scheme: light)" srcset="./assets/chart-stats-light.svg?v=20261223">
    <img src="./assets/chart-stats-light.svg?v=20261223" alt="GitHub 統計資料 / GitHub Stats（中英雙語同步圖表）" width="100%">
  </picture>
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/chart-languages-dark.svg?v=20261223">
    <source media="(prefers-color-scheme: light)" srcset="./assets/chart-languages-light.svg?v=20261223">
    <img src="./assets/chart-languages-light.svg?v=20261223" alt="最常用的語言 / Top Languages（中英雙語同步圖表）" width="100%">
  </picture>
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/chart-contributions-dark.svg?v=20261223">
    <source media="(prefers-color-scheme: light)" srcset="./assets/chart-contributions-light.svg?v=20261223">
    <img src="./assets/chart-contributions-light.svg?v=20261223" alt="貢獻活動 / Contribution Activity（中英雙語同步圖表）" width="100%">
  </picture>
</p>

<p align="center"><sub>由同一份快照產生 · Generated from one synced snapshot · 更新方式：<code>python scripts/update_stats.py</code></sub></p>

---

## 精選作品 · Featured work

<table>
  <tr>
    <td width="50%" valign="top">
      <h3><a href="https://github.com/M24VC/codex-candy-eval-desktop">Codex Candy Eval Desktop</a></h3>
      <p>Windows 桌面儀表板，透過 OpenAI Responses API 執行糖果題基準、模型指紋檢測，並即時預覽 HTML/SVG 輸出。</p>
      <p><sub>Windows desktop dashboard for OpenAI Responses API evaluation — candy benchmarks, model fingerprinting, and inline HTML/SVG previews.</sub></p>
      <p><code>Go</code> · <code>WebView2</code> · <code>OpenAI Responses API</code></p>
    </td>
    <td width="50%" valign="top">
      <h3><a href="https://github.com/M24VC/magpie-codex-eval">Magpie Codex Eval</a></h3>
      <p>Magpie 頁面外掛，逐一帳號執行糖果題、指紋檢測與畫鵜鶘測試，不需要手動切換帳號。</p>
      <p><sub>Magpie page plugin for per-account Codex evaluations — candy benchmark, fingerprint detection, and sandboxed pelican previews.</sub></p>
      <p><code>JavaScript</code> · <code>Bun</code> · <code>Magpie</code></p>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <h3><a href="https://github.com/M24VC/lolinet">LoliNet</a></h3>
      <p>賽博龐克風格的個人導覽站系統，支援 SSR、SEO/AEO、TOTP 2FA、本機圖片上傳與外掛式管理後台。</p>
      <p><sub>Cyberpunk-inspired navigation portal with SSR, SEO/AEO, TOTP 2FA, local image uploads, and a plugin-ready admin console.</sub></p>
      <p><code>Node.js</code> · <code>SQLite</code> · <code>Cloudflare</code></p>
    </td>
    <td width="50%" valign="top">
      <h3><a href="https://github.com/M24VC/Hacker-style-Terminal---Website-Toolbox">Hacker-Style Terminal</a></h3>
      <p>輕量瀏覽器網路偵察工具，透過 DoH 查詢 DNS、WHOIS、MX/NS，並檢測 WebRTC 內網 IP 洩漏。</p>
      <p><sub>Lightweight browser reconnaissance terminal for DNS, WHOIS, MX/NS lookups, and WebRTC leak checks through DoH.</sub></p>
      <p><code>JavaScript</code> · <code>DoH</code> · <code>WebRTC</code></p>
    </td>
  </tr>
</table>

---

## 技術棧 · Toolbox

<p>
  <img alt="Go" src="https://img.shields.io/badge/Go-00ADD8?style=flat-square&logo=go&logoColor=white">
  <img alt="JavaScript" src="https://img.shields.io/badge/JavaScript-F7DF1E?style=flat-square&logo=javascript&logoColor=111111">
  <img alt="TypeScript" src="https://img.shields.io/badge/TypeScript-3178C6?style=flat-square&logo=typescript&logoColor=white">
  <img alt="Python" src="https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white">
  <img alt="Solidity" src="https://img.shields.io/badge/Solidity-363636?style=flat-square&logo=solidity&logoColor=white">
  <img alt="Node.js" src="https://img.shields.io/badge/Node.js-5FA04E?style=flat-square&logo=nodedotjs&logoColor=white">
  <img alt="Cloudflare" src="https://img.shields.io/badge/Cloudflare-F38020?style=flat-square&logo=cloudflare&logoColor=white">
  <img alt="Docker" src="https://img.shields.io/badge/Docker-2496ED?style=flat-square&logo=docker&logoColor=white">
  <img alt="Linux" src="https://img.shields.io/badge/Linux-FCC624?style=flat-square&logo=linux&logoColor=111111">
</p>

---

## 寫作與更新 · Writing & updates

- **[M24VC Blog](https://myblog.m24vc.com/)** — AI 工具、網站系統與實作筆記 / tutorials, build logs, and notes on AI tooling and the open web.
- **[YouTube @M24VC](https://www.youtube.com/@M24VC)** — 影片與實作分享 / videos and walkthroughs.

<p align="center"><sub>打造有用的東西，衡量它，然後交付。 · Build useful things. Measure them. Ship them.</sub></p>
