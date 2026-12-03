---
id: ch09-c04
title: Packet Tracer 實機演練 — 城門守衛全套部署（Standard + Extended + VTY）
type: pt-lab
xp: 40
topics: [standard-acl, extended-acl, acl-placement, acl-editing, access-class, packet-tracer]
---

# 挑戰 04：Packet Tracer 實機演練 — 城門守衛全套部署

╔═ 第 9 章 · ACL 關卡 ═╗

## 任務

**English task:** Build a two-router enterprise checkpoint in Cisco Packet Tracer (two 2911 routers, 2960 switches, three PCs, and a Server-PT running HTTP/DNS) and implement a Standard Named ACL (closest to destination), an Extended Named ACL (closest to source, later edited in-place via sequence numbers), and a VTY `access-class` SSH restriction.

Rooty 把兩台 2911 路由器推到你面前：「前面算完暗號、在文字介面練過手，現在請打開 **Cisco Packet Tracer** 真槍實彈跑一次！我要同時驗收三件事：**Standard ACL 站目的地、Extended ACL 站來源並支援序號插行修改、以及 VTY `access-class` 鎖定管理主機**。」

## 拓樸與 IP 規劃（已以 Python 驗算）

```
[PC-ADMIN: 172.16.10.10/24] ──┐
                               ├── [SW1: 2960] ── G0/0 [R1: 2911] G0/2 ══ 10.0.12.0/30 ══ G0/0 [R2: 2911] G0/1 ── [SRV-WEB: Server-PT]
[PC-USER1: 172.16.10.11/24] ──┘                 172.16.10.1    .1                      .2    192.168.100.1        192.168.100.100/24
                                                                                                                  (HTTP + DNS On)
[PC-GUEST: 172.16.20.10/24] ── [SW2: 2960] ───── G0/1 [R1]
                                                172.16.20.1/24
```

| 設備 | Packet Tracer 型號 | 介面 | IP / 遮罩 | 預設閘道 / 備註 |
|---|---|---|---|---|
| **R1** | `2911` | `G0/0` | `172.16.10.1 /24` | 辦公網段 LAN10 |
| **R1** | `2911` | `G0/1` | `172.16.20.1 /24` | 訪客網段 LAN20 |
| **R1** | `2911` | `G0/2` | `10.0.12.1 /30` | 連 R2 |
| **R2** | `2911` | `G0/0` | `10.0.12.2 /30` | 連 R1 |
| **R2** | `2911` | `G0/1` | `192.168.100.1 /24` | 伺服器區 SRV |
| **PC-ADMIN** | `PC-PT` | `Fa0` | `172.16.10.10 /24` | GW `172.16.10.1`、DNS `192.168.100.100` |
| **PC-USER1** | `PC-PT` | `Fa0` | `172.16.10.11 /24` | GW `172.16.10.1`、DNS `192.168.100.100` |
| **PC-GUEST** | `PC-PT` | `Fa0` | `172.16.20.10 /24` | GW `172.16.20.1`、DNS `192.168.100.100` |
| **SRV-WEB** | `Server-PT` | `Fa0` | `192.168.100.100 /24` | GW `192.168.100.1`；Services 開啟 **HTTP** 與 **DNS**（A record：`portal.city.local` → `192.168.100.100`） |

**線材**：R1 G0/2 ↔ R2 G0/0 與 R2 G0/1 ↔ SRV-WEB 用**交叉線**（Copper Cross-Over；路由器對路由器、路由器對 PC/Server 都是同類型裝置）；PC ↔ 2960 與 2960 ↔ R1 用**直通線**（Copper Straight-Through）。若 Packet Tracer 介面燈號紅色，優先檢查線材種類。SSH 設定（任務 D）在前面章節尚未教過，所以步驟已列出所需指令，照做即可。

## 實作步驟

1. **基礎連線與路由（先確認全通！）**
   - 依上表設定所有介面 IP 與 `no shutdown`。
   - R1 設預設路由：`ip route 0.0.0.0 0.0.0.0 10.0.12.2`；R2 設回程路由：`ip route 172.16.0.0 255.255.0.0 10.0.12.1`（或用 OSPF Area 0）。
   - **重要**：套用任何 ACL 前，先從三台 PC 都 `ping 192.168.100.100` 並用瀏覽器開 `http://portal.city.local`，確認底層網路 100% 通暢。
