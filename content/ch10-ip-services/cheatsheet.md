# 第 10 章小抄：IP 服務中心（IP Services）

> 對應 CCNA 200-301 v1.1 Exam Topics **4.1 – 4.9**（佔分 10%）

## 1. 必背協定、傳輸層與預設 Port

| 協定 | 傳輸層 / Port | 核心用途與考試關鍵點 |
|---|---|---|
| **NTP** | **UDP 123** | 校時；只傳 **UTC**（時區另設 `clock timezone`）；Stratum 0 = 原子鐘，1–15 可用，16 不可靠；`ntp master` 預設 stratum **8** |
| **DNS** | **UDP 53**（>512B 或 zone transfer 用 **TCP 53**） | 名稱解析：`A` = IPv4、`AAAA` = IPv6、`CNAME` = 別名；路由器預設只轉發不需設 DNS |
| **DHCP** | **UDP 67 (Server) / UDP 68 (Client)** | DORA：初次 **Discover** 與 **Request** 必為 broadcast（T1=50% 續約 Request 為 unicast，T2=87.5% 轉 broadcast）；Offer/Ack 視 broadcast flag；失敗拿 APIPA `169.254.0.0/16` |
| **SNMP** | **UDP 161 (Agent) / UDP 162 (NMS)** | 讀 = Get/GetNext/GetBulk；寫 = Set；通報（Agent→NMS）= **Trap**（不確認）與 **Inform**（要 Response 確認）；v1/v2c 明文 community，**v3 `authPriv`（`priv`）** 才認證＋加密 |
| **Syslog** | **UDP 514** | 格式 `%FACILITY-SEVERITY-MNEMONIC: description`；預設開 **Console (0–7)** 與 **Buffer**；`logging trap` 預設 **6 (informational)**；VTY 連線要下 `terminal monitor` |
| **SSH / Telnet** | **TCP 22 (SSH) / TCP 23 (Telnet)** | SSH 加密、Telnet 明文；SSH 須 `hostname` + `ip domain-name` + `crypto key generate rsa`（建議 2048，v2 門檻 768）+ `login local` + `transport input ssh`；K9 映像才支援 |
| **FTP** | **TCP 21 (Control) / TCP 20 (Active Data)** | 有帳密驗證、可列目錄/建刪目錄；**Active** 由 Server 從 TCP 20 連 Client；**Passive** 由 Client 連 Server 臨時高埠（>1023，穿透防火牆）；**FTPS ≠ SFTP** |
| **TFTP** | **UDP 69** | 無驗證、只能複製檔案、應用層 **lock-step** 逐包 Ack；IOS 備份/升級用 `copy tftp: flash:` + `boot system` + `write memory` |

## 2. Syslog Severity Levels（0–7，數字越小越嚴重）

> 口訣：**E**very **A**wesome **C**isco **E**ngineer **W**ill **N**eed **I**ce cream **D**aily

| Level | 名稱 | 說明 |
|---|---|---|
| **0** | **Emergency** | 系統無法使用 |
| **1** | **Alert** | 必須立刻採取行動 |
| **2** | **Critical** | 嚴重狀況 |
| **3** | **Error** | 錯誤狀況 |
| **4** | **Warning** | 警告狀況 |
| **5** | **Notification**（RFC 稱 Notice） | 正常但重大事件（如介面 `shutdown` / `CONFIG_I`） |
| **6** | **Informational** | 一般資訊（`logging trap` 預設值） |
| **7** | **Debugging** | 除錯細節（Console 預設值） |

> 陷阱：設定 `logging buffered 4` 會記錄 **0 到 4**（該級及更嚴重），不含 5–7。

## 3. NAT 與 PAT 速查

### 四個位址名字
| 名稱 | 定義 | 範例（PC `192.168.10.11` 連 `198.51.100.53`，對外轉成 `203.0.113.11`） |
|---|---|---|
| **Inside Local** | 內網主機的真實 IP（翻譯前） | `192.168.10.11` |
| **Inside Global** | 內網主機在外部被看到的 IP（翻譯後） | `203.0.113.11` |
| **Outside Local** | 外網主機在內部看到的 IP | `198.51.100.53` |
| **Outside Global** | 外網主機的真實 IP（CCNA 範圍內同 Outside Local） | `198.51.100.53` |

### 三種 NAT 設定與比較
- **必要前提**：內網介面 `ip nat inside`，外網介面 `ip nat outside`。
- **Static NAT（1:1，雙向，永久）**：`ip nat inside source static <inside-local> <inside-global>`（指令先本後公，表格先公後本；`clear ip nat translation *` 清不掉 static）。
- **Dynamic NAT（1:1，暫時，可能 pool exhaustion 丟包）**：`access-list 1 permit <net> <wildcard>` + `ip nat pool <name> <start> <end> prefix-length <n>` + `ip nat inside source list 1 pool <name>`。（ACL `deny` = 不翻譯，**不是**丟棄！）
- **PAT / NAT Overload（多對一，改 port）**：結尾加 `overload`（`... pool <name> overload` 或 `... interface g0/0 overload`）。

## 4. 關鍵設定指令速覽

