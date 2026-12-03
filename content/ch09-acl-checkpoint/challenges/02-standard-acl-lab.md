---
id: ch09-c02
title: 城門守衛上崗：Standard ACL 實作
type: cli-sim
xp: 30
topics: [standard-acl, named-acl, numbered-acl, acl-placement, ospf]
---

## 任務

**English task:** Configure OSPF between R1 and R2, then deploy numbered Standard ACLs on R1 and named Standard ACLs on R2—placed closest to the destination—to enforce three inter-subnet traffic policies without blocking permitted hosts.

Rooty：「城裡有兩條住宅街、兩個伺服器區。我給你四條規則，**你自己決定**每個守衛站在哪台路由器的哪個介面、哪個方向。不准直接問我答案。」

先讓兩台路由器彼此通（OSPF），再依政策放守衛。要同時練到 **numbered** 與 **named** 兩種 Standard ACL：R1 用 numbered，R2 用 named。

**網路政策**

1. 只有 PC1 與 PC3 可以存取 `192.168.1.0/24`（Server1 所在網段）。
2. `172.16.2.0/24` 不可以存取 `192.168.2.0/24`（Server2 所在網段），其他人可以。
3. `172.16.1.0/24` 不可以與 `172.16.2.0/24` 互相通訊。（要設兩份 ACL，各擋一個方向）

玩家扮演網管，AI 扮演 R1、R2 的 IOS CLI 與各 PC 的 ping。

## 拓樸

```
PC1 172.16.1.1 ┐                                                     ┌ SRV1 192.168.1.100
PC2 172.16.1.2 ┴ g0/0 R1 s0/0/0 ══ 203.0.113.0/30 ══ s0/0/0 R2 g0/0 ┘
PC3 172.16.2.1 ┬ g0/1    .1                         .2          g0/1 ┐
PC4 172.16.2.2 ┘                                                     └ SRV2 192.168.2.100
```

| 設備 | 介面 | IP |
|---|---|---|
| R1 | g0/0 | 172.16.1.254/24 |
| R1 | g0/1 | 172.16.2.254/24 |
| R1 | s0/0/0 | 203.0.113.1/30 |
| R2 | g0/0 | 192.168.1.254/24 |
| R2 | g0/1 | 192.168.2.254/24 |
| R2 | s0/0/0 | 203.0.113.2/30 |

介面 IP 已設好，PC 的 gateway 已指向各自的路由器。**OSPF 尚未設定。**

## 驗收條件

**English check:** Confirm OSPF `FULL` adjacency (`show ip ospf neighbor`, `show ip route`), verify outbound Standard ACL placement (`show ip interface`), verify hit counters (`show access-lists`), and pass all 8 end-to-end ping tests.

1. **OSPF 通了**：兩台路由器 `show ip ospf neighbor` 看到對方為 `FULL`；`show ip route` 兩邊都學到對方的 LAN 路由（標 `O`）。
2. **R2 有兩份 named Standard ACL**，分別套在 `g0/0 out` 與 `g0/1 out`。
3. **R1 有兩份 numbered Standard ACL**（編號在 1–99），分別套在 `g0/0 out` 與 `g0/1 out`。
4. 連線測試符合下表（ACL 命中次數 `show access-lists` 要有增加）：

| 來源 → 目的 | 預期 |
|---|---|
| PC1 → SRV1 | 通 |
| PC3 → SRV1 | 通 |
| PC2 → SRV1 | 不通（R2 回 Destination host unreachable） |
| PC4 → SRV1 | 不通 |
| PC1 → SRV2 | 通 |
| PC3 → SRV2 | 不通 |
| PC1 ↔ PC3 | 不通 |
| PC2 ↔ PC4 | 不通 |

5. 每份 ACL 都有 `permit` 或 `deny` 終結規則的想法（要能解釋 implicit deny 對你的 ACL 有什麼影響）。

## 提示

- **L1（方向）**：Standard ACL 只看來源，所以要站在**靠近目的地**。問自己：要保護的網段接在哪台路由器的哪個介面？
- **L2（具體）**：進入 named 模式用 `ip access-list standard 名稱`；numbered 用 `access-list 編號 ...`；套用都用 `ip access-group`。第 3 條政策要擋「雙向」，所以 R1 的 `g0/0` 與 `g0/1` 各一份。
- **L3（骨架）**：R2 g0/0 的 ACL：先放行兩台主機，結尾可再明寫 `deny any`；R2 g0/1 的 ACL：`deny 172.16.2.0 0.0.0.255` 然後別忘了 `permit any`。R1：ACL 1 擋 `172.16.1.0/24`，套 `g0/1 out`；ACL 2 擋 `172.16.2.0/24`，套 `g0/0 out`。

