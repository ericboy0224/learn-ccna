---
id: ch09-c03
title: 精準攔截：Extended ACL 實作
type: cli-sim
xp: 30
topics: [extended-acl, acl-editing, acl-placement, access-class, tcp-udp-ports]
---

## 任務

**English task:** Edit an existing Extended ACL (`100`) in-place using sequence numbers to add a TCP port 53 deny entry above `permit ip any any`, create and apply Extended ACL `101` closest to the source (`g0/1 in`) to filter specific host and HTTP/HTTPS flows, and restrict VTY remote logins using `access-class`.

Hex 的小爬蟲開始亂敲 DNS 與網頁，Rooty 要你在 R1 上設下三道精準的攔截。這次守衛要站在**靠近來源**的位置。

**網路政策**

1. R1 上已有一份**半成品** ACL 100（只擋了 UDP 53，且已套在 `g0/0 in`）。請**不要刪掉重建**，用編輯的方式補上 TCP 53，讓 `172.16.1.0/24` 完全不能對 SRV1 使用 DNS。
2. `172.16.2.0/24` 不能與 PC1（`172.16.1.1`）通訊，也不能存取 SRV2 的 HTTP 與 HTTPS。其他流量照常。（建立 ACL 101）
3. **加分**：R1 只允許 PC1 用 Telnet 登入路由器（VTY 線路限制）。

玩家扮演網管，AI 扮演 R1 的 IOS 與各主機的測試。

## 拓樸

```
PC1 172.16.1.1 ┐                                                  ┌ SRV1 192.168.1.100 (DNS)
PC2 172.16.1.2 ┴ g0/0 ┐                                   g0/1 ┐ │
                      R1 g0/2 ═ 203.0.113.0/30 ═ g0/0 R2 ───────┤
PC3 172.16.2.1 ┬ g0/1 ┘                                   g0/2 ┘ └ SRV2 192.168.2.100 (Web)
PC4 172.16.2.2 ┘
```

| 設備 | 介面 | IP |
|---|---|---|
| R1 | g0/0 | 172.16.1.254/24 |
| R1 | g0/1 | 172.16.2.254/24 |
| R1 | g0/2 | 203.0.113.1/30 |
| R2 | g0/0 | 203.0.113.2/30 |
| R2 | g0/1 | 192.168.1.254/24（SRV1 網段） |
| R2 | g0/2 | 192.168.2.254/24（SRV2 網段） |

路由已設好（R1 預設路由指向 `203.0.113.2`，R2 有 `172.16.0.0/16` 回程靜態路由）。R1 已有 `line vty 0 4` 的密碼與 `login`。

**初始 ACL（R1）**：

```
R1# show access-lists
Extended IP access list 100
    10 deny udp 172.16.1.0 0.0.0.255 host 192.168.1.100 eq domain
    20 permit ip any any
R1# show ip interface g0/0 | include access list
  Outgoing access list is not set
  Inbound  access list is 100
```

## 驗收條件

**English check:** Verify in-place editing of ACL 100 (`show access-lists` showing sequence 15 above 20 with preserved counters), `g0/1 in` placement (`show ip interface`), all 10 traffic filter tests, and VTY `access-class` enforcement.

用 `show access-lists`、`show ip interface` 與測試驗證：

| 測試 | 預期 |
|---|---|
| PC2 查詢 SRV1 DNS（UDP 53） | 被擋 |
| PC2 查詢 SRV1 DNS（TCP 53） | 被擋 |
| PC4 查詢 SRV1 DNS（UDP 53） | 通 |
| PC3 ping PC1 | 不通 |
| PC3 ping PC2 | 通 |
| PC1 ping PC3 | 不通（回覆被 ACL 101 擋） |
| PC4 連 SRV2 的 TCP 80 / TCP 443 | 被擋 |
| PC4 連 SRV2 的 TCP 22 | 通 |
| PC1 連 SRV2 的 TCP 80 | 通 |
| PC1 ping SRV1 | 通 |

- ACL 100 最終要有 **TCP 53 的 deny**，位置在 `permit ip any any` **之前**，且**沒有被整份刪掉重建**（可由 `show access-lists` 的 matches 計數器看出沒被歸零，或由序號判斷）。
- ACL 101 套在 `g0/1 in`。
- （加分）PC1 能 Telnet 進 R1，PC3 不能。

## 提示

- **L1（方向）**：Extended 要靠近**來源**。來源在哪個介面？封包是「進入」還是「離開」這個介面時被檢查最早？
- **L2（具體）**：編輯用 `ip access-list extended 100` 進入子模式，直接輸入帶序號的規則。DNS 通常用 UDP，也會用 TCP，所以兩個都擋。VTY 限制要用 `access-class`，不是 `ip access-group`。
- **L3（骨架）**：補上 `15 deny tcp ... host 192.168.1.100 eq 53`；ACL 101 的順序是「擋 PC1 → 擋 SRV2 的 www → 擋 SRV2 的 443 → `permit ip any any`」；VTY：先建 standard named ACL 只放 PC1，再進 `line vty 0 4` 套 `access-class ... in`。