```cisco
! NTP（含認證四件套：開、造、信、用）
clock timezone TPE 8
ntp authenticate
ntp authentication-key 1 md5 Pa55w0rd
ntp trusted-key 1
ntp server 10.0.12.1 key 1        ! Client 模式（無 ntp client 指令）
ntp master 5                      ! 無上游時當 server（預設 stratum 8）

! DHCP Server & Relay & Client
ip dhcp excluded-address 192.168.10.1 192.168.10.10
ip dhcp pool LAN10
 network 192.168.10.0 255.255.255.0
 default-router 192.168.10.1
 dns-server 192.168.10.10
 lease 0 8 0                      ! 天 時 分（預設 1 天）
interface g0/1                    ! 面向 client 的介面設 relay
 ip helper-address 10.0.12.1
interface g0/0                    ! 路由器當 client
 ip address dhcp

! SSHv2（L2 Switch 記得加 SVI + ip default-gateway）
hostname SW1
ip domain-name lab.example
crypto key generate rsa           ! 2048 bits
ip ssh version 2
username admin secret Pa55w0rd
line vty 0 15
 login local
 transport input ssh
 access-class 10 in               ! VTY 用 access-class，非 ip access-group
```

## 5. QoS 核心速查（Exam 4.7）

- **語音建議門檻（1-30-150）**：Packet loss **≤ 1%**、Jitter **≤ 30 ms**、One-way delay **≤ 150 ms**。
- **CoS / PCP（L2，802.1Q 內 3 bit，0–7）**：僅存在於 trunk 或 voice VLAN（`switchport voice vlan` 仍是 access port）；**5 = Voice**、**4 = Video**、**3 = Call Signaling**、**0 = Best Effort**。
- **DSCP（L3，IP 標頭 6 bit，0–63）**：跨路由器保留。
  - **DF** = `0`（Best Effort）
  - **EF** = **`46`**（`101110`，Voice）
  - **AFxy** = **`8x + 2y`**（x = class 1–4 越大越好；y = drop precedence 1–3 越大越先丟；最好 **AF41 = 34**，最差 **AF13 = 14**）
  - **CSn** = `8 × n`（Call Signaling：RFC 4594 = **CS5 (40)**，Cisco SRND = **CS3 (24)**；Network Control = **CS6 (48)**）
- **信任邊界（Trust Boundary）**：信任 IP 電話，**不信任 PC**。
- **佇列與排程**：預設 **FIFO** → **CBWFQ**（每類別保證頻寬）→ **LLQ**（加 strict priority queue 給語音，搭配內建 policing 防止 starvation）。
- **壅塞避免與速率控制**：
  - **Tail Drop** → 引發 **TCP Global Synchronization** → 用 **RED / WRED**（WRED 依 DSCP/AF drop precedence 提早丟棄）緩解。
  - **Policing**（入/出皆可，超速直接 **drop** 或重標）vs **Shaping**（僅出方向，超速 **buffer/delay** 平滑送出）。

## 6. 易混淆比較

| 容易搞混 | 差在哪 |
|---|---|
| `ntp server` / `ntp master` / `ntp peer` | client 模式／自己當時間來源（預設 stratum 8）／同層互相對時；沒有 `ntp client` |
| `ip dns server` / `ip name-server` / `ip host` | 回答別人／我去問誰／手寫記錄 |
| Trap / Inform | 都是 Agent -> NMS（UDP 162）；Trap 不確認，Inform 要 Response |
| FTP / FTPS / SFTP | TCP 21+20（或 passive 高埠）／FTP 加 TLS／跑在 SSH 上的另一個協定 |
| `access-class` / `ip access-group` | 套在 VTY 線路／套在介面 |
| Inside local / Inside global | 翻譯前（真實位址）／翻譯後（外界看到） |
| Static NAT / Dynamic NAT / PAT | 1:1 永久雙向／1:1 暫時，pool 用光就丟包／多對一，靠 port 區分（`overload`） |
| Policing / Shaping | 超速就丟（入出皆可）／超速先緩衝（只做出方向） |
| RED/WRED / CBWFQ/LLQ | 丟棄機制／排隊排程機制 |
| CoS / DSCP | L2 802.1Q 內 3 bit（trunk 才有）／L3 IP 標頭 6 bit（可跨路由器） |

## 7. 考前 10 秒檢查

1. NAT：inside／outside 介面都設了嗎？ACL 用 wildcard 嗎？`show ip nat translations` 欄位是 global 在前、local 在後。
2. DHCP relay：`ip helper-address` 在**面向 client** 的介面、填 server IP。
3. SSH：hostname -> domain-name -> RSA key -> `login local` + `transport input ssh`；L2 交換器要 SVI + `ip default-gateway`。
4. NTP 認證缺一不可：`ntp authenticate`、`authentication-key`、`trusted-key`、`ntp server ... key`。
5. Syslog level 是「該級與更嚴重」：`logging buffered 4` = 0–4；`logging trap` 預設 6。
6. 語音門檻 1-30-150；DSCP：EF = 46、AFxy = 8x + 2y、CSn = 8n；標 EF 不等於有優先權，還要 LLQ。
