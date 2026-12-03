---
id: ch07-c02
type: cli-sim
xp: 30
topics: [eigrp, wildcard-mask, passive-interface, feasible-successor, variance]
---

# 挑戰 2：EIGRP 高速車道

## 任務

**English task:** Configure EIGRP AS 100 across four routers with Loopback0 interfaces, precise wildcard masks, `no auto-summary`, and passive LAN/loopback interfaces; identify the Successor and Feasible Successor in `show ip eigrp topology`; and configure `variance` for unequal-cost load balancing.

Rooty：「Cisco 設備清一色的分公司，用 EIGRP。四台路由器，AS 100。我要你：一、把它們接成鄰居；二、關掉會害網段變 classful 的功能；三、找出 R1 去 R4 LAN 的 Successor 與 Feasible Successor；四、讓兩條路都分擔流量。」

## 拓樸

```
                 Gi0/0 10.0.12.0/30 (Gigabit)       Fa 10.0.24.0/30
        ┌──────────── R2 ─────────────────────────┐
 [R1]───┤  Lo0 1.1.1.1                Lo0 2.2.2.2  ├─── [R4]──Gi0/0── 192.168.4.0/24
        └──────────── R3 ─────────────────────────┘   Lo0 4.4.4.4
                 Fa1/0 10.0.13.0/30 (FastEthernet)  Fa 10.0.34.0/30
                      Lo0 3.3.3.3
```

- R1–R2：GigabitEthernet，10.0.12.0/30（R1 = .1，R2 = .2）
- R1–R3：FastEthernet，10.0.13.0/30（R1 = .1，R3 = .2）
- R2–R4：FastEthernet，10.0.24.0/30（R2 = .1，R4 = .2）
- R3–R4：FastEthernet，10.0.34.0/30（R3 = .1，R4 = .2）
- R4 LAN：Gi0/0 = 192.168.4.1/24
- Loopback0：R1 = 1.1.1.1/32，R2 = 2.2.2.2/32，R3 = 3.3.3.3/32，R4 = 4.4.4.4/32

IP 位址與介面已設定好，Loopback 尚未建立。

## 驗收條件

**English check:** Verify EIGRP adjacencies (`show ip eigrp neighbors`), topology FD/RD values (`show ip eigrp topology`), passive interfaces (`show ip protocols`), and dual unequal-cost routes in `show ip route eigrp` after applying `variance 2`.

1. 每台建立 Loopback0（/32）。
2. 每台設 EIGRP AS 100，`network` 指令使用 **精確 wildcard**（R1 全部；R4 至少 LAN 那條用 `0.0.0.255`），並關閉 auto-summary。
3. 每台把「沒有路由器鄰居的介面」（Loopback0；R4 還有 Gi0/0）設為 passive。
4. `show ip eigrp neighbors`：R1 看到 R2、R3 兩個鄰居。
5. `show ip route eigrp`（R1）：列出 `D` 路由，包含 192.168.4.0/24 與各 loopback。
6. 用 `show ip eigrp topology` 指出 192.168.4.0/24 的 Successor、Feasible Successor，並說明 Feasible Successor 的判斷。
7. 設定 `variance`，讓 R1 的路由表有**兩條**到 192.168.4.0/24 的路由。

## 提示

- **L1**：鄰居一定要對上哪個編號？`network` 的第二個參數是 subnet mask 還是別的東西？
- **L2**：`router eigrp 100`；`network 10.0.12.0 0.0.0.3`；`no auto-summary`；`passive-interface loopback 0`；拓樸表用 `show ip eigrp topology`，括號 `(FD/RD)`。
- **L3**：Feasible Successor 的條件是「它的 RD < Successor 的 FD」。variance 是**倍數**，要讓 FD 小於「variance × Successor 的 FD」：先算 FD 比 28672 大多少倍再決定。

## AI-ONLY

<!-- AI-ONLY -->
### 標準答案

- Successor：經 R2（10.0.12.2），FD **28672**。
- Feasible Successor：經 R3（10.0.13.2），FD 30976、RD 28416。28416 < 28672，符合 feasibility condition。
- variance：**2**（30976 < 28672 × 2 = 57344；variance 1 只有 FD 完全相等才分擔）。

### 完整參考設定（R1，其餘路由器比照，AS 要一致）

