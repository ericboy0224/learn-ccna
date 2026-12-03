---
id: ch07-boss
chapter: ch07
boss_name: 骨幹大塞車：動態路由高速公路總檢定
xp: 50
badge: 動態路由調度官
---

# 第 7 章 Boss 戰：動態路由高速公路總檢定

```
╔═ 第 7 章 BOSS 戰 · 骨幹大塞車 ═╗
   四關連續情境：選路與浮動備援 + EIGRP Variance + OSPF DR/Cost + OSPF 深度排錯與 LSA
```

## 劇情開場

叮！封包城的城際高速公路今天同時啟用三套動態系統——老城區的 RIPv2、分公司的 EIGRP，以及貫穿全城的 OSPFv2 核心骨幹！偏偏就在通車典禮前十分鐘，調度中心警報四起：封包走錯出口、備援路由把主路由蓋掉、Gigabit 光纖竟然跟百兆老線平分流量、骨幹鄰居卡死在 `EXSTART` 還有 `FULL` 卻學不到路！

Rooty 把總控台交給你：「四關連過，涵蓋整章精華。特別是 OSPF——那是 CCNA 動態路由的重頭戲。答對至少 5/6 題，高速公路調度權正式移交給你。」

> **規則**：全英文題目與選項（模擬 CCNA 考場實戰），共 4 關（總計 6 小題）。答對至少 5/6 題即通關，獲得徽章「**動態路由調度官**」與 +50 XP！

---

```
 ISP ──(static default)── R2 ──X── R1
                           │
                           Y        [ R1 ]──┐
                           │                ├── 共用 Ethernet 網段（DR = R1）
                          R3 ───────────────┤
                                     [ R4 ]─┘
```
（示意圖：Stage 1–3 是獨立的情境片段；Stage 4 的鏈路 X（R1–R2）、Y（R2–R3）如上，R1、R3、R4 共用一個 Ethernet 廣播網段。）

## Stage 1：選路鐵律與浮動備援（Longest Prefix Match + AD）

核心路由器 R1 的路由表與設定片段如下：

```
O    10.50.0.0/16 [110/20] via 10.0.12.2, GigabitEthernet0/0
D    10.50.8.0/22 [90/28672] via 10.0.13.2, GigabitEthernet0/1
R    10.50.10.0/24 [120/2] via 10.0.14.2, GigabitEthernet0/2
```

同時工程師想為 OSPF 學到的另一條路由 `192.168.90.0/24` 加一條繞行 ISP 的浮動靜態備援路由，卻下成 `ip route 192.168.90.0 255.255.255.0 203.0.113.1 100`。

**Stage 1 — Q1.** Which next hop does R1 choose for destination `10.50.10.55`, AND what problem did the engineer introduce with the backup route `... 203.0.113.1 100`?
- A. `10.0.13.2` (EIGRP has the lowest AD); AD 100 is too high for OSPF failover
- B. `10.0.14.2` (RIP `/24` wins by longest prefix match); AD `100` is LOWER than OSPF (`110`), so the backup static route immediately replaces the primary OSPF route during normal operation
- C. `10.0.12.2` (OSPF wins by metric); AD `100` is valid for OSPF backup
- D. `10.0.14.2` (RIP); AD `100` causes ECMP with OSPF

<!-- AI-ONLY -->
**Stage 1 Q1 答案：B。**
中文大意：目的 `10.50.10.55` 會走哪個下一跳？另外備援靜態路由設 AD `100` 造成什麼問題？
解析：選路第一輪永遠看 **Longest Prefix Match**：`/24` 最具體，所以走 RIP（`10.0.14.2`）。浮動靜態備援 OSPF（AD 110）必須設 **> 110**（例如 `111`），設 `100` 反而比 OSPF 優先，會平常就把 OSPF 擠出路由表！
<!-- /AI-ONLY -->

---

## Stage 2：EIGRP 不等成本分流審核（Feasibility Condition + Variance）

分公司跑 EIGRP AS 100，`show ip eigrp topology all-links` 針對 `172.20.1.0/24` 顯示三條候選路徑：
- Path A (via R2): `FD = 30000`, `RD = 25000`（Successor）
- Path B (via R3): `FD = 50000`, `RD = 28000`
- Path C (via R4): `FD = 45000`, `RD = 32000`

