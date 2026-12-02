---
id: ch06-l08
title: STP 家族大亂鬥：從 50 秒到幾秒的 Rapid STP
days: [22]
videos: [EpazNsLlPps]
exam: [2.5, 2.5.a, 2.5.b]
xp: 10
---

## 故事鉤子

封包城市政廳的某條光纖被挖土機挖斷，備援線路雖然在，卻讓全城網路停擺了將近一分鐘。Rooty 看著監視器上的倒數計時，皺眉：「max age 20、Listening 15、Learning 15……五十秒。現代城市等不起。」Switchy 舉手：「老大，聽說有個新版 STP，會先**握手**再放行，不用傻等計時器！」

## 比喻

- **802.1D（classic STP）** 像**固定紅綠燈**：不管路上有沒有車，每個階段都要等滿秒數才能換燈，保證安全，但很慢。
- **RSTP（Rapid STP）** 像**路口警察用對講機協調**：兩個路口先問「你那邊沒車吧？」「沒有，你過」，確認安全就立刻放行，不必等燈。

> 比喻在此為止：RSTP 的協調是交換器之間交換 BPDU 完成的，不是靠「看路上有沒有車」；而且它只在特定連線類型（point-to-point、edge）才能快速轉換，下一個 lesson 會看到。紅綠燈與警察也不會有 proposal 旗標或 Bridge ID。

## 正式說明

### 先把 STP 版本分清楚

| 版本 | 標準 or Cisco | 每個 VLAN 一個 instance？ | 重點 |
|---|---|---|---|
| **STP** 802.1D | IEEE 標準 | 否（全部 VLAN 共用一個 instance） | 最原始；不能做 VLAN 負載平衡；收斂慢 |
| **PVST+** | Cisco | **是** | 802.1D 的 Cisco 升級版；每個 VLAN 一個 STP instance，可做 load balancing |
| **RSTP** 802.1w | IEEE 標準 | 否 | 快很多；但只有一個 instance，不能 load balance |
| **Rapid PVST+** | Cisco | **是** | 802.1w 的 Cisco 升級版；快 + 每 VLAN 一個 instance。**考綱指定的版本** |
| **MSTP** 802.1s | IEEE 標準 | 把多個 VLAN **分組**成幾個 instance | 大型網路好管理；Cisco 沒有自己的版本，直接跑 802.1s |

- 預設因機型而異：Catalyst 2960 的官方文件寫預設是 PVST+；較新的 Catalyst 9000 系列文件則提到預設 rapid-pvst。實際以 `show spanning-tree` 為準。
- IEEE 標準的演進：802.1w（RSTP）後來併入 802.1D-2004，802.1s（MSTP）併入 802.1Q-2003；考試仍用 802.1w、802.1s 這些名字。
- PVST（沒有 +）只支援 ISL trunk encapsulation，現在大家都用 dot1q，所以略過。
- MSTP 在 CCNA 只需知道概念：把 VLAN 1–100 放 instance 1、101–200 放 instance 2，只要為兩個 instance 設 primary/secondary root，比逐 VLAN 設定省事。

### RSTP 與 STP 的「相同」之處

RSTP 是 STP 的「進化（evolution）」而不是革命：

- 目的相同：**封鎖特定埠以防 Layer 2 loop**。
- **選 root bridge** 規則相同：Bridge ID 最小者當選。
- **選 root port** 規則相同：最低 root cost → 鄰居 Bridge ID → 鄰居 Port ID。
- **選 designated port** 規則相同：該段上 root cost 較低者；平手比 Bridge ID。

### RSTP 與 STP 的「不同」之處

**1. 更快：握手取代計時器**

802.1D 靠 timer（20 + 15 + 15 秒）確保安全；RSTP 的核心是**橋與橋之間的握手機制**（proposal / agreement）：

- 新的 designated port 向對面送出帶 **proposal** 旗標的 BPDU，問「我可以立刻 forwarding 嗎？」
- 對面確認後回送帶 **agreement** 旗標的 BPDU，雙方就能立刻轉成 forwarding，不必等 timer。
- 握手從 root 往樹的末端一路傳下去；若握手失敗（例如對面是不會握手的舊交換器），該埠會退回 802.1D 的 Listening → Learning 流程。

CCNA 不要求你背握手細節，知道「用協商取代計時器」即可。

**2. 三種狀態（原本五種）**

| 802.1D 狀態 | RSTP 狀態 |
|---|---|
| Disabled、Blocking、Listening | **Discarding** |
| Learning | **Learning** |
| Forwarding | **Forwarding** |

- Listening 狀態**不再使用**；Disabled（shutdown）與 Blocking 合併成 Discarding。
- 標準與 Cisco 文件把 802.1D 的 Disabled 對應到 Discarding；但被 `shutdown` 的埠不會出現在 `show spanning-tree` 的埠清單裡，所以不要期待在輸出中看到它。

**3. 四種 port role（原本三種）**

