---
id: ch07-l11
title: OSPF 鄰居條件與排錯
days: [28]
videos: [3ew26ujkiDI, Goekjm3bK5o]
exam: [3.4]
xp: 10
---

# OSPF 鄰居條件與排錯

## 故事鉤子

Rooty 丟給你一份故障單：「R5 說它沒學到任何路由，R4 說它跟 R3 明明是 FULL，卻沒有 10.0.2.0/24。三個不同的問題，三個不同的原因。去，用 `show` 指令把它們找出來。」

## 比喻

叮！Switchy 說，OSPF 鄰居像是「兩台對講機要通話」：頻道（area）、頻率（subnet）、對話節奏（Hello/Dead 時間）、暗號（認證）、手上的紙張大小（MTU）、互相的名字不能重複（RID）、對講機要開機（OSPF process 沒被 shutdown）。**任何一項不對就聽不見**。更討厭的是有一種故障：「看起來通了」，但其實彼此理解的通話規則不同。

> **比喻在此為止：** 對講機「頻道不同聽不見」只能說明 area / subnet 不合；MTU 不合的症狀不是「聽不見」而是「談到一半卡住（ExStart）」，network type 不合甚至是「看起來 FULL 卻學不到路由」，對講機比喻沒辦法解釋這兩個，請以表格為準。

## 正式說明

### 成為鄰居／鄰接的條件

| # | 條件 | 不符合時的症狀 |
|---|---|---|
| 1 | 介面在**同一個 area** | 沒有鄰居 |
| 2 | 介面在**同一個子網** | 沒有鄰居 |
| 3 | OSPF process **沒有被 `shutdown`** | 沒有鄰居、`show ip ospf neighbor` 空白 |
| 4 | **Router ID 唯一** | 出現 `duplicate router-id` 訊息，鄰居起不來 |
| 5 | **Hello / Dead timer 一致** | 沒有鄰居（只改其中一個也一樣） |
| 6 | **認證設定一致**（key 與開關） | 沒有鄰居 |
| 7 | 兩端 **IP MTU 一致** | 鄰居**卡在 ExStart**（可以先變鄰居，但無法完成 LSDB 交換） |
| 8 | **Network type 一致** | 鄰居顯示 **FULL**，但**路由學不到**（最難抓） |
| 9 | 介面不是 **passive** | 該介面不送 Hello，沒有鄰居 |

> 還有一個「根本沒啟用」的情況：`network` 指令的 wildcard 寫錯，根本沒有選到介面（例如 `network 200.120.45.0 0.0.0.0` 只匹配單一位址 200.120.45.0）。

### 排錯順序（由簡到繁）

1. `show ip ospf neighbor`：有沒有鄰居？狀態卡在哪？
2. `show ip ospf interface <介面>`：看 area、subnet、network type、timers、cost、是否 passive。
3. `show ip protocols`：看 RID、`network` 範圍、passive 介面。
4. `show running-config | section ospf`：看 OSPF 設定全貌。
5. 對照兩端設定，逐項比對上表。

### 還原預設值的小技巧

移除 `ip ospf hello-interval 5` 時，直接下 `no ip ospf hello-interval` 就好，不用寫後面的數字。`no router-id` 也一樣。

### 狀態與症狀速對照

| 看到 | 想到 |
|---|---|
| 完全沒有鄰居 | area、subnet、timer、認證、shutdown、passive、`network` 沒匹配 |
| 卡在 Init | 單向通訊（對方收不到我的 Hello），例如 ACL 或單向問題 |
| 卡在 **ExStart / Exchange** | **MTU 不一致**（最經典） |
| **FULL 但沒路由** | **network type 不一致** |
| 有鄰居、沒預設路由 | 沒有靜態預設路由 + 沒下 `default-information originate` |

## 指令與輸出

**案例 1：Hello/Dead 不一致（R5 的 timer 被改過）**

```
R5# show ip ospf interface g0/0
GigabitEthernet0/0 is up, line protocol is up
  Internet Address 192.168.245.5/29, Area 0
  ...
  Timer intervals configured, Hello 5, Dead 20, Wait 20, Retransmit 5
```

R2、R4 是預設 10/40，所以不會和 R5 成鄰居。修好：

