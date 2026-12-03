---
id: ch10-c06
type: pt-lab
xp: 40
topics: [dhcp, nat-pat, ssh, syslog, ntp, tftp, packet-tracer]
---

# 挑戰 06：Packet Tracer 實機演練 — IP 服務中心全套上線

╔═ 第 10 章 · IP 服務中心 ═╗

## 任務

**English task:** Build and verify a multi-service enterprise edge topology in Cisco Packet Tracer featuring a Cisco 2911 router (DHCP server, interface-based PAT overload, SSHv2, NTP client, Syslog client, and TFTP backup), a Cisco 2960 switch (SVI + default gateway + SSHv2), an ISP 2911 router, a local Services Server-PT (NTP/DNS/Syslog/TFTP), and a DHCP client PC.

Rooty 把一台全新剛拆封的機櫃交給你：「文字模擬不算數，這次請你打開 **Cisco Packet Tracer**，親手把整套 IP 服務從零拉起來！讓辦公室的 PC 自動拿到 IP、透過 PAT 上外網、全站對齊時間與日記，順便把設定檔備份到 TFTP 伺服器，最後證明你可以從 PC 用 SSH 安全登入 R1 與 SW1。」

## 拓樸與 IP 規劃（已以 Python 驗算）

```
                   [SRV-LOCAL: Server-PT]
                   192.168.10.10/24 (NTP / DNS / Syslog / TFTP)
                            |
                         Fa0/2
 [PC1: DHCP] ── Fa0/1 ── [SW1: 2960] ── G0/1 ── G0/0 [R1: 2911] G0/1 ══ 203.0.113.0/30 ══ G0/0 [ISP: 2911] G0/1 ── [EXT-WEB: Server-PT]
                         VLAN 1 SVI:                   .1       .1                     .2        .1                 198.51.100.100/24
                         192.168.10.2/24           192.168.10.1/24                            198.51.100.1/24
```

| 設備 | Packet Tracer 型號 | 介面 | IP / 遮罩 | 角色與備註 |
|---|---|---|---|---|
| **R1** | `2911` | `G0/0` | `192.168.10.1 /24` | LAN 預設閘道、`ip nat inside` |
| **R1** | `2911` | `G0/1` | `203.0.113.1 /30` | WAN 出口、`ip nat outside` |
| **SW1** | `2960-24TT` | `VLAN 1` | `192.168.10.2 /24` | 管理 SVI + `ip default-gateway 192.168.10.1` |
| **SRV-LOCAL** | `Server-PT` | `FastEthernet0` | `192.168.10.10 /24` | GW `192.168.10.1`；開啟 NTP、DNS、Syslog、TFTP |
| **PC1** | `PC-PT` | `FastEthernet0` | **DHCP** | 預期取得 `192.168.10.51 /24`（可用池 `.51`–`.254` 共 204 個） |
| **ISP** | `2911` | `G0/0` | `203.0.113.2 /30` | 模擬 ISP 路由器（**不設**回連 `192.168.10.0/24` 的路由，才能驗證 PAT！） |
| **ISP** | `2911` | `G0/1` | `198.51.100.1 /24` | 模擬公網伺服器閘道 |
| **EXT-WEB** | `Server-PT` | `FastEthernet0` | `198.51.100.100 /24` | GW `198.51.100.1`；開啟 HTTP 服務 |

## 線材

| 連線 | 線材（Packet Tracer 選 Connections） |
|---|---|
| PC1 Fa0 ─ SW1 Fa0/1 | Copper Straight-Through（直通） |
| SRV-LOCAL Fa0 ─ SW1 Fa0/2 | Copper Straight-Through（直通） |
| SW1 G0/1 ─ R1 G0/0 | Copper Straight-Through（直通；交換器對路由器） |
| R1 G0/1 ─ ISP G0/0 | Copper Cross-Over（交叉；路由器對路由器） |
| ISP G0/1 ─ EXT-WEB Fa0 | Copper Cross-Over（交叉；路由器對伺服器） |

