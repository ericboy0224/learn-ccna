---
id: ch06-l05
title: PVST+ 設定：指定 Root 與 VLAN 負載平衡
days: [21]
videos: [nWpldCc8msY, 5rpaeJNig2o]
exam: [2.5, 2.5.a]
xp: 10
---

## 故事鉤子

Switchy 發現：城裡最老舊、最慢的那台交換器，居然是全市的 root bridge，所有流量都要繞去找它。「STP 預設只看 MAC，它才不管誰比較強！」Rooty 遞給你鍵盤：「去，指定市長。還有，別讓備用路線整天閒著。」

## 比喻

PVST+ 就像一棟大樓**每一層樓（每個 VLAN）都可以選不同的管理員**：

- VLAN 10 的管理員（root）是 SW1，VLAN 20 的管理員是 SW2。
- 每層樓的人潮走的路線不同，被「封鎖」的備用通道也不同。
- 結果：所有通道都有人在用，不是 A 通道永遠擠爆、B 通道永遠閒置。這就是 **load balancing（負載平衡）**。

> 比喻在此為止：一棟大樓每層都有管理員只是類比；在 PVST+ 裡每個 VLAN 是一個獨立的 STP instance，不是物理樓層。

## 正式說明

### 先看 mode

```
SW1(config)#spanning-tree mode ?
  mst         Multiple spanning tree mode
  pvst        Per-Vlan spanning tree mode
  rapid-pvst  Per-Vlan rapid spanning tree mode
```

- `pvst`：Cisco 的 PVST+（classic 802.1D，每 VLAN 一個實例）——本 lesson 學的。
- `rapid-pvst`：Rapid PVST+（下一個 Day 學）。
- `mst`：Multiple STP，**不在 CCNA 範圍**。
- 預設 mode 依機型與版本不同：Catalyst 2960 系列的官方文件寫預設是 PVST+；較新的 Catalyst 9000 系列文件則提到預設為 rapid-pvst（細節以你的機型文件為準）。一律用 `show spanning-tree` 看實際是哪一種（`protocol ieee` = PVST+；`protocol rstp` = Rapid PVST+）。課堂上為了示範 classic 行為，用 `spanning-tree mode pvst` 切換。
- `spanning-tree mode` 是**全域**指令，影響整台交換器的所有 VLAN。

### 指定 Root Bridge

| 指令 | 效果 |
|---|---|
| `spanning-tree vlan N root primary` | 把 priority 設成 **24576**；若 24576 仍贏不了（網路上已有更低的 priority），則設成比目前最低者**再低 4096**（後半句的確切演算法以 Cisco 指令文件為準，常見教材與社群說法一致，但未在官方頁面逐字查到） |
| `spanning-tree vlan N root secondary` | 把 priority 設成 **28672**，當第二名備援 |
| `spanning-tree vlan N priority X` | 直接設值，X 必須是 **4096 的倍數** |

重點：
- **必須指定 VLAN**。PVST+ 的所有設定都是 per-VLAN。
- `root primary` 只是**幫你算數字的巨集（macro）**，寫進 running-config 的其實是 `spanning-tree vlan N priority 24576`（或比現任更低一格）。它只在**下指令的當下**計算一次：之後別台交換器改了 priority，這台不會自動跟著調整。
- priority 的合法值是 0–61440、**4096 的倍數**（因為 Bridge ID 的前 4 bit 是 priority，後 12 bit 是 VLAN ID，稱為 extended system ID）；`show` 看到的數字是 priority 加上 VLAN 編號（例如 24576 + 1 = 24577）。
- 為什麼要 secondary？Root 掛掉時，你要**自己決定接班人**，不要讓 MAC 最小的老舊交換器意外上位。

### Load balancing（以 VLAN 為單位）

```
VLAN 1：SW1 = primary，SW2 = secondary
VLAN 2：SW2 = primary，SW1 = secondary
```

```
SW1(config)#spanning-tree vlan 1 root primary
SW1(config)#spanning-tree vlan 2 root secondary

SW2(config)#spanning-tree vlan 1 root secondary
SW2(config)#spanning-tree vlan 2 root primary
```

兩個 VLAN 的 root 不同，被 blocking 的介面也就不同，每條線都有機會被某個 VLAN 用到。（前提是這些 VLAN 都在 trunk 上被允許；本 lesson 範例沿用課堂拓樸。）

### 改 cost 與 port priority（只需知道用途）

```
SW4(config)#interface f0/2
SW4(config-if)#spanning-tree vlan 1 cost 100
SW4(config-if)#exit
SW1(config)#interface f0/1
SW1(config-if)#spanning-tree vlan 1 port-priority 240
```

- `cost`（範圍 1 到 200,000,000）：主要影響 **root port 選擇**（也是 designated 的 tiebreaker）。
- `port-priority`：Port ID（預設 128，範圍 0–240、以 16 為單位）的前半，是最後一關 tiebreaker。**數字越小越優先**。
- 兩者都是 per-VLAN、設在介面底下。

