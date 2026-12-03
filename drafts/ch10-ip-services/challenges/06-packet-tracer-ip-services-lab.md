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

## 實作步驟

1. **建立拓樸與基礎連線**
   - 依上表拉好設備與線材（Router ↔ Server 或同層設備用跳線或自動線材即可），設好 R1、ISP、SW1、SRV-LOCAL、EXT-WEB 的介面 IP 與 `no shutdown`。
   - R1 設預設路由指向 ISP：`ip route 0.0.0.0 0.0.0.0 203.0.113.2`。
   - **重要**：ISP 上刻意**不設定**通往 `192.168.10.0/24` 的靜態路由，這正模擬真實網際網路丟棄私有位址的行為，只有 PAT 成功才通！
2. **開啟 SRV-LOCAL 的各項服務**
   - 在 Packet Tracer 點選 `SRV-LOCAL` → `Services` 分頁：
     - **NTP**：On。
     - **Syslog**：On。
     - **TFTP**：On。
     - **DNS**：On，新增一筆 A record：`web.packetcity.local` → `198.51.100.100`。
3. **在 R1 設定 DHCP Server**
   - 排除靜態區段：`ip dhcp excluded-address 192.168.10.1 192.168.10.50`（保留 50 個位址，剩下 `.51`–`.254` 共 204 個可用）。
   - 建立 pool `LAN10`：`network 192.168.10.0 255.255.255.0`、`default-router 192.168.10.1`、`dns-server 192.168.10.10`。
   - 將 PC1 的 IP Configuration 切到 **DHCP**，確認取得 `192.168.10.51`。
4. **在 R1 設定 PAT（NAT Overload）**
   - `G0/0` 下 `ip nat inside`、`G0/1` 下 `ip nat outside`。
   - 建立標準 ACL：`access-list 1 permit 192.168.10.0 0.0.0.255`。
   - 綁定介面版 PAT：`ip nat inside source list 1 interface GigabitEthernet0/1 overload`。
5. **在 R1 設定 NTP Client 與 Syslog Client**
   - NTP：`ntp server 192.168.10.10`（Packet Tracer 支援 `ntp server` 與 `show ntp status` / `show ntp associations`；注意 PT 不支援 `ntp source` 與 `clock summer-time`）。
   - Syslog：`service timestamps log datetime msec`、`logging host 192.168.10.10`、`logging trap informational`（若想看本機 buffer 亦加 `logging buffered`）。
6. **在 R1 與 SW1 設定 SSHv2**
   - 兩台皆設定非預設 `hostname`、`ip domain-name packetcity.local`、`crypto key generate rsa`（選 `2048` bits）、`ip ssh version 2`、`enable secret`、`username admin secret LabPass2026`，並在 `line vty 0 15`（或 2911 若僅支援 `0 4` 則設 `0 4`）下 `login local` 與 `transport input ssh`。
   - SW1 額外確認 `interface vlan 1` 已 `no shutdown` 且已設 `ip default-gateway 192.168.10.1`。
7. **TFTP 備份設定檔**
   - 在 R1 執行 `copy running-config tftp:`，遠端主機填 `192.168.10.10`，檔名填 `R1-backup.cfg`。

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
- R1 Syslog 核心指令：`logging host 192.168.10.10` 與 `service timestamps log datetime msec`（Packet Tracer 必須加 `msec`）。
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

### 驗收與評分標準

- 玩家貼出 6 項驗證輸出（或截圖描述）：
  1. DHCP：`192.168.10.51`（確認有正確排除 `.1`–`.50`，沒有發到 `.1` 或 `.2` 或 `.10`）
  2. PAT + DNS：`ping web.packetcity.local` 通且 `show ip nat translations` 顯示 Inside global `203.0.113.1`
  3. NTP：`Clock is synchronized`
  4. Syslog：SRV-LOCAL 收到來自 `192.168.10.1` 的事件紀錄
  5. SSHv2：R1 與 SW1 皆可 SSHv2 登入、Telnet 被拒
  6. TFTP：SRV-LOCAL 看得到 `R1-backup.cfg`
- 6 項全達成且未用 L3 提示：+40 XP；用到 L3：+20 XP，並依卡關服務記錄 `weak_topics`。
- 提醒：若玩家回報 Packet Tracer 裡 `ntp source` 或 `clock summer-time` 不能用，說明這是 Packet Tracer 模擬器已知限制，本關不需使用這些指令。

<!-- /AI-ONLY -->

## 來源

- Cisco Packet Tracer 2911 / 2960 / Server-PT 指令支援對照（`ip nat inside source ... overload`、`ip dhcp pool`、`logging host`、`ntp server`、`copy running-config tftp:`、`crypto key generate rsa`）。
- Cisco IOS IP Addressing Services Configuration Guide — NAT & DHCP：https://www.cisco.com/c/en/us/td/docs/ios-xml/ios/ipaddr_nat/configuration/15-mt/nat-15-mt-book/iadnat-addr-consv.html
- Cisco CCNA 200-301 v1.1 Exam Topics（Exam 4.1, 4.2, 4.3, 4.5, 4.6, 4.8, 4.9）：https://learningnetwork.cisco.com/s/ccna-exam-topics