> 想用 Console 線管理設備時，點設備的 Desktop → Terminal 即可，不需要另外拉線。

## 實作步驟

只給目標，指令自己想（卡住再用下方提示）。每步完成後立刻用括號內的指令驗證。

1. **建立拓樸與基礎連線**：依上表拉線並設好所有介面 IP、`no shutdown`。R1 要有往 ISP 的預設路由。**ISP 刻意不設**通往 `192.168.10.0/24` 的路由（模擬 Internet 不會有私有位址的路由），所以只有 PAT 成功才通。（驗證：`show ip interface brief`；R1 `ping 203.0.113.2`）
2. **開啟 SRV-LOCAL 的服務**：Services 分頁開啟 NTP、Syslog、TFTP、DNS；DNS 新增一筆 A record：`web.packetcity.local` → `198.51.100.100`；EXT-WEB 開啟 HTTP。（驗證：各服務在 Services 分頁顯示 On）
3. **R1 當 DHCP server**：LAN 保留 `.1`–`.50` 不發放；pool 名稱 `LAN10`，發出網段、預設閘道、DNS（`192.168.10.10`）。PC1 切到 DHCP。（驗證：PC1 `ipconfig /all`；R1 `show ip dhcp binding`）
4. **R1 設 PAT**：標好 inside／outside 介面，只翻譯 `192.168.10.0/24`，並借用 R1 外網介面的 IP。（驗證：PC1 `ping 198.51.100.100`；R1 `show ip nat translations`）
5. **R1 設 NTP client 與 Syslog client**：向 SRV-LOCAL 對時；log 要有含毫秒的日期時間戳記，送往 SRV-LOCAL，level 為 informational。（驗證：`show ntp status`；介面 `shutdown`／`no shutdown` 後看 SRV-LOCAL 的 Syslog 頁）
6. **R1 與 SW1 設 SSHv2**：兩台都用非預設 hostname、`packetcity.local` 網域、2048-bit RSA key、只允許 SSHv2、只接受本機帳號 `admin` 登入的 SSH（VTY 不准 Telnet）；SW1 還要有管理 SVI 與預設閘道。（驗證：`show ip ssh`；PC1 `ssh -l admin <IP>`）
7. **TFTP 備份**：把 R1 的 running-config 備份到 SRV-LOCAL，檔名 `R1-backup.cfg`。（驗證：SRV-LOCAL → Services → TFTP 檔案清單）

## 驗收條件

**English check:** Verify DHCP lease (`ipconfig /all`, `show ip dhcp binding`), PAT translation (`show ip nat translations`, `show ip nat statistics`), NTP sync (`show ntp status`), Syslog reception on `SRV-LOCAL`, SSHv2 login (`ssh -l admin 192.168.10.1` and `192.168.10.2`), DNS + Web reachability to `web.packetcity.local`, and the `R1-backup.cfg` file inside the TFTP service list.

請在 Packet Tracer 實際跑完，並把以下 6 項驗證結果貼給導師驗收：

1. **DHCP**：PC1 透過 `ipconfig /all` 顯示 IPv4 `192.168.10.51`、Gateway `192.168.10.1`、DNS `192.168.10.10`；R1 `show ip dhcp binding` 出現該筆紀錄。
2. **PAT + DNS**：從 PC1 的 Command Prompt 執行 `ping web.packetcity.local` 成功（解析成 `198.51.100.100`）；R1 `show ip nat translations` 顯示 Inside global 為 `203.0.113.1:<port>`、Inside local 為 `192.168.10.51:<port>`。
3. **NTP**：R1 `show ntp status` 顯示 `Clock is synchronized`（可在 PT 按幾次 Fast Forward Time 加速對時）。
4. **Syslog**：在 R1 進入任意介面做一次 `shutdown` 再 `no shutdown`，到 `SRV-LOCAL` → `Services` → `Syslog` 看得到 `192.168.10.1` 送來的 `%LINK-5-CHANGED` / `%LINEPROTO-5-UPDOWN` 訊息。
5. **SSHv2**：從 PC1 Command Prompt 執行 `ssh -l admin 192.168.10.1` 與 `ssh -l admin 192.168.10.2` 皆可成功登入，且兩台 `show ip ssh` 顯示 `SSH Enabled - version 2.0`；嘗試 `telnet 192.168.10.1` 會被拒絕。
6. **TFTP**：`SRV-LOCAL` → `Services` → `TFTP` 檔案清單中看得到 `R1-backup.cfg`。