| Role | 說明 |
|---|---|
| **Root** | 不變：通往 root 的最低 cost 埠；root bridge 沒有 root port |
| **Designated** | 不變：該 segment（collision domain）上送出最好 BPDU 的埠，每 segment 只有一個 |
| **Alternate** | 原 non-designated 的主要情況：Discarding，從**另一台交換器**收到 superior BPDU。像 root port 的備胎，root port 壞了可**立刻**接手，不經過過渡狀態 |
| **Backup** | Discarding，從**同一台交換器的另一個介面**收到 superior BPDU（該交換器自己的 designated port 送出的）。需要同一台交換器的兩個介面在同一個 collision domain（例如都接到同一個 hub），是 designated port 的備胎；實務上很少見 |

**4. 更新的 cost（Long path cost）**

Cisco 交換器預設使用**短 cost**（802.1D 舊值）；要改用長 cost 需設定 `spanning-tree pathcost method long`（以官方文件與你的平台為準）。考試上兩張表都要會讀。

| 速度 | 802.1D 短 cost | RSTP 長 cost |
|---|---|---|
| 10 Mbps | 100 | 2,000,000 |
| 100 Mbps | 19 | 200,000 |
| 1 Gbps | 4 | 20,000 |
| 10 Gbps | 2 | 2,000 |
| 100 Gbps | 無 | 200 |
| 1 Tbps | 無 | 20 |

- 短 cost 只定義到 10 Gbps；長 cost 讓更高速度也能區分。兩種 cost 的對照表兩個都要記。
- 表上以外的更高速度數值以官方文件為準，考試極少考。

**5. BPDU 的改變**

- **Protocol version**：STP = 0；RSTP = **2**。（BPDU type 也是 2。）
- BPDU 的 flags 欄位：802.1D 只用 2 個 bit（topology change 與其 ack），RSTP 用滿 8 個 bit（拿來標示 port role、state 與握手的 proposal／agreement）。
- **所有交換器都產生 BPDU**，從自己的 designated port 送出；802.1D 只有 root 產生，其他人轉送。

**6. 更快偵測失聯**

- 802.1D：等 max age（10 個 hello = 20 秒）才認定上游斷了。
- RSTP：Cisco 文件寫「連續漏 3 個 hello（預設 3 × 2 秒 = 6 秒）就認定與鄰居失聯」，alternate port 可立即接手，不必再等 max age。（拓樸改變時 MAC 表的清除規則是另一個機制，本課不展開。）

**7. 把 STP 的選配功能內建了**

| 802.1D 選配功能 | 作用 | RSTP 內建？ |
|---|---|---|
| **UplinkFast** | root port 壞了，blocking 埠立刻接手 | 是（alternate port 機制） |
| **BackboneFast** | 間接失效時加速 max age 到期 | 是 |
| **PortFast** | 終端埠直接 forwarding | 是（edge port） |

UplinkFast、BackboneFast 不在考綱，知道**名字與目的（讓 blocking/discarding 埠不用等就轉 forwarding）**就好；Cisco 文件寫明 RSTP 在多數情況下不需額外設定就勝過這些 Cisco 專有擴充。「哪些 802.1D 選配功能被內建到 RSTP」是常見的題型（教學影片提到）。注意 **Root Guard、BPDU Guard、Loop Guard 不是被內建的功能**，仍要手動設定（它們在 Rapid PVST+ 下同樣有效）。

補充：Rapid PVST+ 讓網路中每個 VLAN 各自選 root（與上一課 PVST+ 相同的 per-VLAN 觀念），只是收斂機制改為 RSTP。

### 與舊版相容

RSTP 與 classic STP **可以共存**：接到舊交換器的那個介面會退回 classic STP 模式（用舊計時器與 Blocking → Listening → Learning → Forwarding），其他介面仍是 RSTP。

## 指令與輸出

```
SW3(config)#spanning-tree mode rapid-pvst
SW3(config)#end
SW3#show spanning-tree

VLAN0001
  Spanning tree enabled protocol rstp
  Root ID    Priority    32769
             Address     0001.4A3B.2C11
             Cost        19
             Port        1 (FastEthernet0/1)
             Hello Time   2 sec  Max Age 20 sec  Forward Delay 15 sec
  ...
```

- classic STP / PVST+ 顯示 `protocol ieee`；Rapid PVST+ 顯示 **`protocol rstp`**（雖然寫 rstp，跑的其實是 Cisco 的 Rapid PVST+）。
- `show spanning-tree` 的 Sts 欄位在 RSTP 下**仍然寫 BLK**，但意思是 Discarding。

## 考試會怎麼考

1. 「哪個 STP 版本在每個 VLAN 跑獨立 instance、而且收斂快？」→ **Rapid PVST+**。802.1w 沒有 per-VLAN，所以不能 load balance。
2. RSTP 的狀態有 3 個：**Discarding、Learning、Forwarding**；角色有 4 個：**Root、Designated、Alternate、Backup**。
3. **BPDU protocol version**：STP 0、RSTP 2。
4. 「所有交換器都送 BPDU」是 RSTP 與 STP 的重要差異。
5. **陷阱**：Alternate 與 Backup 都是 Discarding；差別是 superior BPDU 來自**別台**（Alternate）還是**同一台**（Backup）。
6. **陷阱**：UplinkFast、BackboneFast、PortFast 內建於 RSTP；Root Guard、BPDU Guard、Loop Guard **不是**。