2. **任務 A — Extended Named ACL（靠近來源，設在 R1 `G0/1 in`）**
   - 建立 `ip access-list extended GUEST_FILTER`：
     - `10 deny ip 172.16.20.0 0.0.0.255 172.16.10.0 0.0.0.255`（訪客不能碰辦公網段）
     - `20 deny tcp 172.16.20.0 0.0.0.255 host 192.168.100.100 eq 80`（訪客不能開公司內部網頁）
     - `30 permit ip any any`
   - 套用到 **R1 `G0/1` inbound**：`ip access-group GUEST_FILTER in`。
3. **任務 B — 不刪整份，用序號插行編輯 Extended ACL**
   - 臨時新增需求：訪客連 `SRV-WEB` 的 ICMP（ping）也要擋掉，但 DNS（UDP 53）要能查！
   - 進入 `ip access-list extended GUEST_FILTER`，在 `20` 與 `30` 之間插入：
     - `25 deny icmp 172.16.20.0 0.0.0.255 host 192.168.100.100`
   - （提醒：named ACL 進子模式用序號插行與 `no <序號>` 是本題預期做法；`ip access-list resequence` 是否被 Packet Tracer 支援未經確認，本題不需要它。每步完成後執行 `show access-lists` 確認序號順序為 `10, 20, 25, 30`。）
4. **任務 C — Standard Named ACL（靠近目的地，設在 R2 `G0/1 out`）**
   - 假設額外要求「禁止 `PC-USER1`（`172.16.10.11`）存取伺服器區任何服務，其他主機照常」且必須用 **Standard ACL**。
   - 在 **R2** 建立 `ip access-list standard BLOCK_USER1`：`deny host 172.16.10.11`、`permit any`，並套在 **R2 `G0/1` outbound**（靠近目的地）。
5. **任務 D — VTY `access-class` 保護遠端管理（設在 R1）**
   - 在 R1 設定基本 SSHv2（`hostname R1`、`ip domain-name city.local`、`crypto key generate rsa` 選 2048、`ip ssh version 2`、`username admin secret LabPass2026`、`enable secret LabEnable2026`）。
   - 建立 Standard ACL `VTY_ADMIN`：`permit host 172.16.10.10`。
   - 在 `line vty 0 15`（若 2911 為 `0 4` 則設 `0 4`）下套用 `login local`、`transport input ssh` 與 **`access-class VTY_ADMIN in`**。

## 驗收條件

**English check:** Verify placement (`show ip interface`), ACE sequence numbers and match counters (`show access-lists`), and confirm all traffic matrix outcomes (including `PC-ADMIN` vs `PC-USER1` SSH to R1 and `PC-GUEST` DNS/HTTP/ICMP/LAN10 behavior).

請在 Packet Tracer 跑完並貼出以下驗證結果：

| 測試項目 | 預期結果 |
|---|---|
| `PC-ADMIN` → `SRV-WEB`（ping + Web `http://portal.city.local`） | **通** |
| `PC-USER1` → `SRV-WEB`（ping + Web） | **被擋**（R2 `BLOCK_USER1` 命中） |
| `PC-USER1` → `PC-ADMIN`（同網段） | **通**（Standard ACL 在 R2，不誤傷同區） |
| `PC-GUEST` → `PC-ADMIN`（ping） | **被擋**（R1 `GUEST_FILTER` line 10） |
| `PC-GUEST` → `SRV-WEB`（Web HTTP 80） | **被擋**（R1 `GUEST_FILTER` line 20） |
| `PC-GUEST` → `SRV-WEB`（ping ICMP） | **被擋**（R1 `GUEST_FILTER` line 25，插行生效） |
| `PC-GUEST` → `SRV-WEB`（`nslookup portal.city.local` UDP 53） | **通**（R1 `GUEST_FILTER` line 30 `permit ip any any`） |
| `PC-ADMIN` → R1 (`ssh -l admin 172.16.10.1`) | **成功登入** |
| `PC-USER1` → R1 (`ssh -l admin 172.16.10.1`) | **被拒**（`access-class VTY_ADMIN in` 生效） |

同時貼出：
1. R1 `show access-lists`（確認 `GUEST_FILTER` 序號依序為 `10, 20, 25, 30` 且皆有 matches，`VTY_ADMIN` 有 matches）。
2. R2 `show ip interface g0/1 | include access list` 與 `show access-lists`（確認 `Outgoing access list is BLOCK_USER1` 且有 matches）。

## 提示