```
R1(config)# interface loopback 0
R1(config-if)# ip address 1.1.1.1 255.255.255.255
R1(config-if)# router eigrp 100
R1(config-router)# network 10.0.12.0 0.0.0.3
R1(config-router)# network 10.0.13.0 0.0.0.3
R1(config-router)# network 1.1.1.1 0.0.0.0
R1(config-router)# no auto-summary
R1(config-router)# passive-interface loopback 0
R1(config-router)# variance 2
```

R4：

```
R4(config)# router eigrp 100
R4(config-router)# network 10.0.24.0 0.0.0.3
R4(config-router)# network 10.0.34.0 0.0.0.3
R4(config-router)# network 192.168.4.0 0.0.0.255
R4(config-router)# network 4.4.4.4 0.0.0.0
R4(config-router)# no auto-summary
R4(config-router)# passive-interface gigabitEthernet 0/0
R4(config-router)# passive-interface loopback 0
```

（懶人版：`network 0.0.0.0 255.255.255.255`，會啟用所有介面，實驗室可以，真實網路不建議。）

### 預期輸出（R1）

```
R1# show ip eigrp neighbors
EIGRP-IPv4 Neighbors for AS(100)
H   Address         Interface              Hold Uptime   SRTT   RTO  Q  Seq
                                           (sec)         (ms)       Cnt Num
1   10.0.13.2       Fa1/0                    12 00:04:20   12   100  0  9
0   10.0.12.2       Gi0/0                    13 00:04:22    9   100  0  11

R1# show ip eigrp topology
EIGRP-IPv4 Topology Table for AS(100)/ID(1.1.1.1)
Codes: P - Passive, A - Active, U - Update, Q - Query, R - Reply,
       r - reply Status, s - sia Status

P 192.168.4.0/24, 1 successors, FD is 28672
        via 10.0.12.2 (28672/28416), GigabitEthernet0/0
        via 10.0.13.2 (30976/28416), FastEthernet1/0

R1# show ip route eigrp
...
D     192.168.4.0/24 [90/28672] via 10.0.12.2, 00:03:41, GigabitEthernet0/0
```

variance 2 之後：

```
D     192.168.4.0/24 [90/28672] via 10.0.12.2, 00:00:12, GigabitEthernet0/0
                     [90/30976] via 10.0.13.2, 00:00:12, FastEthernet1/0
```

R1 去 4.4.4.4 的 metric 為 156416（經公式驗算：min bw 100 Mbps、延遲 1+10+500 個十微秒 → `256 × (100 + 511) = 156416`）。

### 故障注入

| 注入 | 症狀 | 修法 |
|---|---|---|
| R3 用 `router eigrp 200` | R1 的 `show ip eigrp neighbors` 看不到 R3；R3 看不到任何鄰居 | AS 改成 100 |
| 把 subnet mask 當 wildcard 寫，例如 `network 10.0.12.0 255.255.255.252` | wildcard 的 0/1 意義與 subnet mask 相反，比對範圍會完全不同；是否被 IOS 接受依版本而異（以官方文件為準），無論如何 `show ip protocols` 的 Routing for Networks 與實際啟用的介面會不符 | 改用 wildcard `0.0.0.3` |
| 沒關 auto-summary（舊版 IOS 預設開） | `show ip protocols` 顯示 `Automatic network summarization is in effect`，172.16.x 之類的子網會被 classful 化 | `no auto-summary` |
| 忘了 passive-interface Lo0 | 功能不受影響，但 `show ip protocols` 沒列 passive；路由器白送封包 | 補上 |
| 設 `variance 2` 但沒有 FS 條件的路由（例如把 R3 路徑的 RD 改得大於 28672） | 該路由不會進路由表，variance 再大也一樣 | 說明 feasibility condition |

### 常見錯誤

- 把 FD 與 RD 搞反：RD 是括號裡**後面**的數字。
- 用 `variance 1.5`：`% Invalid input detected at '^' marker.`（variance 只接受整數 1–128）。
<!-- /AI-ONLY -->

## 來源

- Cisco Support — Enhanced Interior Gateway Routing Protocol (EIGRP)（Classic Metric 公式、FD/RD、Feasibility Condition、`variance`）：https://www.cisco.com/c/en/us/support/docs/ip/enhanced-interior-gateway-routing-protocol-eigrp/16406-eigrp-toc.html
- Cisco Support — Troubleshoot EIGRP Common Issues：https://www.cisco.com/c/en/us/support/docs/ip/enhanced-interior-gateway-routing-protocol-eigrp/118974-technote-eigrp-00.html
- Cisco CCNA 200-301 v1.1 Exam Topics（Exam 3.1, 3.2）：https://learningnetwork.cisco.com/s/ccna-exam-topics
