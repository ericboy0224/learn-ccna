---
id: ch07-c01
type: cli-sim
xp: 30
topics: [floating-static-route, administrative-distance, ospf-basics, traceroute]
---

# 挑戰 1：浮動備胎

## 任務

**English task:** Configure symmetric floating static backup routes on R1 and R2 via ISP A (`SPR1`/`SPR2`) using an Administrative Distance higher than OSPF (`110`), verify they stay hidden while the primary OSPF link is up, and confirm failover via `traceroute` when the primary link shuts down.

Rooty 把你叫到螢幕前：「Enterprise A 的兩間分公司，平常走光纖直連（OSPF 學來的路）。光纖一斷，業務就哭。你的任務：幫 R1 和 R2 各補一條**備援靜態路由**，繞道 ISP A。平常它不能出現在路由表，光纖斷了才跳出來。」

他補了一句：「備援路由要在兩邊都設，不然去程活了、回程死了，ping 還是不通。」

## 拓樸

```
 PC1 ──── R1 ═════════════ R2 ──── SRV1
 10.0.1.1  Gi0/1   Gi0/2/0  Gi0/2/0  Gi0/1   10.0.2.1
 10.0.1.0/24     10.0.0.0/30         10.0.2.0/24
             Gi0/0/0                 Gi0/0/0
                │                       │
              SPR1 ─────────────────── SPR2      (ISP A)
```

| 裝置 | 介面 | IP |
|---|---|---|
| R1 | Gi0/1（LAN） | 10.0.1.254/24 |
| R1 | Gi0/2/0（直連 R2） | 10.0.0.1/30 |
| R1 | Gi0/0/0（接 SPR1） | 203.0.113.2/30（SPR1 = 203.0.113.1） |
| R1 | Gi0/0/1（接 ISP B） | 203.0.113.10/30，預設路由已指向 203.0.113.9 |
| R2 | Gi0/1（LAN） | 10.0.2.254/24 |
| R2 | Gi0/2/0（直連 R1） | 10.0.0.2/30 |
| R2 | Gi0/0/0（接 SPR2） | 203.0.113.6/30（SPR2 = 203.0.113.5） |
| R2 | Gi0/0/1（接 ISP B） | 203.0.113.14/30，預設路由已指向 203.0.113.13 |

初始狀態：R1、R2 已跑 OSPF process 1、area 0（LAN 與 10.0.0.0/30 都已宣告）。ISP A 的路由器已預先設好，能在 SPR1 與 SPR2 之間轉送 10.0.1.0/24 與 10.0.2.0/24。

## 驗收條件

**English check:** Verify primary OSPF routes (`show ip route`), hidden backup configs (`show running-config | include ip route`), failover to AD `111` static routes after shutting down `Gi0/2/0`, and rerouted path via `traceroute 10.0.2.1`.

1. 在 R1 與 R2 設好浮動靜態路由，使用 ISP A（SPR1 / SPR2）當 next hop。
2. 正常狀態下 `show ip route`：去對方 LAN 的路由是 **O（OSPF）**，看不到 `S` 那條。
3. 把 R2 的 `Gi0/2/0` `shutdown` 後，R1 與 R2 的路由表出現靜態路由，AD 顯示為你設定的值。
4. 從 R1 `traceroute 10.0.2.1`，路徑改為經過 SPR1 與 SPR2。
5. 用 `show running-config | include ip route` 證明路由確實存在（正常狀態下路由表看不到它）。
6. 用一句話說明：AD 最少要設多少？為什麼？

## 提示

- **L1**：一般靜態路由的 AD 是多少？OSPF 是多少？你要讓誰「輸」？
- **L2**：`ip route <網段> <遮罩> <next-hop> ?` 的最後一個參數叫 `distance metric`，但它其實是哪一種「距離」？
- **L3**：R1：`ip route 10.0.2.0 255.255.255.0 <SPR1 的 IP> <比 110 大的數字>`；R2 做對稱的那一條，next hop 換成 SPR2。

## AI-ONLY

<!-- AI-ONLY -->
### 標準答案