## 提示

**L1（方向）**
- PC1 ping 不到 `198.51.100.100` 時，先分兩段查：是 DNS 沒解析出來，還是 IP 本身不通（直接 `ping 198.51.100.100`）？
- 如果直接 ping IP 也不通，檢查 R1 有沒有 default route、`ip nat inside`/`outside` 有沒有設反、ACL wildcard 有沒有寫成子網路遮罩。
- NTP 在 Packet Tracer 需要一點模擬時間才會從 unsynchronized 變 synchronized，善用左下角 **Fast Forward Time** 按鈕。

**L2（具體）**
- R1 PAT 核心指令：`ip nat inside source list 1 interface GigabitEthernet0/1 overload`（別忘了 `overload` 與 `access-list 1 permit 192.168.10.0 0.0.0.255`）。
- R1 Syslog 核心指令：`logging host 192.168.10.10` 與 `service timestamps log datetime msec`（建議加 `msec`）。
- SSH 四步：`hostname` → `ip domain-name` → `crypto key generate rsa`（2048）→ `ip ssh version 2` + VTY `login local` + `transport input ssh`。

**L3（近乎答案，用了這級 XP 減半）**
- R1 關鍵設定骨架：
  - `ip dhcp excluded-address 192.168.10.1 192.168.10.50` + `ip dhcp pool LAN10`（`network 192.168.10.0 255.255.255.0`、`default-router 192.168.10.1`、`dns-server 192.168.10.10`）
  - `access-list 1 permit 192.168.10.0 0.0.0.255` + `ip nat inside source list 1 interface g0/1 overload`
  - `ntp server 192.168.10.10`、`logging host 192.168.10.10`
  - 最後在 privileged EXEC 執行 `copy running-config tftp:` 傳到 `192.168.10.10`。

## AI-ONLY

<!-- AI-ONLY -->

### 完整參考設定（Packet Tracer 2911 / 2960 相容）

**R1 (2911)**
```
hostname R1
ip domain-name packetcity.local
enable secret LabEnable2026
username admin secret LabPass2026
!
ip dhcp excluded-address 192.168.10.1 192.168.10.50
ip dhcp pool LAN10
 network 192.168.10.0 255.255.255.0
 default-router 192.168.10.1
 dns-server 192.168.10.10
!
interface GigabitEthernet0/0
 ip address 192.168.10.1 255.255.255.0
 ip nat inside
 no shutdown
!
interface GigabitEthernet0/1
 ip address 203.0.113.1 255.255.255.252
 ip nat outside
 no shutdown
!
ip route 0.0.0.0 0.0.0.0 203.0.113.2
access-list 1 permit 192.168.10.0 0.0.0.255
ip nat inside source list 1 interface GigabitEthernet0/1 overload
!
ntp server 192.168.10.10
service timestamps log datetime msec
logging buffered
logging host 192.168.10.10
logging trap informational
!
crypto key generate rsa
! (輸入 2048)
ip ssh version 2
!
line vty 0 15
 login local
 transport input ssh
```

**SW1 (2960)**
```
hostname SW1
ip domain-name packetcity.local
enable secret LabEnable2026
username admin secret LabPass2026
!
interface Vlan1
 ip address 192.168.10.2 255.255.255.0
 no shutdown
!
ip default-gateway 192.168.10.1
crypto key generate rsa
! (輸入 2048)
ip ssh version 2
!
line vty 0 15
 login local
 transport input ssh
```

