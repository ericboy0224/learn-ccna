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
| 3.1 | Interpret the components of routing table（含 routing protocol code、AD、metric） | 01–04 |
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

## 來源影片

| Day | YouTube ID |
|---|---|
| 24 | `xSTgb8JLkvs`、`KuKC0G3LZc8` |
| 25 | `N8PiZDld6Zc`、`ffnJ5oBIObY` |
| 26 | `pvuaoJ9YzoI`、`LeLRWjfylcs` |
| 27 | `VtzfTA21ht0`、`UEyQW-EcnY8` |
| 28 | `3ew26ujkiDI`、`Goekjm3bK5o` |

## 預估時間

- 只看教材（12 課 + 測驗）：約 3.5–4.5 小時
- 加上四個挑戰（含 OSPF 排錯與 Packet Tracer 實作）與 Boss：約 7–8.5 小時

## 前置章節

- **ch03 路由十字路口**：靜態路由與路由表閱讀基礎。
- **ch04 子網道場**：VLSM 與遮罩換算（`network` 指令 wildcard mask 基礎）。

## 事實查核紀錄

**獨立複審日期**：2026-12-03（由另一個模型複審初稿；初稿作者的自查表已被取代，其中「PT 指令經 WebSearch 確認支援」一項經複查**不成立**，已更正）。方法：WebSearch 對照 Cisco 官方文件／Cisco Community／RFC 相關摘要與教科書章節；所有計算與 IP 規劃用 `python3 -I`（`ipaddress`）腳本驗算（腳本在複審 scratchpad，不在章節目錄）。環境限制：cisco.com、rfc-editor.org 無法直接開啟，只能用搜尋摘要，故下列「已確認」多為摘要層級。

### 已修正的錯誤與不實／無依據宣稱（共 13 處）

| # | 位置 | 問題 | 修正 |
|---|---|---|---|
| 1 | `lessons/04` frontmatter | `exam: [3.4]` 錯：3.4 是 OSPFv2，EIGRP 不在 v1.1 條目內 | 改 `[3.1, 3.2]`，並加考綱提醒（EIGRP／RIP 屬「相關主題」） |
| 2 | `lessons/03` | 稱 RIP 的 `default-information originate` 需本機已有預設路由、下錯台「無效」；搜尋結果顯示 IOS 上 RIP 版本不需要 | 改寫說明與考點，並對比 OSPF 的前提 |
| 3 | `lessons/06` | 「ABR 建議最多連 2 個 area」查無依據（Cisco 設計指南明言無固定數字） | 刪除 |
| 4 | `lessons/07` vs `08`/`09` | 同一台 R1 的 DR/BDR 輸出前後矛盾 | 統一為 R1 在 Fa1/0 為 BDR（鄰居為 DR） |
| 5 | `lessons/05`、`cheatsheet` | 初稿聲稱「依 Cisco 官方文件」variance 為 `≤`；搜尋結果顯示 Cisco 文件／社群對邊界寫法不一 | 改「不超過」並註明邊界依文件而異，題目皆避開邊界 |
| 6 | `lessons/11`、`quiz` Q13 與解析、`challenges/03` | 「network type 不一致→一方期待 Type 2 LSA」的機制為推測；OSPF 封包不帶 network type，「FULL 但缺路由」為常見現象但實驗回報有出入 | 改為「典型現象」，移除未證實的機制細節 |
| 7 | `lessons/11`、`challenges/03` 來源 | 把 Cisco 13685-13 標成「Network Type mismatch」文件；該文件實為「Understand OSPF Neighbor States」 | 更正標題，另列 Cisco Community／第三方來源並註明非正式規格 |
| 8 | `challenges/01` 故障表 | 稱 next hop 寫成 203.0.113.5 路由「不會安裝」；R1 有預設路由，會遞迴解析而走 ISP B | 改為真實行為 |
| 9 | `challenges/02` 故障表 | 一列文字混亂（`0.0.0.255`／`255.255.255.0` 自相矛盾） | 重寫 |
| 10 | `challenges/03` F2 | MTU 不一致時兩端狀態不一定同為 EXSTART | 註明較小 MTU 端為 EXSTART、另一端可能 EXCHANGE |
| 11 | `challenges/04`（pt-lab） | 缺線材種類；AI-ONLY 缺完整設定與預期輸出；以 `show ip ospf interface brief` 為唯一驗收（PT 7.x 回報不支援）；來源行無 URL 且宣稱已確認 | 補線材表、完整四台設定、預期輸出、常見錯誤、版本提醒與替代指令，來源改為誠實註記 |
| 12 | `quiz.md` | 缺 `[topic-tag] [難度]`；CLI 輸出判讀題不足 3 題；Q13 只用文字敘述 | 補標籤；Q12、Q13 改附 `show` 輸出（連同 Q1、Q11 共 4 題） |
| 13 | `boss.md` Stage 4 Q6 | 未說明其餘 Ethernet 鏈路類型，Type 2 LSA 數量有歧義 | 明寫其餘鏈路為 point-to-point，並補示意圖 |