## AI-ONLY

<!-- AI-ONLY -->

### 參考解答

```
ip access-list extended 100
 15 deny tcp 172.16.1.0 0.0.0.255 host 192.168.1.100 eq 53
!
ip access-list extended 101
 deny ip 172.16.2.0 0.0.0.255 host 172.16.1.1
 deny tcp 172.16.2.0 0.0.0.255 host 192.168.2.100 eq www
 deny tcp 172.16.2.0 0.0.0.255 host 192.168.2.100 eq 443
 permit ip any any
interface g0/1
 ip access-group 101 in
!
ip access-list standard VTY_ONLY_PC1
 permit host 172.16.1.1
line vty 0 4
 access-class VTY_ONLY_PC1 in
```

### 預期輸出

```
R1# show access-lists
Extended IP access list 100
    10 deny udp 172.16.1.0 0.0.0.255 host 192.168.1.100 eq domain (6 matches)
    15 deny tcp 172.16.1.0 0.0.0.255 host 192.168.1.100 eq domain (3 matches)
    20 permit ip any any (40 matches)
Extended IP access list 101
    10 deny ip 172.16.2.0 0.0.0.255 host 172.16.1.1 (8 matches)
    20 deny tcp 172.16.2.0 0.0.0.255 host 192.168.2.100 eq www (2 matches)
    30 deny tcp 172.16.2.0 0.0.0.255 host 192.168.2.100 eq 443 (2 matches)
    40 permit ip any any (55 matches)
Standard IP access list VTY_ONLY_PC1
    10 permit 172.16.1.1 (1 match)
```

### 驗收真值表（以 `python3 -I` 的 ACE 模擬器驗算）

| 封包（經 ACL） | 結果 | 命中 |
|---|---|---|
| PC2 udp → SRV1:53（ACL 100） | deny | 10 |
| PC2 tcp → SRV1:53（ACL 100，編輯後） | deny | 15 |
| PC4 udp → SRV1:53（ACL 101） | permit | 40 |
| PC3 icmp → PC1（ACL 101） | deny | 10 |
| PC3 icmp → PC2（ACL 101） | permit | 40 |
| PC1 icmp → PC3（ACL 100 放行；PC3 的回覆被 ACL 101） | 回覆 deny | 10 |
| PC4 tcp → SRV2:80（ACL 101） | deny | 20 |
| PC4 tcp → SRV2:443（ACL 101） | deny | 30 |
| PC4 tcp → SRV2:22（ACL 101） | permit | 40 |
| PC1 tcp → SRV2:80（ACL 100） | permit | 20 |

### 常見錯誤與對應輸出

| 玩家做法 | 結果 |
|---|---|
| 為了補 TCP 53 輸入 `no access-list 100` 後重建 | 計數器歸零；ACL 在重建間隙暫時消失，介面變成不過濾。要提醒：這樣「能用」但不是題目要的編輯方式 |
| 補規則時沒用序號，規則排在 `permit ip any any` 之後 | 該規則永遠不會命中；`show access-lists` 顯示序號 30，TCP 53 仍通 |
| ACL 101 套在 `g0/2 out` 或 R2 上 | 擋得到但離來源遠；不符合 Extended 靠近來源，加入 `weak_topics: extended-placement` |
| ACL 101 套 `g0/1 out` | 檢查的是「進入 LAN2」的流量，PC3/PC4 發出的流量不受影響；測試全部通 |
| 用 `deny tcp ... eq 53` 卻寫成 `deny udp ... eq 80` | 協定與 port 對不上；PC4 的網頁仍通 |
| `deny ip 172.16.2.0 0.0.0.255 172.16.1.1` | IOS 拒絕此行（extended 的單一位址要加 `host` 或 `0.0.0.0`；確切錯誤字串依版本，模擬時用 `% Invalid input detected at '^' marker.` 或 `% Incomplete command.` 皆可） |
| VTY 用 `ip access-group` | `% Invalid input detected at '^' marker.`；VTY 要用 `access-class` |
| 忘了 `permit ip any any` | 所有流量被擋，PC1 → SRV1 也不通 |

PC3 Telnet 進 R1 時，被 `access-class` 擋掉，路由器端 Telnet 客戶端通常顯示 `% Connection refused by remote host`（PC 端工具顯示的文字不同，本項僅憑經驗，未對官方文件驗證）。

<!-- /AI-ONLY -->
