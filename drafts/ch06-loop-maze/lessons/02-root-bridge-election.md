---
id: ch06-l02
title: 選出 Root Bridge：Bridge ID 的大亂鬥
days: [20]
videos: [j-bK-EFt9cY]
exam: [2.5, 2.5.a]
xp: 10
---

## 故事鉤子

三角形的三台交換器同時開機，每一台都在 BPDU 裡喊：「我是老大！」Rooty 抱著手臂說：「STP 的第一步，就是選出整座城市的**市長**——Root Bridge。選不出來，後面的路障根本不知道要往哪邊擺。」

## 比喻

把它想成**抽籤選班長**，規則很死板：

1. 先比「資歷號碼」（bridge priority），**數字小的贏**。
2. 資歷一樣，就比「身分證字號」（MAC address），**數字小的贏**。

沒有投票、沒有拉票，BPDU 一交換，大家就知道誰最小，立刻服從。

> 比喻在此為止：真實的 STP 沒有「投票」，選舉純粹是每台交換器把收到的 BPDU 與自己的 Bridge ID 比大小。

## 正式說明

### Bridge ID 長什麼樣

`Bridge ID`（BID）出現在每個 BPDU 裡，用來選 root bridge。**BID 最小者當選。**

```
|<--------- Bridge Priority (16 bits) --------->|<-- MAC address (48 bits) -->|
| Priority (4 bits) | Extended System ID (12 bits)|     交換器自己的 MAC          |
|   可以改的部分     |    = VLAN ID，不能改        |                             |
```

- 預設 priority 是 **32768**（因為 16 bit 欄位最高位元預設為 1）。
- **Extended System ID** 就是 VLAN ID（12 bit，因為 VLAN 編號本來就是 12 bit）。
- Cisco 交換器跑的是 **PVST**（Per-VLAN Spanning Tree，每個 VLAN 各跑一個 STP），所以每個 VLAN 的 BID 都不一樣：
  - VLAN 1 → 32768 + 1 = **32769**
  - VLAN 2 → 32768 + 2 = **32770**
  - VLAN 3 → 32768 + 3 = **32771**
- 預設全都是 32768，所以**預設就是 MAC 最小的交換器當 root**（MAC 最小的不一定是你想要的那台，可能是一台老舊的接入層交換器）。

### 調整 priority：只能 4096 一格

因為 VLAN ID 那 12 bit 是固定的，你能動的只有高位的 4 bit，所以 priority 只能設成 **4096 的倍數**：

```
0   4096   8192   12288   16384   20480   24576   28672
32768   36864   40960   45056   49152   53248   57344   61440
```

- 實際顯示的 priority = 你設的值 + VLAN ID。例如在 VLAN 10 設 24576，顯示 **24586**。
- 設成不是 4096 的倍數會被 IOS 拒絕：

```
SW1(config)#spanning-tree vlan 1 priority 4000
% Bridge Priority must be in increments of 4096.
% Allowed values are:
  0     4096  8192  12288 16384 20480 24576 28672
  32768 36864 40960 45056 49152 53248 57344 61440
```

### 選舉流程

- 每台交換器**開機時都以為自己是 root**，所以一開始每台都送 BPDU。
- 收到**更優（superior）**的 BPDU（來自 BID 更小的交換器）就乖乖讓位。
- 網路收斂後，只有 **root bridge** 會產生 BPDU；其他交換器只是轉送（relay）root 的 BPDU。
- **Root bridge 的所有介面都是 designated port（指定埠），全部 forwarding。**

### 看得到的證據

```
SW3#show spanning-tree vlan 1

VLAN0001
  Spanning tree enabled protocol ieee
  Root ID    Priority    24577
             Address     0001.4A3B.2C33
             This bridge is the root
             Hello Time   2 sec  Max Age 20 sec  Forward Delay 15 sec

  Bridge ID  Priority    24577  (priority 24576 sys-id-ext 1)
             Address     0001.4A3B.2C33
             Hello Time   2 sec  Max Age 20 sec  Forward Delay 15 sec
             Aging Time  300 sec
```

- `Root ID` 區 = 現任 root 的資訊；`Bridge ID` 區 = 這台自己的資訊。看到 `This bridge is the root` 兩者就相同。
- `priority 24576 sys-id-ext 1` 就是「你設的值 + VLAN 1」。

## 考試會怎麼考

1. 給你幾台交換器的 priority 與 MAC，問誰是 root：**先比 priority，再比 MAC，都是小的贏**。
2. 陷阱：priority 的 `32769` 不是亂數，它是 `32768 + VLAN 1`。看到 `sys-id-ext` 就是 VLAN ID。
3. 陷阱：比 MAC 時是**十六進位逐位比**（A=10、B=11、C=12…F=15），不是看長相。
4. priority 只能是 **4096 的倍數**（0–61440），實際值還要加 VLAN ID。
5. 預設不做任何設定 = MAC 最小的當 root；考試常問「怎麼讓特定交換器當 root」（下一個 lesson 以後會學指令）。

## Exam Keywords

| English term | 中文 | Definition |
|---|---|---|
| Root bridge | 根橋接器（root 交換器） | The switch with the lowest Bridge ID in the spanning-tree topology. |
| Bridge ID (BID) | 橋接器識別碼 | Bridge priority (including extended system ID) plus the switch MAC address. |
| Bridge priority | 橋接器優先權 | The configurable part of the BID; default 32768, changed in increments of 4096. |
| Extended system ID | 擴充系統 ID | The 12-bit VLAN ID added to the priority in PVST+. |
| PVST+ | 每 VLAN 擴展樹 | Cisco STP that runs a separate spanning-tree instance for each VLAN. |

## 記憶口訣

「選舉比小不比大：priority 先、MAC 後；4096 一格，sys-id 是 VLAN。」

## Check-in

**Q1.** VLAN 1 裡有三台交換器：
SW1 priority 32769、MAC 0011.2233.4455
SW2 priority 32769、MAC 0011.2233.3F00
SW3 priority 28673、MAC FFFF.FFFF.FFFF
誰是 root bridge？

**Q2.** 你在 VLAN 10 輸入 `spanning-tree vlan 10 priority 24576`，`show spanning-tree vlan 10` 的 Bridge ID 會顯示 priority 為多少？

**Q3.** 網路收斂之後，誰會「自己產生」BPDU？
A. 每一台交換器　B. 只有 root bridge　C. 只有 priority 最大的　D. 只有 blocking 的介面

<!-- AI-ONLY -->
**Q1 答案**：SW3。priority 28673（= 28672 + 1）最小；priority 先比，MAC 最大也無所謂。若玩家選 SW2，是只看 MAC 沒看 priority。（已用 python 驗算：SW3）
**Q2 答案**：24586（24576 + VLAN 10）。`show` 會顯示 `24586  (priority 24576 sys-id-ext 10)`。
**Q3 答案**：B。收斂後只有 root bridge 產生 BPDU，其他交換器轉送它的 BPDU。
<!-- /AI-ONLY -->