## Exam Keywords

| English term | 中文 | Definition |
|---|---|---|
| Rapid PVST+ | 快速每 VLAN 擴展樹 | Cisco implementation of 802.1w that runs one RSTP instance per VLAN. |
| RSTP (802.1w) | 快速擴展樹協定 | IEEE standard that converges faster than 802.1D by using a handshake instead of timers. |
| MSTP (802.1s) | 多重擴展樹 | IEEE standard that maps multiple VLANs to a smaller number of STP instances. |
| Discarding | 丟棄狀態 | RSTP state that combines the 802.1D disabled, blocking and listening states. |
| Alternate port | 替代埠 | A discarding port that receives a superior BPDU from another switch. It is a backup path to the root. |
| Backup port | 備份埠 | A discarding port that receives a superior BPDU from its own switch. It backs up a designated port. |
| Proposal / Agreement | 提議／同意 | BPDU handshake flags that let RSTP ports move to forwarding without timers. |
| UplinkFast / BackboneFast | 上行快速／骨幹快速 | 802.1D optional features whose functions are built into RSTP. |

## 記憶口訣

「RSTP：三態四角，版本二，人人送 BPDU；漏三個（6 秒）就判死，握手代替等計時器。」
「三態：Discarding、Learning、Forwarding；四角：Root、Designated、Alternate、Backup。」

## Check-in

**Q1.** Which version is the Cisco enhancement of 802.1w and runs a separate spanning-tree instance for each VLAN?
A. 802.1D　B. PVST+　C. 802.1w　D. Rapid PVST+　E. 802.1s

**Q2.** Which three 802.1D optional features have their functions built into RSTP? (Choose three.)
A. Root Guard　B. PortFast　C. BPDU Guard　D. UplinkFast　E. BackboneFast　F. Loop Guard

**Q3.** A port in Rapid PVST+ is in the discarding state. It received a superior BPDU from another interface on the same switch. What is the role of this port?
A. Root port　B. Designated port　C. Alternate port　D. Backup port

<!-- AI-ONLY -->
**Q1 答案：D。** 中文大意：哪個版本是 802.1w 的 Cisco 加強版、每個 VLAN 一個 instance？Rapid PVST+。A 是原始 STP；B 是 802.1D 的 Cisco 版（慢）；C 是 IEEE 標準但單一 instance；E（MSTP）是把多個 VLAN 分組成幾個 instance。
**Q2 答案：B、D、E。** 中文大意：哪三個 802.1D 選配功能已內建在 RSTP？PortFast（edge port）、UplinkFast、BackboneFast。Root Guard、BPDU Guard、Loop Guard 是另外要手動設定的保護功能，在 Rapid PVST+ 下仍然可用。
**Q3 答案：D。** 中文大意：Discarding 且 superior BPDU 來自同一台交換器的另一個介面，是什麼角色？Backup port。若來自另一台交換器則是 Alternate（C）；A、B 的埠是 forwarding 路徑上的角色，不會因此被 discard。
答錯補救：請玩家說出「Alternate 來自別人、Backup 來自自己」。
<!-- /AI-ONLY -->

## 來源

- Cisco, Understand Rapid Spanning Tree Protocol (802.1w)：RSTP 是 802.1D 的進化、port roles／states 對照（Disabled／Blocking／Listening → Discarding）、proposal／agreement、3 個 hello 失聯判斷、RSTP 勝過 UplinkFast／BackboneFast 等專有擴充。 https://www.cisco.com/c/en/us/support/docs/lan-switching/spanning-tree-protocol/24062-146.html
- Cisco Catalyst 2960 Software Configuration Guide（預設 PVST+）— https://www.manualsonline.com/manuals/mfg/cisco_systems/2960_12.html?p=285
- Cisco, Troubleshoot Layer 2 Loops on Catalyst 9000（預設 rapid-PVST）— https://www.cisco.com/c/en/us/support/docs/switches/catalyst-9200-series-switches/221191-troubleshoot-layer-2-loops.html
- 考綱 2.5.a／2.5.b：CCNA 200-301 Official Cert Guide 章節 — https://www.oreilly.com/library/view/ccna-200-301-official/9780138229856/ch10.xhtml
- 逐字稿：Day 22（EpazNsLlPps）：版本比較、長／短 cost、BPDU version、Flags。
- 未能逐條查證（沿用逐字稿與常見教材）：802.1w 併入 802.1D-2004、802.1s 併入 802.1Q-2003 的標準演進說法（未取得 IEEE 原文）、BPDU protocol version 0／2 與 type 數值（IEEE 802.1D-2004 未取得原文）、flags 欄位的 bit 用法、各速度的 cost 表（與 Cisco 文件通行表一致，但未逐格對頁）、`pathcost method long` 的預設與平台差異、1 Tbps 以上的 cost。
