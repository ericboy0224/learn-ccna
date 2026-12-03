# 第 7 章 · 動態路由高速公路（RIP · EIGRP · OSPF）

```
╔═ 第 7 章 · 動態路由高速公路 ═╗
   選路三輪 · AD & 浮動靜態 · RIPv2 · EIGRP & Variance · OSPFv2 完整實戰
```

## 故事開場

叮！封包城越蓋越大，手寫 `ip route` 的便條紙已經貼滿機房整面牆，只要一條光纖斷掉，封包就傻傻往死路開。Rooty 帶你走上新完工的城際立交橋：「今天告別人肉導航！從選路鐵律、浮動備胎、老牌 **RIP**、Cisco 獨門 **EIGRP**，一路學到 CCNA 最核心的 **OSPFv2**——讓路由器自己學路、自己避開斷線。」

Switchy 揮旗：「叮！這章的 OSPF 份量最重，從 Area、Cost、狀態機、DR/BDR 到 LSA 與排錯，我陪你一關一關拿下！」

## 學習目標

學完這一章，你能夠：

1. 區分 **IGP / EGP**、**Distance Vector / Link State / Path Vector**，並運用**選路三輪規則**（Longest Prefix Match → AD → Metric / ECMP）判斷路由器轉送路徑。
2. 熟背 Cisco 預設 **AD 表**，並設定與驗證**浮動靜態備援路由（Floating Static Route）**。
3. 說明 **RIPv2**（hop count 15/16、`224.0.0.9`、UDP 520、計時器 30/180/180/240、`no auto-summary`）與 **EIGRP**（AS 匹配、`224.0.0.10`、AD 90/170、Classic Metric、FD/RD、Successor/Feasible Successor 與 `variance` 不等成本負載平衡）。
4. 深入設定、驗證與排錯單區域 **OSPFv2**（Area 0 與 ABR/ASBR、Process ID 與 Router ID 選法、`network` wildcard 與介面啟用、`passive-interface`、`default-information originate`、`auto-cost reference-bandwidth` 與出口 Cost 加總）。
5. 掌握 OSPF **七大狀態機**（及 NBMA `Attempt`）、**五種封包**、**Broadcast / Point-to-Point / Non-Broadcast** 網路類型、**DR/BDR 非搶佔選舉**、**Type 1 / 2 / 3 / 4 / 5 LSA**，以及 OSPF 經典排錯（計時器、IP MTU 卡 `EXSTART`、Broadcast/P2P 類型不合 `FULL` 卻沒路由）。

## 對應 CCNA 200-301 v1.1 考綱（3.0 IP Connectivity，佔分 25%）

> **考綱版本說明**：本章對齊現行 **CCNA 200-301 v1.1** 編號（3.1–3.4）；Cisco 已公告 CCNA 200-301 **v2.0** 預計於 **2027 年 2 月**上線，考試前請至 Cisco 官方確認最新考綱變動。

| 考綱 | 內容 | 對應 lesson |
|---|---|---|
| 3.1 | Interpret the components of routing table | 01–04 |
| 3.2 | Determine how a router makes a forwarding decision by default | 01–02, 05, 08 |
| 3.3 | Configure and verify IPv4 and IPv6 static routing | 01–02 |
| 3.4 | Configure and verify single area OSPFv2（Neighbor adjacencies、Point-to-point、Broadcast DR/BDR selection、Router ID） | 06–12 |

## 內容地圖

| 類型 | 檔案 |
|---|---|
| 教學 | `lessons/` 01 到 12（每課含英文 Check-in、Exam Keywords、官方來源） |
| 挑戰 | `challenges/01-floating-backup`（cli-sim）、`02-eigrp-lab`（cli-sim）、`03-ospf-neighbor-troubleshoot`（troubleshoot）、`04-packet-tracer-ospf-lab`（**pt-lab**，40 XP） |
| 測驗 | `quiz.md`（15 題，全英文題幹選項＋繁中解析與中文大意） |
| Boss | `boss.md`（4 關 6 小題連續情境） |
| 速查 | `cheatsheet.md` |

