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
- 預設 mode 依機型與版本不同，一律用 `show spanning-tree` 看實際是哪一種。課堂上為了示範 classic 行為，用 `spanning-tree mode pvst` 切回來。

### 指定 Root Bridge

| 指令 | 效果 |
|---|---|
| `spanning-tree vlan N root primary` | 把 priority 設成 **24576**；若已有別台更低，則設成比它**再低 4096** |
| `spanning-tree vlan N root secondary` | 把 priority 設成 **28672**，當第二名備援 |
| `spanning-tree vlan N priority X` | 直接設值，X 必須是 **4096 的倍數** |

重點：
- **必須指定 VLAN**。PVST+ 的所有設定都是 per-VLAN。
- `root primary` 只是**幫你算數字的巨集**，寫進 running-config 的其實是 `spanning-tree vlan N priority 24576`（或比現任更低一格）。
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

兩個 VLAN 的 root 不同，被 blocking 的介面也就不同，每條線都有機會被某個 VLAN 用到。

### 改 cost 與 port priority（只需知道用途）

```
SW4(config)#interface f0/2
SW4(config-if)#spanning-tree vlan 1 cost 100
SW4(config-if)#exit
SW1(config)#interface f0/1
SW1(config-if)#spanning-tree vlan 1 port-priority 240
```

- `cost`（範圍 1 到 200,000,000）：主要影響 **root port 選擇**（也是 designated 的 tiebreaker）。
- `port-priority`：Port ID（預設 128）的前半，是最後一關 tiebreaker。**數字越小越優先**。
- 兩者都是 per-VLAN、設在介面底下。

### 實驗拓樸與結果（已用腳本驗算）

4 台 FastEthernet 交換器：

| 連線 |
|---|
| SW1 F0/1 ─ SW3 F0/1 |
| SW1 F0/2 ─ SW4 F0/2 |
| SW1 F0/3 ─ SW2 F0/3 |
| SW2 F0/1 ─ SW4 F0/1 |
| SW2 F0/2 ─ SW3 F0/2 |

預設時 SW2 的 MAC 最小，是 root；被 blocking 的是 SW1 F0/1 與 SW4 F0/2。設定 SW1 為 VLAN 1 primary（SW2 為 secondary）之後：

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

**Q1.** SW3 目前是 VLAN 30 與 VLAN 40 的 root。要讓 SW1 是 VLAN 30 的 primary、VLAN 40 的 secondary；SW2 是 VLAN 40 的 primary、VLAN 30 的 secondary。請寫出 SW1 與 SW2 各要下的兩行指令。

**Q2.** 在一個全部 priority 都是預設的網路，對 SW1 下 `spanning-tree vlan 30 root primary` 後，running-config 會看到什麼？

**Q3.** 交換器 SW3 有兩條上行：F0/1 的 root cost 是 19，F0/2 是 38。你在**對面鄰居**連到 SW3 F0/1 的那個埠上把 `port-priority` 設成 240，SW3 的 root port 會變嗎？

<!-- AI-ONLY -->
**Q1 答案**：
SW1：`spanning-tree vlan 30 root primary` / `spanning-tree vlan 40 root secondary`
SW2：`spanning-tree vlan 40 root primary` / `spanning-tree vlan 30 root secondary`
（因為 SW3 priority 原本是預設 32768，primary 設 24576 就能贏；若 SW3 原本是更低，primary 會自動再減 4096。）
**Q2 答案**：`spanning-tree vlan 30 priority 24576`。
**Q3 答案**：不會。root port 先比 root cost（19 < 38），port-priority 是最後一個 tiebreaker，只在 cost 與鄰居 Bridge ID 都相同時才用到。
<!-- /AI-ONLY -->
