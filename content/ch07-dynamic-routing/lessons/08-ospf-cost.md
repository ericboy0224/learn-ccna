---
id: ch07-l08
title: OSPF Cost：參考頻寬與三種改法
days: [27]
videos: [VtzfTA21ht0]
exam: [3.2, 3.4]
xp: 10
---

# OSPF Cost：參考頻寬與三種改法

## 故事鉤子

上次實驗室出了一個怪事：R4 去 R1 有兩條路，一條走 Gigabit、一條走 FastEthernet，但路由表兩條都收了，還在分流。Rooty 瞇眼：「OSPF 以為這兩條一樣快。為什麼？」你已經猜到：是 cost 的算法有個預設的小陷阱。

## 比喻

叮！Switchy 說，OSPF cost 像「計程車跳錶」：每經過一個**出口介面**就加一次錢。跳錶費率 = **參考頻寬 ÷ 介面頻寬**。如果參考頻寬只有 100 Mbps，那麼不管你開的是跑車（Gigabit）還是火箭（10G），錶最低只會跳 1 元，因為「最低收費 1 元」。老闆（網管）要做的事就是把費率基準調高，讓跑車真的比較便宜。

> **比喻在此為止：** 計程車跳錶是依距離計價，OSPF cost 是依「出口介面的頻寬」計價，與實體距離無關；而且 cost 是整數，小於 1 進位成 1，所以才會有「最低收費」這個現象。

## 正式說明

### cost 公式

```
cost = 參考頻寬 (reference bandwidth) ÷ 介面頻寬 (bandwidth)
```

- 預設參考頻寬 = **100 Mbps**。
- 結果**小於 1 一律當 1**（取整數）。

| 介面 | 頻寬 | 預設 cost（ref = 100M） |
|---|---|---|
| Ethernet | 10 Mbps | 10 |
| FastEthernet | 100 Mbps | 1 |
| GigabitEthernet | 1000 Mbps | 1（100/1000 = 0.1 → 1） |
| 10GigabitEthernet | 10000 Mbps | 1 |

所以預設情況 **FastEthernet、Gigabit、10G 的 cost 都一樣是 1**，OSPF 分不出快慢。

### 路徑 cost 怎麼加總

**路由 metric = 沿途所有「出口介面（outgoing interfaces）」的 cost 加總**（注意方向不要和 STP 混了：STP 的 root path cost 是在**接收端**加總，OSPF 則是在封包**送出端**加總）。Loopback 介面在 Cisco IOS 上的預設 cost 固定為 **1**（不受 `auto-cost reference-bandwidth` 影響），因此到達遠端 loopback 目的地時要再加 1。

例：R1 → R2 → R4 → 192.168.4.0/24，三個出口介面各是 Gigabit。

- ref = 100,000 Mbps 時 Gigabit cost = 100 → 總 cost = 100 + 100 + 100 = **300**
- 去 R2 的 loopback 2.2.2.2：R1 的出口 G0/0 (100) + R2 loopback (1) = **101**

### 三種改 cost 的方法

| 方法 | 指令與位置 | 備註 |
|---|---|---|
| 改參考頻寬 | `auto-cost reference-bandwidth <Mbps>`（OSPF 模式） | **建議做法**；單位是 **Mbps**；**全網路所有路由器要設一樣** |
| 直接指定該介面 cost | `ip ospf cost <n>`（介面模式） | 優先於自動計算 |
| 改介面頻寬值 | `bandwidth <kbps>`（介面模式） | **不建議**；單位是 **kbps**；不會真的改速度，而且其他功能也會用到這個值 |

> `bandwidth` 只是一個「參考值」，要真的改變介面運作速度用 `speed`。

設定 reference bandwidth 時 IOS 會提醒：

```
% OSPF: Reference bandwidth is changed.
        Please ensure reference bandwidth is consistent across all routers.
```

參考頻寬要比網路中最快的介面還大，才給未來升級留空間（例如設 100000 = 100 Gbps）。

## 指令與輸出

```
R1(config)# router ospf 1
R1(config-router)# auto-cost reference-bandwidth 100000
% OSPF: Reference bandwidth is changed.
        Please ensure reference bandwidth is consistent across all routers.
R1(config-router)# exit
R1(config)# interface g0/0
R1(config-if)# ip ospf cost 10000        ! 手動覆蓋，此介面 cost = 10000
```

快速檢查各介面 cost：

```
R1# show ip ospf interface brief      ! 已把全網參考頻寬設為 100000
Interface    PID   Area            IP Address/Mask    Cost  State Nbrs F/C
Lo0          1     0               1.1.1.1/32         1     LOOP  0/0
Fa1/0        1     0               10.0.13.1/30       1000  BDR   1/1
Gi0/0        1     0               10.0.12.1/30       100    BDR   1/1
```

調整前後的路由表比較（R1 去 192.168.4.0/24）：