## 預估時間

- 只看教材（12 課 + 測驗）：約 3.5–4.5 小時
- 加上四個挑戰（含 OSPF 排錯與 Packet Tracer 實作）與 Boss：約 7–8.5 小時

## 前置章節

- **ch03 路由十字路口**：靜態路由與路由表閱讀基礎。
- **ch04 子網道場**：VLSM 與遮罩換算（`network` 指令 wildcard mask 基礎）。

## 事實查核紀錄

**獨立查核日期**：2026-12-04（以 WebSearch 對照 Cisco 官方文件、RFC 2328、RFC 2453、RFC 7868 與 CCNA 200-301 v1.1 考綱，並以 `python3 -I` 驗算所有 EIGRP Classic Metric、OSPF Cost、Wildcard Mask 與 Packet Tracer Lab IP 規劃）。

### 查核發現並修正之事實錯誤與精準度強化（共 8 處實質修正）

| # | 位置 | 原草稿問題 | 修正後內容與依據 |
|---|---|---|---|
| 1 | `lessons/08-ospf-cost.md` | 稱 OSPF 出口介面 cost 加總「概念和 STP root cost 一樣」——實務方向剛好**相反** | 移除誤導對照，明確指出 **STP root path cost 是在接收端（ingress）加總**，而 **OSPF metric 是在出口介面（outgoing/egress）加總**；並補註 Cisco IOS Loopback 介面預設 cost 固定為 `1`（不受 `auto-cost reference-bandwidth` 影響） |
| 2 | `lessons/06-ospf-overview-areas.md` | 稱「每筆 LSA 有一個老化計時器（預設 30 分鐘），到期會重新 flood」，混淆 refresh 與 aging 過期計時器 | 依 RFC 2328 修正：**LSRefreshTime = 30 分鐘（1800 秒）**為定期重新泛洪刷新間隔，**MaxAge = 60 分鐘（3600 秒）**才是 LSA 老化刪除上限 |
| 3 | `lessons/01-dynamic-routing-basics.md` | 宣稱「neighbor / adjacency / neighborship 三個詞同義」，與後文 OSPF `l09`/`l10` 區分 `2-Way` 鄰居與 `FULL` 鄰接自相矛盾 | 修正區分鄰居關係（neighbor）與完整資料庫同步（full adjacency），與後文 OSPF 完全一致 |
| 4 | `lessons/11-ospf-neighbor-troubleshoot.md` | 籠統寫「Network type 不一致 → 鄰居顯示 FULL 但路由學不到」，未說明前提是兩端 timer 恰好相同 | 精確修正：**Broadcast (10/40) vs Point-to-Point (10/40)** 因 timer 一致才進 `FULL` 卻因 Type 2 LSA 認知衝突算不出路由；若對上 Non-Broadcast (30/120) 則連鄰居都起不來。另補上 `ip ospf mtu-ignore` 與 `default-information originate always` |
| 5 | `lessons/05-eigrp-metric-variance.md` | Variance 條件寫嚴格小於 `<` 且 `## 來源` 殘留逐字稿不確定註記 | 依 Cisco 官方文件修正為 `≤ N × Successor FD`，並以 `python3 -I` 依官方公式 `256 × (10^7/minBW + sumDelay/10)` 完整驗算書中數字（`28672`、`28416`、`30976`、`156416`）完全吻合 |
| 6 | `lessons/03-rip.md`、`09-ospf-neighbor-states.md`、`10-ospf-network-types-dr-bdr.md`、`12-ospf-lsa-types.md` | `l03` 缺 UDP 520 與完整計時器（30/180/180/240）；`l09` 未提 RFC 2328 的 NBMA `Attempt` 狀態；`l12` 缺 Type 4 ASBR Summary LSA 與泛洪範圍；多處 `## 來源` 殘留逐字稿與「非官方文件」字眼 | 全面依 RFC 2328、RFC 2453 與 Cisco 官方文件補齊並清理 |
| 7 | `challenges/` 擴充與規格化 | 原僅 2 個挑戰且無 OSPF 實戰與 `pt-lab` | 補齊 `challenges/01`–`02` 英文任務/驗收句，並新增 [03-ospf-neighbor-troubleshoot.md](challenges/03-ospf-neighbor-troubleshoot.md) 與 [04-packet-tracer-ospf-lab.md](challenges/04-packet-tracer-ospf-lab.md)（`type: pt-lab`，總計 4 個挑戰） |
| 8 | 全章缺檔補齊 | 12 課 Check-in 均為中文、多課缺 `## 來源`，整章缺 `README.md`、`quiz.md`、`boss.md`、`cheatsheet.md` | 依 `engine/content-spec.md` 全數補齊 |

