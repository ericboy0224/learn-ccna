---
id: ch02-c01
type: cli-sim
xp: 30
topics: [mac-learning, flooding, arp, icmp, mac-address-table]
---

## 任務

**Rooty：** 「乙太街的兩座郵局（SW1、SW2）今天才開張，小抄（MAC address table）是空的，每台電腦的 ARP table 也是空的。PC1 要 ping PC3。在你動手之前，先告訴我：網路上會跑出哪些訊息？誰會收到？ping 完之後兩座郵局的小抄長什麼樣？」

English task: *PC1 pings PC3 while all ARP caches and MAC address tables are empty. Predict and verify every message, whether it is unicast or broadcast, and which devices receive it; then build both MAC address tables and clear the dynamic entries.*

你要做的事：

1. **Predict first**：PC1 `ping 192.168.1.3` 時，依序會出現哪些訊息？每個訊息是 unicast 還是 broadcast？哪些設備會收到？
2. **Verify** 在模擬器（Packet Tracer simulation mode）中驗證，並說出 ARP request 的 Type 欄位值與 destination MAC。
3. 再讓 PC2 ping PC4，讓兩台交換器 learn 全部四台電腦。
4. 用 `show mac address-table` 說出每台 PC 的 MAC，並解釋為什麼 SW1 看不出 PC3 與 PC4 誰是誰。
5. **Clear** 兩台交換器的 dynamic MAC 項目。

## 拓樸

```
 PC1 ─Fa0/1─[SW1]─Gi0/1 ════ Gi0/1─[SW2]─Fa0/1─ PC3
 PC2 ─Fa0/2─┘                        └─Fa0/2─ PC4
```

| 設備 | IP | MAC（本題設定） |
|---|---|---|
| PC1 | 192.168.1.1/24 | 0c2f.b011.9d00 |
| PC2 | 192.168.1.2/24 | 0c2f.b0ba.6200 |
| PC3 | 192.168.1.3/24 | 0c2f.b06a.3900 |
| PC4 | 192.168.1.4/24 | 0c2f.b02e.7400 |

初始狀態：兩台交換器 MAC table 為空，所有 PC 的 ARP table 為空。

## 驗收條件

1. **List** the 4 messages in order: ARP request (broadcast) → ARP reply (unicast) → ICMP echo request (unicast) → ICMP echo reply (unicast); **identify** that PC2 and PC4 receive the ARP request but ignore it.
2. **State** that the ARP request has destination MAC `FFFF.FFFF.FFFF` and Type `0x0806`.
3. 兩台交換器各有 4 筆 dynamic 項目；**explain** why SW1 sees both PC3 and PC4 on `Gi0/1`, and only SW2 can tell them apart.
4. After `clear mac address-table dynamic`, `show mac address-table` shows no dynamic entries.
5. **Answer**: how many ICMP echo requests does the Packet Tracer PC send by default? And a Cisco router?

## 提示

**L1（方向）：** PC1 只知道 PC3 的 IP。交換器只看 MAC。誰來把兩者接起來？而且在那之前，PC1 能不能先送 ping？

**L2（具體）：** 用 `show mac address-table` 看 Ports 欄；交換器用 frame 的 **source** MAC 學習。在 PC1 ping PC3 之後，PC2 和 PC4 有沒有送過任何 frame？

**L3（近乎答案）：** 第一次 ping 之後，SW1 只學到 PC1（Fa0/1）和 PC3（Gi0/1）。PC2、PC4 要靠它們自己送出 frame 才會被學到——所以才要多一步 PC2 ping PC4。清除用的指令是 `clear mac address-table dynamic`。

## AI-ONLY

### 標準答案

訊息順序與接收者：

| # | 訊息 | 型態 | 誰收到 |
|---|---|---|---|
| 1 | ARP request（Who has 192.168.1.3? Tell 192.168.1.1） | Broadcast（dst `FFFF.FFFF.FFFF`，Type `0x0806`） | SW1、PC2、SW2、PC3、PC4（PC2、PC4 忽略） |
| 2 | ARP reply（192.168.1.3 is at 0c2f.b06a.3900） | Unicast | 只有 PC1（經 SW2、SW1 查表直送） |
| 3 | ICMP echo request | Unicast | 只有 PC3 |
| 4 | ICMP echo reply | Unicast | 只有 PC1 |

第一次 ping 完（PC1→PC3）：

```
SW1#show mac address-table
          Mac Address Table
-------------------------------------------

Vlan    Mac Address       Type        Ports
----    -----------       --------    -----

   1    0c2f.b011.9d00    DYNAMIC     Fa0/1
   1    0c2f.b06a.3900    DYNAMIC     Gi0/1
Total Mac Addresses for this criterion: 2

SW2#show mac address-table
          Mac Address Table
-------------------------------------------

Vlan    Mac Address       Type        Ports
----    -----------       --------    -----

   1    0c2f.b011.9d00    DYNAMIC     Gi0/1
   1    0c2f.b06a.3900    DYNAMIC     Fa0/1
Total Mac Addresses for this criterion: 2
```

PC2 ping PC4 之後，兩台各 4 筆：

```
SW1#show mac address-table
          Mac Address Table
-------------------------------------------

Vlan    Mac Address       Type        Ports
----    -----------       --------    -----

   1    0c2f.b011.9d00    DYNAMIC     Fa0/1
   1    0c2f.b0ba.6200    DYNAMIC     Fa0/2
   1    0c2f.b02e.7400    DYNAMIC     Gi0/1
   1    0c2f.b06a.3900    DYNAMIC     Gi0/1
Total Mac Addresses for this criterion: 4
```

SW2 對應：PC1、PC2 在 `Gi0/1`，PC3 在 `Fa0/1`、PC4 在 `Fa0/2`。

說明：SW1 的 `Gi0/1` 上同時有 PC3、PC4 → 要到 SW2 的表（PC3 在 Fa0/1、PC4 在 Fa0/2）才能對應。MAC table 的 Ports 欄是「走哪個出口才到得了」，不代表直連。

清除：

```
SW1#clear mac address-table dynamic
SW1#show mac address-table
          Mac Address Table
-------------------------------------------

Vlan    Mac Address       Type        Ports
----    -----------       --------    -----

```

其他：Windows 預設 ping 4 次；Cisco IOS 預設 5 次、100 bytes（Packet Tracer 的 PC 行為以模擬器為準）。

### 常見錯誤

- 說「SW1 會學到 PC2」：PC2 沒有送出任何 frame，只是**收到**被 flood 的 ARP request 然後忽略，交換器學不到。
- 說 ARP reply 是 broadcast：錯，是 unicast。
- 說 SW1 看到 PC3 在 Fa0/3 之類不存在的埠：看清楚本題 SW1 的 uplink 是 `Gi0/1`。
- 玩家把 ICMP 放在 ARP 之前：提醒 echo request 是 unicast，要先有目的 MAC。