### 實驗拓樸與結果（已用 `python3 -I` 腳本重新驗算角色與 blocking 埠）

4 台 FastEthernet 交換器：

| 連線 |
|---|
| SW1 F0/1 ─ SW3 F0/1 |
| SW1 F0/2 ─ SW4 F0/2 |
| SW1 F0/3 ─ SW2 F0/3 |
| SW2 F0/1 ─ SW4 F0/1 |
| SW2 F0/2 ─ SW3 F0/2 |

預設時 SW2 的 MAC 最小，是 root（各台 MAC 大小順序依課堂 lab 為 SW2 < SW3 < SW1 < SW4，無法由官方文件查證，視為本 lab 的給定條件）；被 blocking 的是 SW1 F0/1 與 SW4 F0/2。設定 SW1 為 VLAN 1 primary（SW2 為 secondary）之後：

| 項目 | 結果 |
|---|---|
| VLAN 1 root | SW1（24577） |
| SW2 root port | F0/3 |
| SW3 root port | F0/1，F0/2 變 Altn |
| SW4 root port | F0/2，F0/1 變 Altn |

在 SW4 F0/2 把 VLAN 1 的 cost 設成 100 後：SW4 到 root 經 F0/2 = 100，經 F0/1（先到 SW2 再到 SW1）= 19 + 19 = 38，所以 root port 換成 **F0/1**，F0/2 變 Altn。

在 SW1 F0/1 把 port-priority 設 240，**不會**影響 SW3：SW3 選 root port 先看 root cost（F0/1 = 19，F0/2 = 38），Port ID 是最後才輪到的 tiebreaker。

## 指令與輸出

```
SW1#show spanning-tree vlan 1

VLAN0001
  Spanning tree enabled protocol ieee
  Root ID    Priority    24577
             Address     0001.A003.0001
             This bridge is the root
             Hello Time   2 sec  Max Age 20 sec  Forward Delay 15 sec

  Bridge ID  Priority    24577  (priority 24576 sys-id-ext 1)
             Address     0001.A003.0001
             Hello Time   2 sec  Max Age 20 sec  Forward Delay 15 sec
             Aging Time  300 sec

Interface        Role Sts Cost      Prio.Nbr Type
---------------- ---- --- --------- -------- --------------------------------
Fa0/1            Desg FWD 19        128.1    P2p
Fa0/2            Desg FWD 19        128.2    P2p
Fa0/3            Desg FWD 19        128.3    P2p

SW1#show running-config | include spanning-tree
（以下為示意；`extend system-id` 這行是否出現依機型與 IOS 版本而定）
spanning-tree mode pvst
spanning-tree extend system-id
spanning-tree vlan 1 priority 24576
spanning-tree vlan 2 priority 28672
```

`show running-config` 裡看到的是 `priority`，不是 `root primary`。

## 考試會怎麼考

1. **`root primary` = 24576；`root secondary` = 28672**。若別台已經更低，primary 會再低一格（4096）。
2. 陷阱：PVST+ 是 **per-VLAN**，只在 VLAN 1 設的 root 不會改變 VLAN 2。
3. 用不同 VLAN 設不同 root = **負載平衡**，不是備援也不是 EtherChannel。
4. `cost` 影響 root port，`port-priority` 是最後 tiebreaker；port-priority 設得再差，也不會推翻 cost 的結果。
5. running-config 裡存的是 `priority` 指令。

**Packet Tracer 提醒**：PT 的 2960 可使用 `spanning-tree mode` 與 `spanning-tree vlan ... root primary`（Cisco NetAcad 的 PT 練習用到 `spanning-tree mode`），但 PT 對 STP 的模擬不完整、偶有與真機不同的行為；不確定時用 `?` 查看。

## Exam Keywords

| English term | 中文 | Definition |
|---|---|---|
| root primary | 主要根橋接器 | Macro that sets the bridge priority to 24576 (or lower than the current root if needed). |
| root secondary | 次要根橋接器 | Macro that sets the bridge priority to 28672. |
| Per-VLAN load balancing | 每 VLAN 負載平衡 | Using a different root bridge per VLAN so that different ports are blocked in each VLAN. |
| Port cost | 埠 cost | Value added to the root path cost; configurable per VLAN with spanning-tree vlan cost. |
| Port priority | 埠優先權 | Default 128; lower value wins as the last tiebreaker. |

## 記憶口訣

「primary 二四五七六，secondary 二八六七二；每個 VLAN 各自選，兩人互為備胎，負載就平衡。」

## Check-in