另補：`cheatsheet.md` 加「考前 10 秒檢查」。

### 已確認（搜尋摘要或標準答案層級）

- 考綱 3.4 與 3.4.a–d 子項（neighbor adjacencies、point-to-point、broadcast DR/BDR、router ID）；3.1–3.5 編號（教科書章節摘要）。
- Cisco RIP 預設計時器 30／180／180／240（`timers basic` 指令參考）；RIP metric、hop 15/16、UDP 520、`224.0.0.9` 為 RFC 2453 常識，摘要層級。
- EIGRP Classic Metric 公式、K1=K3=1、延遲單位（FE 100 µs、GE 10 µs、Loopback 5000 µs）與 28672／28416／30976／130816／156416 全部以腳本重算吻合（另有 Cisco Community 的 156160 案例互證）；feasibility condition 與「不合格路徑不受 variance 影響」（Cisco 文件摘要）。
- OSPF 預設參考頻寬 100 Mbps、cost 公式、`ip ospf cost` 覆蓋、FE/GE/10GE 皆為 1；OSPF 狀態（含 NBMA Attempt）依 Cisco「Understand OSPF Neighbor States」摘要；MTU 不符導致 ExStart/Exchange，`ip ospf mtu-ignore` 非建議作法（Cisco TechNote 摘要）。
- 全部 wildcard、subnet、cost 驗算與 `challenges/04` IP 規劃（10.0.123.0/29、203.0.113.0/30、兩個 /24）、`challenges/01` 四個 /30、quiz Q1／Q6／Q7／Q10 答案鍵，皆以 `python3 -I` 驗算無誤。
- 12 課、4 挑戰、15 題測驗、6 小題 Boss 的答案鍵逐題複核，皆唯一且正確。

### 仍未能驗證（請以官方文件／實機為準）

- OSPF `Loopback` 預設 cost 1（Cisco IOS 慣例，搜尋未找到 Cisco 官方原文）。
- RIP／EIGRP／OSPF `maximum-paths` 預設 4（`show ip protocols` 範例有顯示，但搜尋未找到明文預設值；OSPF 在部分 IOS-XE 版本預設不同）。
- 「EIGRP 是唯一支援 unequal-cost load balancing 的 IGP」（教科書通說，未取得官方原文）。
- Packet Tracer 2911 對 `ip ospf priority`、`clear ip ospf process`、`ip ospf network point-to-point`、`default-information originate` 的支援，以及 `show ip ospf interface brief` 的版本差異：搜尋**無法確認**，`challenges/04` 已加提醒與替代指令。
- 所有 `show` 輸出（Age、Seq#、Dead Time 等）為依 IOS 15.x 格式的教學模擬，未在實機或 Packet Tracer 現場執行；Broadcast／P2P 類型不一致的實際結果依 IOS 版本可能不同。
- RFC 2328 LSRefreshTime 1800 s／MaxAge 3600 s、DR 只在有鄰接時產生 Type 2、LSA Type 1–5 的泛洪範圍：憑標準知識，搜尋未直接回傳 RFC 原文。
- 個人路徑、email、競品課程名稱檢查（grep）通過。