- R1：`ip route 10.0.2.0 255.255.255.0 203.0.113.1 111`
- R2：`ip route 10.0.1.0 255.255.255.0 203.0.113.5 111`
- AD 最少 **111**（必須大於 OSPF 的 110；`distance` 欄位是 AD，不是 metric）。

### 完整參考設定

```
R1(config)# ip route 10.0.2.0 255.255.255.0 203.0.113.1 111
R2(config)# ip route 10.0.1.0 255.255.255.0 203.0.113.5 111
```

### 驗收時的預期輸出

正常狀態（R1）：

```
R1# show ip route 10.0.2.0
Routing entry for 10.0.2.0/24
  Known via "ospf 1", distance 110, metric 2, type intra area
  Last update from 10.0.0.2 on GigabitEthernet0/2/0, 00:10:41 ago
  Routing Descriptor Blocks:
  * 10.0.0.2, from 2.2.2.2, 00:10:41 ago, via GigabitEthernet0/2/0
      Route metric is 2, traffic share count is 1
R1# show running-config | include ip route
ip route 0.0.0.0 0.0.0.0 203.0.113.9
ip route 10.0.2.0 255.255.255.0 203.0.113.1 111
```

R2 `Gi0/2/0` shutdown 之後（R1）：

```
R1# show ip route 10.0.2.0
Routing entry for 10.0.2.0/24
  Known via "static", distance 111, metric 0
  Routing Descriptor Blocks:
  * 203.0.113.1
      Route metric is 0, traffic share count is 1
R1# traceroute 10.0.2.1
Type escape sequence to abort.
Tracing the route to 10.0.2.1
VRF info: (vrf in name/id, vrf out name/id)
  1 203.0.113.1 1 msec 0 msec 1 msec
  2 192.168.1.2 1 msec 1 msec 0 msec
  3 203.0.113.6 1 msec 1 msec 1 msec
  4 10.0.2.1 2 msec 1 msec 1 msec
```

（`192.168.1.2` 為 SPR2 面向 SPR1 的介面，是 ISP 側假設的位址。）

### 故障注入（讓玩家排錯）

| 注入 | 玩家會看到 | 修法 |
|---|---|---|
| R1 設成 `... 203.0.113.1`（AD 預設 1，漏掉 distance） | 路由表直接出現 `S 10.0.2.0/24 [1/0]`，OSPF 路由被擠掉 | 加上 `111`，並 `no` 掉舊的那條 |
| distance 設 `100` | 同上，`[100/0]` 贏過 OSPF 的 110 | 改成大於 110 的數字 |
| 只設 R1，R2 沒設 | R1 去程改走 ISP A，但 SRV1 的回程找不到路，ping 失敗；R2 的 `show ip route` 沒有靜態路由 | 補 R2 對稱路由 |
| next hop 寫成對方 ISP 介面（203.0.113.5 設在 R1） | 203.0.113.5 不在 R1 的直連網段；它會靠 R1 的預設路由（指向 ISP B 的 203.0.113.9）遞迴解析，所以光纖斷線後備援流量會走 ISP B 而不是 SPR1，`traceroute` 第一跳不是 203.0.113.1；若沒有任何可解析的路由才不會安裝 | 改成 SPR1 的 203.0.113.1 |

### 常見錯誤與錯誤輸出

- 玩家把 `111` 當 metric：說明 IOS help 寫 `distance metric` 但是 AD。
- 玩家在 `Gi0/2/0` 還 up 時就說「路由沒出現，設定失敗」：提醒這正是「浮動」，用 `show running-config | include ip route` 驗證。
- 輸入 `ip route 10.0.2.0 255.255.255.0` 少了 next hop：`% Incomplete command.`
<!-- /AI-ONLY -->

## 來源

- Cisco Support — What Is Administrative Distance?（Static AD 1、OSPF AD 110、`ip route ... <distance>`）：https://www.cisco.com/c/en/us/support/docs/ip/border-gateway-protocol-bgp/15986-admin-distance.html
- Cisco CCNA 200-301 v1.1 Exam Topics（Exam 3.2, 3.3）：https://learningnetwork.cisco.com/s/ccna-exam-topics