## AI-ONLY

<!-- AI-ONLY -->

### 參考完整設定

```
! R1
router ospf 1
 network 172.16.0.0 0.0.255.255 area 0
 network 203.0.113.0 0.0.0.3 area 0
access-list 1 deny 172.16.1.0 0.0.0.255
access-list 1 permit any
access-list 2 deny 172.16.2.0 0.0.0.255
access-list 2 permit any
interface g0/1
 ip access-group 1 out
interface g0/0
 ip access-group 2 out

! R2
router ospf 1
 network 192.168.0.0 0.0.255.255 area 0
 network 203.0.113.0 0.0.0.3 area 0
ip access-list standard TO_SRV1_NET
 permit host 172.16.1.1
 permit host 172.16.2.1
 deny any
ip access-list standard TO_SRV2_NET
 deny 172.16.2.0 0.0.0.255
 permit any
interface g0/0
 ip access-group TO_SRV1_NET out
interface g0/1
 ip access-group TO_SRV2_NET out
```

### 預期 show 輸出

R2 `show ip ospf neighbor`（Router ID 為最大的介面 IP）：

```
Neighbor ID     Pri   State           Dead Time   Address         Interface
203.0.113.1       0   FULL/  -        00:00:35    203.0.113.1     Serial0/0/0
```

R2 `show ip route ospf`：

```
      172.16.0.0/24 is subnetted, 2 subnets
O        172.16.1.0 [110/65] via 203.0.113.1, 00:03:12, Serial0/0/0
O        172.16.2.0 [110/65] via 203.0.113.1, 00:03:12, Serial0/0/0
```

R2 `show access-lists`（測試後，次數為範例）：

```
Standard IP access list TO_SRV1_NET
    10 permit 172.16.1.1 (4 matches)
    20 permit 172.16.2.1 (4 matches)
    30 deny   any (8 matches)
Standard IP access list TO_SRV2_NET
    10 deny   172.16.2.0, wildcard bits 0.0.0.255 (8 matches)
    20 permit any (4 matches)
```

### 連線真值表（以 `python3 -I` 模擬 ACL 路徑驗算；ping 需要來回都通）

| 來源 | ping 可通的目的 |
|---|---|
| PC1 | SRV1、SRV2 |
| PC2 | SRV2 |
| PC3 | SRV1 |
| PC4 | （無） |

PC1/PC2 ↔ PC3/PC4 全部不通。副作用：`SRV2 → SRV1` 也被擋（R2 g0/0 的 implicit deny）。

### 常見錯誤與對應輸出

| 玩家做法 | 結果 |
|---|---|
| 規則 1 的 ACL 套 `g0/0 in` | 只擋 SRV1 網段往外的流量，進去的沒擋；PC2 仍能 ping SRV1 |
| 套在 R1 的 `s0/0/0 out` | 所有往 R2 的流量都被影響（PC1 到 SRV2 也受影響）；違反「靠近目的地」 |
| ACL 結尾漏 `permit any`（規則 2、3） | 所有人都被擋，PC1 → SRV2 也不通 |
| 用 `access-list TO_SRV1_NET permit ...` | `% Invalid input detected at '^' marker.`（named 要用 `ip access-list standard`） |
| numbered 用 `access-list 150 deny 172.16.2.0 0.0.0.255` | 150 屬於 extended 範圍，IOS 期待協定，回 `% Invalid input detected at '^' marker.` |
| 在 interface 下用 `ip access-list 1 out` | `% Invalid input detected at '^' marker.`（應為 `ip access-group`） |
| 子網寫成 `172.16.2.0 255.255.255.0` | 不報錯，但 wildcard 錯誤，`show access-lists` 顯示 `wildcard bits 255.255.255.0`，比對結果不符 |

過關後給 +30 XP；用到 L3 才過則減半並記錄 `weak_topics: standard-acl-placement`。

<!-- /AI-ONLY -->