**ISP (2911)**
```
hostname ISP
interface GigabitEthernet0/0
 ip address 203.0.113.2 255.255.255.252
 no shutdown
interface GigabitEthernet0/1
 ip address 198.51.100.1 255.255.255.0
 no shutdown
```

### 常見錯誤輸出與診斷方向

| 現象 | 可能原因與診斷 |
|---|---|
| PC1 拿到 `169.254.x.x` 或 `0.0.0.0` | R1 G0/0 沒 `no shutdown`、線材接錯（Packet Tracer 連線燈紅色／琥珀色）、pool `network` 打錯、PC1 沒切到 DHCP |
| PC1 ping `198.51.100.100` 逾時，`show ip nat translations` 空白 | `ip nat inside/outside` 漏設或設反；ACL wildcard 寫成 `255.255.255.0`；PAT 少 `overload` 或介面寫錯；R1 沒預設路由 |
| translations 有條目但 ping 仍不通 | EXT-WEB 的 gateway 沒設；ISP G0/1 沒 `no shutdown` |
| `ping web.packetcity.local` 失敗但 ping IP 成功 | SRV-LOCAL 的 DNS 服務沒開、A record 打錯、DHCP pool 沒 `dns-server` |
| `crypto key generate rsa` 出現 `Please define a hostname other than Router.` 或 `Please define a domain-name first.` | 缺 hostname 或 `ip domain-name` |
| SSH 連線被拒 | VTY 沒 `login local`／`transport input ssh`、沒建立 `admin` 帳號、沒 RSA key；PC1 與 R1／SW1 位址不通 |
| `show ntp status` 一直 `unsynchronized` | SRV-LOCAL 的 NTP 服務沒開；PT 時間模擬較慢，按 Fast Forward Time（是否成功同步依 PT 版本，未能於本審查中實測） |
| TFTP 備份失敗 `Timed out` | SRV-LOCAL 的 TFTP 服務沒開或位址打錯 |

### 驗收與評分標準

- 玩家貼出 6 項驗證輸出（或截圖描述）：
  1. DHCP：`192.168.10.51`（確認有正確排除 `.1`–`.50`，沒有發到 `.1` 或 `.2` 或 `.10`）
  2. PAT + DNS：`ping web.packetcity.local` 通且 `show ip nat translations` 顯示 Inside global `203.0.113.1`
  3. NTP：`Clock is synchronized`
  4. Syslog：SRV-LOCAL 收到來自 `192.168.10.1` 的事件紀錄
  5. SSHv2：R1 與 SW1 皆可 SSHv2 登入、Telnet 被拒
  6. TFTP：SRV-LOCAL 看得到 `R1-backup.cfg`
- 6 項全達成且未用 L3 提示：+40 XP；用到 L3：+20 XP，並依卡關服務記錄 `weak_topics`。
- 提醒：本關不需要 `ntp source` 與 `clock summer-time`（Packet Tracer 可能不支援，本審查無法於 PT 實測確認）；玩家若遇到，請他略過，不影響驗收。

<!-- /AI-ONLY -->

## 來源

- Packet Tracer 的指令支援範圍無官方完整清單可查；本關使用的指令（`ip nat inside source ... overload`、`ip dhcp pool`、`logging host`、`ntp server`、`copy running-config tftp:`、`crypto key generate rsa`、`ip ssh version 2`）是 PT 教學實驗常見指令（例如 Cisco Networking Academy 的 NTP 與 SSH Packet Tracer 實驗），但**未在 Packet Tracer 實測**；玩家若遇到不支援的指令，請回報。
- Cisco IOS IP Addressing Services Configuration Guide — NAT & DHCP：https://www.cisco.com/c/en/us/td/docs/ios-xml/ios/ipaddr_nat/configuration/15-mt/nat-15-mt-book/iadnat-addr-consv.html
- Cisco CCNA 200-301 v1.1 Exam Topics（Exam 4.1, 4.2, 4.3, 4.5, 4.6, 4.8, 4.9）：https://learningnetwork.cisco.com/s/ccna-exam-topics
