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

- 預設 priority 是 **32768**（十六進位 0x8000，也就是上面 4 bit 的欄位值為 1000）。
- **Extended System ID**（擴充系統 ID）在 Cisco 的 PVST+ 裡就是 VLAN ID，佔 12 bit（VLAN ID 欄位本身是 12 bit；可用的 VLAN 編號為 1–4094，0 與 4095 保留）。
- Cisco Catalyst 預設跑 **PVST+**（Per-VLAN Spanning Tree Plus，每個 VLAN 各跑一個 STP instance），所以每個 VLAN 的 BID 都不一樣（部分新平台預設模式不同，以 `show spanning-tree summary` 第一行的 mode 為準）：
  - VLAN 1 → 32768 + 1 = **32769**
  - VLAN 2 → 32768 + 2 = **32770**
  - VLAN 3 → 32768 + 3 = **32771**
- 預設全都是 32768，所以**預設就是 MAC 最小的交換器當 root**（MAC 最小的不一定是你想要的那台，可能是一台老舊的接入層交換器）。

### 調整 priority：只能 4096 一格

因為 VLAN ID 那 12 bit 是固定的，你能動的只有高位的 4 bit，所以 priority 只能設成 **4096 的倍數**（0–61440）：

```
0   4096   8192   12288   16384   20480   24576   28672
32768   36864   40960   45056   49152   53248   57344   61440
```

- 實際顯示的 priority = 你設的值 + VLAN ID。例如在 VLAN 10 設 24576，顯示 **24586**。
- 設成不是 4096 的倍數會被 IOS 拒絕（訊息排版以實機為準）：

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
- 在 classic 802.1D 網路收斂後，只有 **root bridge** 自己產生 BPDU；其他交換器只是轉送（relay）root 的 BPDU 內容。（Rapid PVST+ 的行為不同，後面 L08 會學。）
- **Root bridge 的所有介面都是 designated port（指定埠），全部 forwarding**（L03 會詳細解釋 designated port）。

### 看得到的證據

```
SW3#show spanning-tree vlan 1

VLAN0001
  Spanning tree enabled protocol ieee
  Root ID    Priority    24577
             Address     0001.4a3b.2c33
             This bridge is the root
             Hello Time   2 sec  Max Age 20 sec  Forward Delay 15 sec

  Bridge ID  Priority    24577  (priority 24576 sys-id-ext 1)
             Address     0001.4a3b.2c33
             Hello Time   2 sec  Max Age 20 sec  Forward Delay 15 sec
             Aging Time  300 sec
```

（以上為依常見 Catalyst 輸出整理的示意，未用實機逐字驗證；後面通常還會接一張介面表，見 L03。）

- `Root ID` 區 = 現任 root 的資訊；`Bridge ID` 區 = 這台自己的資訊。看到 `This bridge is the root`，兩者就相同。
- `priority 24576 sys-id-ext 1` 就是「你設的值 + VLAN 1」。
- `spanning-tree vlan 1 root primary` 之類讓特定交換器當 root 的指令，留到 L05 設定課。

## 考試會怎麼考

1. 給你幾台交換器的 priority 與 MAC，問誰是 root：**先比 priority，再比 MAC，都是小的贏**。
2. 陷阱：priority 的 `32769` 不是亂數，它是 `32768 + VLAN 1`。看到 `sys-id-ext` 就是 VLAN ID。
3. 陷阱：比 MAC 時是**十六進位逐位比**（A=10、B=11、C=12…F=15），不是看長相。
4. priority 只能是 **4096 的倍數**（0–61440），實際值還要加 VLAN ID。
5. 預設不做任何設定 = MAC 最小的當 root；考試常問「怎麼讓特定交換器當 root」（L05 會學指令）。

## Exam Keywords

| English term | 中文 | Definition |
|---|---|---|
| Root bridge | 根橋接器（root 交換器） | The switch with the lowest Bridge ID in the spanning-tree topology. |
| Bridge ID (BID) | 橋接器識別碼 | Bridge priority (including extended system ID) plus the switch MAC address. |
| Bridge priority | 橋接器優先權 | The configurable part of the BID; default 32768, changed in increments of 4096. |
| Extended system ID | 擴充系統 ID | The 12-bit field, carrying the VLAN ID in PVST+, that is added to the bridge priority. |
| PVST+ | 每 VLAN 擴展樹 | Cisco enhancement of STP that runs a separate spanning-tree instance for each VLAN. |

## 記憶口訣

「選舉比小不比大：priority 先、MAC 後；4096 一格，sys-id 是 VLAN。」

## Check-in

**Q1.** All switches below are in VLAN 1. Which switch becomes the root bridge?

```
SW1  bridge priority 32769  MAC 0011.2233.4455
SW2  bridge priority 32769  MAC 0011.2233.3F00
SW3  bridge priority 28673  MAC FFFF.FFFF.FFFF
```

A. SW1　B. SW2　C. SW3　D. They tie; the election cannot complete

**Q2.** An engineer enters `spanning-tree vlan 10 priority 24576`. What bridge priority does `show spanning-tree vlan 10` display?
A. 24576　B. 24577　C. 24586　D. 32778

**Q3.** After a classic 802.1D network converges, which switch generates BPDUs on its own?
A. Every switch　B. Only the root bridge　C. Only the switch with the highest priority value　D. Only switches with a blocking port

<!-- AI-ONLY -->
**Q1 答案：C。** 中文大意：同一 VLAN 的三台交換器，誰當 root bridge？priority 先比，28673（= 28672 + 1）最小，所以 SW3 當選；MAC 全 F 最大也無所謂，MAC 只有在 priority 相同時才比。若玩家選 B，是只看 MAC 沒看 priority；A 與 B 的 priority 相同，比 MAC 時 SW2 勝過 SW1，但兩者都輸給 SW3。D 錯，BID 含 MAC，不會平手。（已用 python3 驗算：SW3）
**Q2 答案：C。** 中文大意：在 VLAN 10 設 priority 24576，show 會顯示多少？24576 + 10 = 24586，並顯示 `24586  (priority 24576 sys-id-ext 10)`。A 忘了加 VLAN ID；B 是 VLAN 1 的結果；D 是 32768 + 10。
**Q3 答案：B。** 中文大意：802.1D 收斂後誰自己產生 BPDU？只有 root bridge；其他交換器轉送 root 的 BPDU。A 是剛開機、尚未收斂時的情況；C 方向相反（priority 數字小者勝出）；D 與 blocking 無關。
<!-- /AI-ONLY -->

## 來源

- CCNA 200-301 Official Cert Guide Vol 1，Chapter 9（root bridge 選舉：最低 priority，再比 MAC；Rapid PVST+ 每 VLAN 一個 instance）— https://www.oreilly.com/library/view/ccna-200-301-official/9780135768464/ch09.xhtml
- 搜尋摘要（open-exam-prep，第三方）：root 選舉先比 priority、再比 MAC — https://open-exam-prep.com/exams/ccna/chapter-2/spanning-tree-protocol
- Cisco Catalyst 6500 手冊鏡像（搜尋所見）：priority 與 extended system ID 的行為（未完整開啟原文）— https://www.manualslib.com/manual/455877/Cisco-Ws-C6506.html?page=148
- 未能逐條查證：4 bit priority＋12 bit sys-id 的位元分配（依 IEEE 802.1D-2004／802.1t 與業界通則，未取得原文）、`show spanning-tree` 輸出逐字排版、IOS 拒絕訊息逐字內容、各平台預設 STP 模式。