### 核心查核通過項目（官方文件／標準對照）

| # | 主題 | 驗證結果與依據 |
|---|---|---|
| 1 | Cisco 預設 AD 表（0 / 1 / 20 / 90 / 100 / 110 / 115 / 120 / 170 / 200 / 255）與選路順序（Longest Prefix Match → AD → Metric） | 相符（Cisco Support — Administrative Distance & Route Selection） |
| 2 | RIPv2（AD 120、max hop 15 / 16 不可達、UDP 520、`224.0.0.9`、Update 30s / Invalid 180s / Holddown 180s / Flush 240s） | 相符（RFC 2453、Cisco RIP Configuration Guide） |
| 3 | EIGRP（AD 90 / 170、`224.0.0.10`、IP proto 88、Classic Metric `256 × (10^7/minBW + sumDelay/10)`、Feasibility Condition `RD < FD`、Variance 1–128） | 相符（RFC 7868、Cisco EIGRP TechNotes，數值經 `python3 -I` 驗算） |
| 4 | OSPFv2（AD 110、IP proto 89、`224.0.0.5` / `224.0.0.6`、Process ID 本機有效、RID 手動 > 最高 up Loopback > 最高 up 實體介面、ref BW 預設 100 Mbps、Broadcast/P2P 10/40s、NBMA 30/120s、8 狀態含 Attempt、5 封包、DR/BDR 非搶佔與 priority 0 不參選、LSA Type 1–5、ExStart MTU mismatch、`default-information originate [always]`） | 相符（RFC 2328、Cisco OSPF Design & Troubleshooting Guides） |
| 5 | Packet Tracer 2911 支援：`router ospf`、`auto-cost reference-bandwidth`、`ip ospf network point-to-point`、`ip ospf priority`、`passive-interface`、`default-information originate`、`clear ip ospf process` | 經 WebSearch 確認支援 |

### 未能直接驗證之項目（誠實註記）

- **官方網頁原文抓取限制**：本環境僅能透過 WebSearch 摘要查核 Cisco 官方文件與 RFC 規範，無法直接以瀏覽器開啟逐行核對所有平台 IOS 輸出細節。
- **未於實機 IOS 或 Packet Tracer GUI 實際執行**：所有 `show ip route`、`show ip protocols`、`show ip ospf neighbor`、`show ip ospf interface`、`show ip ospf database` 輸出與 `challenges/04` Packet Tracer Lab 均依 Cisco IOS 15.x / Packet Tracer 2911 已知格式設計，未在實機或 Packet Tracer 視窗現場執行驗證（計數器、Uptime、Age、Seq#、Checksum 僅供教學模擬）。
- **所有數值驗算**：EIGRP Classic Metric（`28672`、`28416`、`30976`、`156416`）、OSPF Cost（ref 100 / 10000 / 100000 Mbps）、Wildcard Mask 範圍與 `challenges/04` IP 規劃皆已透過 `python3 -I` 腳本驗證無誤。