**L1（方向）**
- 先不套任何 ACL 確認三台 PC 都能 ping 到 `SRV-WEB`，這樣出錯時才知道是路由問題還是 ACL 問題。
- Extended ACL 站在來源入口（R1 `G0/1 in`）；Standard ACL 站在目的地出口（R2 `G0/1 out`）。

**L2（具體）**
- 插行指令：進 `ip access-list extended GUEST_FILTER` 後直接打 `25 deny icmp 172.16.20.0 0.0.0.255 host 192.168.100.100`，不必刪除 ACL。
- VTY 線路是用 `access-class VTY_ADMIN in`，不是 `ip access-group`。

**L3（近乎答案，用了這級 XP 減半）**
- R1 `GUEST_FILTER` 四行：`10 deny ip 172.16.20.0 0.0.0.255 172.16.10.0 0.0.0.255`、`20 deny tcp 172.16.20.0 0.0.0.255 host 192.168.100.100 eq 80`、`25 deny icmp 172.16.20.0 0.0.0.255 host 192.168.100.100`、`30 permit ip any any`，套在 `interface g0/1` 下 `ip access-group GUEST_FILTER in`。
- R2 `BLOCK_USER1` 兩行：`deny host 172.16.10.11`、`permit any`，套在 `interface g0/1` 下 `ip access-group BLOCK_USER1 out`。

## AI-ONLY

<!-- AI-ONLY -->

### 完整參考設定（Packet Tracer 2911 相容）

**R1 (2911)**
```
hostname R1
ip domain-name city.local
enable secret LabEnable2026
username admin secret LabPass2026
!
interface GigabitEthernet0/0
 ip address 172.16.10.1 255.255.255.0
 no shutdown
interface GigabitEthernet0/1
 ip address 172.16.20.1 255.255.255.0
 ip access-group GUEST_FILTER in
 no shutdown
interface GigabitEthernet0/2
 ip address 10.0.12.1 255.255.255.252
 no shutdown
!
ip route 0.0.0.0 0.0.0.0 10.0.12.2
!
ip access-list extended GUEST_FILTER
 10 deny ip 172.16.20.0 0.0.0.255 172.16.10.0 0.0.0.255
 20 deny tcp 172.16.20.0 0.0.0.255 host 192.168.100.100 eq www
 25 deny icmp 172.16.20.0 0.0.0.255 host 192.168.100.100
 30 permit ip any any
!
ip access-list standard VTY_ADMIN
 10 permit host 172.16.10.10
!
crypto key generate rsa
! (輸入 2048)
ip ssh version 2
line vty 0 15
 login local
 transport input ssh
 access-class VTY_ADMIN in
```

**R2 (2911)**
```
hostname R2
interface GigabitEthernet0/0
 ip address 10.0.12.2 255.255.255.252
 no shutdown
interface GigabitEthernet0/1
 ip address 192.168.100.1 255.255.255.0
 ip access-group BLOCK_USER1 out
 no shutdown
!
ip route 172.16.0.0 255.255.0.0 10.0.12.1
!
ip access-list standard BLOCK_USER1
 10 deny host 172.16.10.11
 20 permit any
```

### 評分標準

- 9 項流量矩陣測試全符合、序號插行（`10, 20, 25, 30`）正確且兩台路由器 `show access-lists` 皆有 matches：+40 XP。
- 用到 L3：+20 XP，依卡關處記錄 `weak_topics`（`acl-placement`、`acl-editing` 或 `access-class`）。
- 常見 PT 坑提醒：若玩家試著在 PT 下 `ip access-list resequence` 而收到錯誤，說明此 PT 版本未實作該指令（真實 IOS 可用），屬於正常現象；本題不要求使用。

<!-- /AI-ONLY -->

## 來源

- 未驗證：本 lab 的指令（`ip access-list extended`/`standard`、`ip access-group`、`access-class`、`crypto key generate rsa`、`ip ssh version 2`、PC-PT 的 `ssh -l`）依 IOS 通用語法與 Packet Tracer 常見用法設計，未在 Packet Tracer 實機執行；`ip access-list resequence` 在 PT 的支援情形無官方文件可證。
- Cisco Support — Configuring IP Access Lists：https://www.cisco.com/c/en/us/support/docs/security/ios-firewall/23602-confaccesslists.html
- Cisco CCNA 200-301 v1.1 Exam Topics（Exam 5.6）：https://learningnetwork.cisco.com/s/ccna-exam-topics