```
! ref = 100 Mbps（預設）：兩條 cost 相同 → ECMP
O  192.168.4.0/24 [110/3] via 10.0.13.2, 00:02:10, FastEthernet1/0
                  [110/3] via 10.0.12.2, 00:02:10, GigabitEthernet0/0

! ref = 100000 Mbps：只剩較快的那條
O  192.168.4.0/24 [110/300] via 10.0.12.2, 00:00:20, GigabitEthernet0/0
```

## 考試會怎麼考

1. **預設 cost 計算**：FastEthernet、Gigabit、10G 預設 cost 全是 1（陷阱：很多人以為 Gigabit 是 0.1）。
2. **總 cost 計算**：加總「出口介面」cost，不是入口。
3. **參考頻寬單位 = Mbps；`bandwidth` 指令單位 = kbps**。單位陷阱。
4. **要讓 FastEthernet cost 變 100**：ref ÷ 100 = 100 → ref = **10000**（Mbps）。
5. **全網 reference bandwidth 必須一致**，否則同樣的介面在不同路由器上 cost 不同，會算出怪路徑。
6. 改 cost 的三種方式與**建議哪種**（改 reference bandwidth + 必要時 `ip ospf cost`）。

## Exam Keywords

| English term | 中文 | One-line definition (exam wording) |
|---|---|---|
| cost | 成本 | OSPF metric; the reference bandwidth divided by the interface bandwidth. |
| reference bandwidth | 參考頻寬 | Default 100 Mbps; set with auto-cost reference-bandwidth (in Mbps). |
| ip ospf cost | 手動 cost | Interface command that overrides the calculated OSPF cost. |
| bandwidth (interface) | 介面頻寬值 | Value in kbps used in metric calculations; it does not change the real speed. |
| outgoing interface | 出口介面 | The route cost is the sum of the costs of the outgoing interfaces along the path. |
| show ip ospf interface brief | 簡短介面檢視 | Displays area, cost, state and neighbor counts for OSPF interfaces. |

## 記憶口訣

- **「參考除介面，小於一算一」**。
- 單位口訣：**Reference 是 M（Mbps）、bandwidth 是 K（kbps）**。
- **只算出不算進**：cost 加的是封包「離開」的介面。

## Check-in

**Q1.** Under Cisco IOS's default OSPF reference bandwidth (`100 Mbps`), what are the default OSPF costs of a `10 Mbps` Ethernet interface and a `1 Gbps` GigabitEthernet interface, respectively?
- A. `10` and `0.1`
- B. `10` and `1`
- C. `100` and `1`
- D. `1` and `1`

**Q2.** All routers in an OSPF domain are configured with `auto-cost reference-bandwidth 10000`. What is the resulting OSPF cost of a `GigabitEthernet` (`1000 Mbps`) interface?
- A. `1`
- B. `10`
- C. `100`
- D. `1000`

**Q3.** Along the shortest path from R1 to a destination network behind R3, packets exit three interfaces with OSPF costs `10`, `1`, and `1` (while ingress interfaces have costs `100`, `10`, and `10`). What is the OSPF route metric on R1?
- A. `12`
- B. `120`
- C. `132`
- D. `10`

<!-- AI-ONLY -->
**Q1 答案：B。**
中文大意：在預設參考頻寬 100 Mbps 下，10 Mbps Ethernet 與 1 Gbps GigabitEthernet 的 OSPF cost 各為多少？
解析：`100 ÷ 10 = 10`；`100 ÷ 1000 = 0.1` 小於 1 一律進位為 **`1`**（這也是預設無法區分 FE/GE/10GE 快慢的原因）。

**Q2 答案：B。**
中文大意：全網設 `auto-cost reference-bandwidth 10000`（10 Gbps），GigabitEthernet（1000 Mbps）的 cost 是多少？
解析：`10000 ÷ 1000 = 10`。（`auto-cost reference-bandwidth` 單位是 **Mbps**！）

**Q3 答案：A。**
中文大意：路徑上三個「出口介面」cost 為 10、1、1，入口介面為 100、10、10，R1 的 OSPF 路由 metric 是多少？
解析：OSPF 只加總沿途**出口介面（outgoing interfaces）**的 cost：`10 + 1 + 1 = 12`。

**答錯引導：** Q1 若選 A（`0.1`），提醒口訣「參考除介面，小於一算一（OSPF cost 必為正整數）」。
<!-- /AI-ONLY -->

## 來源

- Cisco Support — OSPF Cost Calculation & `auto-cost reference-bandwidth`（預設 100 Mbps、單位 Mbps、`bandwidth` 單位 kbps、Loopback 預設 cost 1）：https://www.cisco.com/c/en/us/support/docs/ip/open-shortest-path-first-ospf/7039-1.html
- Cisco CCNA 200-301 v1.1 Exam Topics（Exam 3.2, 3.4）：https://learningnetwork.cisco.com/s/ccna-exam-topics