**Q1.** SW3 is currently the root bridge for VLANs 30 and 40. Which configuration makes SW1 the primary root for VLAN 30 and the secondary root for VLAN 40, and makes SW2 the primary root for VLAN 40 and the secondary root for VLAN 30?
A. SW1: `spanning-tree vlan 30 root primary` and `spanning-tree vlan 40 root secondary`; SW2: `spanning-tree vlan 40 root primary` and `spanning-tree vlan 30 root secondary`
B. SW1: `spanning-tree vlan 30 root secondary` and `spanning-tree vlan 40 root primary`; SW2: `spanning-tree vlan 40 root secondary` and `spanning-tree vlan 30 root primary`
C. SW1: `spanning-tree root primary`; SW2: `spanning-tree root secondary`
D. SW1: `spanning-tree vlan 30,40 priority 24576`; SW2: `spanning-tree vlan 30,40 priority 28672`

**Q2.** All switches use the default priority. You enter `spanning-tree vlan 30 root primary` on SW1. What does `show running-config` display?
A. `spanning-tree vlan 30 root primary`
B. `spanning-tree vlan 30 priority 24576`
C. `spanning-tree vlan 30 priority 28672`
D. `spanning-tree vlan 30 priority 32768`

**Q3.** SW3 has two uplinks: F0/1 with a root path cost of 19 and F0/2 with a root path cost of 38. On the neighbor connected to SW3 F0/1 you set `spanning-tree vlan 1 port-priority 240` on the neighbor's port. Which statement is true?
A. SW3 F0/1 stops being the root port because the neighbor's port ID is now worse.
B. SW3 F0/1 remains the root port because root path cost is compared before port ID.
C. SW3 F0/2 becomes the root port because lower port priority always wins.
D. Both ports become root ports.

<!-- AI-ONLY -->
**Q1 答案：A。** 中文大意：SW3 目前是 VLAN 30、40 的 root；要讓 SW1 當 VLAN 30 的 primary、VLAN 40 的 secondary，SW2 反過來。B 把角色整個對調；C 沒指定 VLAN（`root primary` 在 PVST+ 必須用 `vlan N` 才是逐 VLAN 設定，且兩台都沒有互補的備援）；D 兩個 VLAN 設一樣的值，沒有負載平衡，且 `vlan 30,40` 並非本課教的寫法。若 SW3 priority 原本低於 24576，macro 會再往下調，這是 root primary 與直接指定 priority 的差別。
**Q2 答案：B。** 中文大意：預設 priority 時，下 `root primary` 後 running-config 顯示什麼？macro 算出數字並存成 `priority 24576`。A 是輸入的指令，不是存下來的形式；C 是 secondary 的值；D 是預設值。
**Q3 答案：B。** 中文大意：對面埠的 port-priority 調成 240，SW3 的 root port 會變嗎？不會。root port 選擇順序：最低 root path cost → 鄰居 Bridge ID → 鄰居 Port ID；port priority 只是 Port ID 的一部分，最後才比。A、C 把 port priority 當成第一關；D 一台交換器對同一個 VLAN 只有一個 root port。
答錯補救：請玩家背出 root port 的比較順序，並用「cost 是路程、port-priority 是同路程下的最後決勝」說明。
<!-- /AI-ONLY -->

## 來源

- Cisco, Understand Rapid Spanning Tree Protocol (802.1w)（PVST+／Rapid PVST+ 的 `show spanning-tree` 的 protocol 欄位與角色）— https://www.cisco.com/c/en/us/support/docs/lan-switching/spanning-tree-protocol/24062-146.html
- Cisco Catalyst 2960 Software Configuration Guide（預設 PVST+；三種 mode）— 鏡像頁 https://www.manualsonline.com/manuals/mfg/cisco_systems/2960_12.html?p=285
- Cisco, Troubleshoot Layer 2 Loops on Catalyst 9000（提到 Catalyst 預設 rapid-PVST）— https://www.cisco.com/c/en/us/support/docs/switches/catalyst-9200-series-switches/221191-troubleshoot-layer-2-loops.html
- root primary 24576／secondary 28672：Cisco Community 與課程鏡像（非官方頁面）— https://community.cisco.com/t5/switching/spanning-tree-vlan-root-primary/td-p/1269595 、 https://networklessons.com/switching/spanning-tree-root-bridge-configuration
- 考綱 2.5／2.5.a：CCNA 200-301 Official Cert Guide 章節 — https://www.oreilly.com/library/view/ccna-200-301-official/9780138229856/ch10.xhtml
- Cisco NetAcad Packet Tracer：Configuring Rapid PVST+（`spanning-tree mode`）— https://cisco.tu-sofia.bg/wp-content/uploads/courses/CCNA3/course/files/2.3.2.2%20Packet%20Tracer%20-%20Configuring%20Rapid%20PVST%20Instructions.pdf
- 未能逐條查證：root primary 在「已有更低 priority」時的確切演算法（官方頁面未逐字查到）、`port-priority` 範圍 0–240 與 16 為單位（依 IOS 常見說明，未取得官方逐字）、`extend system-id` 在 running-config 是否顯示（依版本）、PT 2960 對每個 STP 指令的支援細節；拓樸角色已用腳本驗算，但 MAC 大小順序為課堂給定。