**Stage 2 — Q2.** If an engineer configures `variance 2` on R1, which paths will be installed in R1's IP routing table for `172.20.1.0/24`?
- A. Path A, Path B, and Path C (all have FD ≤ 60000)
- B. Path A and Path B only (Path B's `RD 28000 < 30000` qualifies as a Feasible Successor and `50000 ≤ 60000`; Path C's `RD 32000 ≥ 30000` fails the Feasibility Condition)
- C. Path A and Path C only (Path C has a lower FD than Path B)
- D. Path A only (`variance 2` does not include Path B)

<!-- AI-ONLY -->
**Stage 2 Q2 答案：B。**
中文大意：Successor FD = `30000`，設 `variance 2`（上限 `60000`）後，Path B（FD 50000 / RD 28000）與 Path C（FD 45000 / RD 32000）誰會被裝進路由表？
解析：唯有滿足 **Feasibility Condition（`RD < Successor FD`）** 的 Feasible Successor 才能參加 `variance` 分流！Path B 的 `RD 28000 < 30000` 且 `50000 ≤ 60000`（入選）；Path C 雖然 FD 較小，但 `RD 32000 ≥ 30000` 不保證無迴圈，絕不入選！
<!-- /AI-ONLY -->

---

## Stage 3：OSPF 參考頻寬與 DR/BDR 選舉

核心廣播乙太網段上共有 4 台路由器（R1–R4），全都在 Area 0：
- 剛開機完成選舉時，R4（`RID 4.4.4.4`, `priority 1`）成為 DR，R3（`RID 3.3.3.3`, `priority 1`）成為 BDR。
- 隨後工程師在 R1（`RID 1.1.1.1`）的該介面輸入 `ip ospf priority 255`，卻發現 `show ip ospf neighbor` 裡 DR 依然是 R4！
- 此外，R1 到目的地有兩條路：一條走 2 跳 GigabitEthernet，另一條走 2 跳 FastEthernet，目前卻出現 ECMP 平分流量。

**Stage 3 — Q3.** Why is R4 still the DR after R1's interface priority was raised to `255`, and how can R1 immediately take over as DR?
- A. Priority `255` disables DR election; change it to `0`
- B. OSPF DR/BDR election is non-preemptive; R1 will not take over until the current DR/BDR fail or OSPF processes are reset with `clear ip ospf process`
- C. Router ID always overrides interface priority in OSPF
- D. Ethernet links do not elect a DR/BDR

**Stage 3 — Q4.** Why is OSPF load-balancing equally across a 2-hop `GigabitEthernet` path and a 2-hop `FastEthernet` path, and what is the recommended fix?
- A. Default `auto-cost reference-bandwidth` is `100 Mbps`, so both FastEthernet and GigabitEthernet calculate to Cost `1`; configure a higher `auto-cost reference-bandwidth` (such as `10000` or `100000` Mbps) consistently on ALL OSPF routers
- B. OSPF uses hop count like RIP; switch to RIPv2
- C. Configure `variance 2` under `router ospf`
- D. Lower the GigabitEthernet interface `bandwidth` to `100` kbps

<!-- AI-ONLY -->
**Stage 3 Q3 答案：B。**
中文大意：把 R1 priority 調成 255 後為何 DR 還是 R4？怎麼讓 R1 立刻接任 DR？
解析：OSPF DR/BDR 選舉為**非搶佔式（non-preemptive）**，調整 priority 後不會立刻換人，必須等現任 DR/BDR 失效或執行 **`clear ip ospf process`** 重置重選。（A 錯，priority `0` 才是不參選。）

**Stage 3 Q4 答案：A。**
中文大意：為何 OSPF 讓 2 跳 Gigabit 與 2 跳 FastEthernet 做 ECMP？最佳修法為何？
解析：預設參考頻寬只有 **100 Mbps**，FE（`100/100=1`）與 GE（`100/1000=0.1→1`）算出相同 Cost 1！標準做法是在**所有 OSPF 路由器**一致調高 `auto-cost reference-bandwidth`（單位 Mbps，如 `10000` 或 `100000`）。
<!-- /AI-ONLY -->

---

## Stage 4：OSPF 終極排錯與 LSA 判讀