```
R5(config)# interface g0/0
R5(config-if)# no ip ospf hello-interval
R5(config-if)# no ip ospf dead-interval
```

之後會看到：

```
%OSPF-5-ADJCHG: Process 1, Nbr 2.2.2.2 on GigabitEthernet0/0 from LOADING to FULL, Loading Done
```

**案例 2：FULL 但沒路由（network type 不一致）**

```
R4# show ip ospf interface g0/1 | include Network Type
  Process ID 1, Router ID 4.4.4.4, Network Type BROADCAST, Cost: 1
R3# show ip ospf interface g0/1 | include Network Type
  Process ID 1, Router ID 3.3.3.3, Network Type POINT_TO_POINT, Cost: 1
```

R4 的 `show ip ospf neighbor` 顯示 R3 是 FULL，但 `show ip route` 沒有 10.0.2.0/24。修好：

```
R3(config)# interface g0/1
R3(config-if)# no ip ospf network point-to-point
```

**案例 3：有 `default-information originate` 但沒有預設路由**

```
R5# show running-config | section ospf
router ospf 1
 default-information originate
R5# show ip route 0.0.0.0
% Network not in table
R5(config)# ip route 0.0.0.0 0.0.0.0 203.0.113.2
```

`default-information originate` 預設只在路由表有預設路由時才會通告。補上靜態預設路由後，R5 才會產生 Type 5 LSA。

**案例 4：MTU 不一致（卡在 ExStart）**

```
R1# show ip ospf neighbor
Neighbor ID     Pri   State           Dead Time   Address         Interface
2.2.2.2           1   EXSTART/DR      00:00:31    192.168.1.2     GigabitEthernet0/0
```

兩端查 `show interface g0/0` 的 MTU 或 `show run interface g0/0`，把多出來的 `ip mtu 1400` 用 `no ip mtu` 還原。

## 考試會怎麼考

1. **「選兩個」必要條件題**：Hello/Dead 一致、同 area 是必須；**Process ID 一致、Router ID 一致、不同 area、不同子網**都是錯的選項。Router ID 要**唯一**（不能相同）。
2. **MTU 不一致 → ExStart 卡住**；**network type 不一致 → FULL 但沒路由**。
3. **Hello 與 Dead 只改一個也會斷線**。
4. **`default-information originate` 的前提**：路由器本身要有預設路由。
5. 看到 `show ip ospf interface` 輸出，要能找出 timers、network type、area 不一致的地方。

## Exam Keywords

| English term | 中文 | One-line definition (exam wording) |
|---|---|---|
| neighbor adjacency requirements | 鄰居條件 | Matching area, subnet, Hello/Dead timers, authentication, unique router ID, MTU and network type. |
| EXSTART stuck | 卡在 ExStart | Typically caused by an IP MTU mismatch between the two interfaces. |
| network type mismatch | 網路類型不一致 | Neighbors may show FULL but routes are missing. |
| duplicate router ID | 重複的 router ID | OSPF detects duplicate router-id and the neighbor does not come up. |
| shutdown (OSPF process) | 關閉 OSPF 程序 | Disables OSPF without removing its configuration. |
| show ip ospf interface | 介面細節 | Displays area, network type, timers, DR/BDR and neighbor counts. |

## 記憶口訣

- 鄰居條件：**「區、網、鍵、時、ID、MTU、型」**：Area、subnet（網）、auth（鍵）、timer（時）、unique router ID、MTU、network type（型）。
- **「卡 ExStart 看 MTU，FULL 沒路看類型」**。

## Check-in

**Q1.** R1 與 R2 的 `show ip ospf neighbor` 都是空的，R1 的介面 Hello 10、R2 的介面 Hello 5、Dead 20。問題在哪？

**Q2.** 鄰居顯示 FULL，但路由表沒有對方的 loopback 網段。你最先檢查哪個設定？

**Q3.** 鄰居一直卡在 EXSTART，你最先檢查什麼？

<!-- AI-ONLY -->
**A1.** Hello/Dead timer 不一致（10/40 vs 5/20）。修好方法：`no ip ospf hello-interval`、`no ip ospf dead-interval`，或兩端改成一致。

**A2.** 兩端的 OSPF network type 是否一致（`show ip ospf interface`）。

**A3.** 兩端的 IP MTU 是否一致。
<!-- /AI-ONLY -->