最後一關！兩條骨幹鏈路同時異常，你在核心檢視到以下現象：
- **鏈路 X（R1 `G0/0` ↔ R2 `G0/0`）**：`show ip ospf neighbor` 顯示鄰居持續卡在 **`EXSTART`**。
- **鏈路 Y（R2 `G0/1` ↔ R3 `G0/0`）**：`show ip ospf neighbor` 顯示 **`FULL`**，但 R2 的路由表就是學不到 R3 後方的任何子網；檢查介面發現 R2 為 `BROADCAST`，R3 為 `POINT_TO_POINT`。
- 修好後，整個單一 Area 0 共有 4 台路由器，其中**只有 1 個**多點存取 Ethernet 廣播網段（Broadcast，DR = R1）；其餘所有鏈路（含修好後的鏈路 X、Y）都已設為 `ip ospf network point-to-point`。另有 1 台連往 ISP 並已設定靜態預設路由＋`default-information originate` 的 ASBR（R2）。

**Stage 4 — Q5.** Which pair correctly identifies the root causes of Link X (`EXSTART`) and Link Y (`FULL` with missing routes)?
- A. Link X = OSPF Process ID mismatch; Link Y = Hello/Dead timer mismatch
- B. Link X = IP MTU mismatch; Link Y = OSPF network type mismatch (Broadcast vs. Point-to-Point have matching 10/40 timers so they reach `FULL`, but SPF fails to install routes)
- C. Link X = Duplicate Router ID; Link Y = `passive-interface` enabled
- D. Link X = Area ID mismatch; Link Y = Missing `auto-cost reference-bandwidth`

**Stage 4 — Q6.** Once both links are fixed, how many **Type 1 (Router)**, **Type 2 (Network)**, and **Type 5 (AS External)** LSAs appear in `show ip ospf database` on any router in Area 0?
- A. Type 1 = `4`, Type 2 = `1`, Type 5 = `1`
- B. Type 1 = `4`, Type 2 = `4`, Type 5 = `1`
- C. Type 1 = `1`, Type 2 = `1`, Type 5 = `4`
- D. Type 1 = `4`, Type 2 = `0`, Type 5 = `0`

<!-- AI-ONLY -->
**Stage 4 Q5 答案：B。**
中文大意：鏈路 X 卡在 `EXSTART` 與鏈路 Y 呈現 `FULL` 卻沒路由，各自的根因為何？
解析：口訣「**卡 ExStart 看 MTU，FULL 沒路看類型**」！鏈路 X 是 **IP MTU 不一致**；鏈路 Y 是 **Broadcast vs. Point-to-Point 網路類型不一致**（兩者同為 10/40 timer 所以進 `FULL`，但 SPF 算不出路由）。

**Stage 4 Q6 答案：A。**
中文大意：修好後 Area 0 內有 4 台路由器、1 個多點廣播網段（DR=R1）、1 台通告預設路由的 ASBR（R2），`show ip ospf database` 有幾筆 Type 1、2、5？
解析：每台路由器 1 筆 Type 1（**4** 筆）；1 個多點廣播網段的 DR 產生 1 筆 Type 2（**1** 筆）；1 台 ASBR 通告 `0.0.0.0/0` 產生 1 筆 Type 5（**1** 筆）。

### Boss 戰結算與第 8 章伏筆

- **通過條件**：答對 5/6 題以上。
  - **全對（6/6）**：+50 XP，獲得徽章「**動態路由調度官**」。Rooty 拍拍你肩膀：「RIP、EIGRP、OSPF 全部打通，高速公路交給你調度，還行。」
  - **5/6**：+50 XP，獲得徽章，並將錯題對應主題記錄至 `.player/progress.yaml` 的 `weak_topics`。
  - **4/6 以下**：Boss 未擊敗，建議複習 `cheatsheet.md` 與對應 OSPF 課程後再戰，並記錄弱點主題。
- **通關劇情（引導進入第 8 章）**：
  高速公路全線綠燈！但還沒來得及喘口氣，商業區就打來緊急電話：「路由器間的路通了，可是**我們這棟樓的唯一閘道器斷電了**！而且地政局說 IPv4 地址也要發完了！」Rooty 翻開下一章地圖：「準備進第 8 章——**備援與 IPv6 新城**（HSRP、TCP/UDP、IPv6）。」
<!-- /AI-ONLY -->
