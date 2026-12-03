---
id: ch11-l07
title: DHCP Snooping 設定、binding table、rate limit 與 Option 82
days: [50]
videos: [qYYeg2kz1yE]
exam: [5.7]
xp: 10
---

# DHCP Snooping 設定、binding table、rate limit 與 Option 82

## 故事鉤子

Rooty 把一張紙條丟給你：「三步驟：開功能、指定 VLAN、信任上行口。漏一步，整層樓就沒 IP。」Switchy 小聲補一句：「還有個叫 Option 82 的小搗蛋，等一下會讓你的 DHCP 靜靜失效。」

## 比喻

叮！Binding table 是大樓的「住戶登記簿」：哪個房號（interface）、哪張身分證（MAC）、發了哪把鑰匙（IP）、多久到期（lease）。Rate limit 像「每秒最多遞幾張申請單」，超過就把窗口關起來。Option 82 像郵局在每封信背面加蓋「此信經由某分局轉送」的章，沒有分局的地方亂蓋章，收件方反而覺得可疑。比喻在此為止：Option 82 是 DHCP 訊息裡的一個選項欄位，rate limit 的單位是封包數，不是申請單張數。

## 正式說明

**設定三步驟：**
1. 全域啟用：`ip dhcp snooping`
2. 指定 VLAN：`ip dhcp snooping vlan <id>`
3. 信任上行口：介面下 `ip dhcp snooping trust`

**Rate limiting**：介面下 `ip dhcp snooping limit rate <pps>`（Catalyst 常見範圍 1–2048 pps；預設不限速），限制每秒 DHCP 訊息數（pps＝packets per second）。**超過就把介面 err-disabled**；可手動 `shutdown`／`no shutdown`，或 `errdisable recovery cause dhcp-rate-limit` 自動恢復。實務上不能設太低（合法 DHCP 也會被擋），實驗為了示範才設低值。這是擋住「同時偽造 MAC 與 CHADDR 的耗盡攻擊」的關鍵。

**Option 82（DHCP relay agent information option，RFC 3046）**：記錄是哪個 relay agent、哪個介面、哪個 VLAN 收到用戶端訊息。
- 啟用 snooping 後，Cisco 交換器**預設會替它收到的用戶端 DHCP 訊息插入 Option 82**，即使它不是 relay agent。
- 預設**會丟棄在 untrusted 口收到、帶有 Option 82 的訊息**。
- 於是：下游交換器加了 Option 82 → 上游交換器在 untrusted 口收到就丟掉；或者到了不是 relay 的伺服器端，因訊息不是 relay agent 送出卻帶 Option 82，伺服器丟掉（syslog 可能出現類似 inconsistent relay information 的字樣）。
- 如果這台交換器不是 L3 relay，常見處理是在**每一台**執行 snooping 的交換器上輸入 `no ip dhcp snooping information option`。

**Binding table 的壽命**：它是交換器動態建立的資料庫；DAI 依賴它，所以實務上會用 `ip dhcp snooping database <url>` 把它寫到 flash、TFTP 等位置，重開機時交換器會讀回該檔重建（Cisco 文件，細節依平台而異，考試了解概念即可）。

## 指令與輸出

拓樸：`R1(DHCP 伺服器) -- Gi0/1 [SW1] Gi0/2 -- PC1`，VLAN 10，網段 192.168.10.0/24（RFC1918 範例）。

```
SW1(config)# ip dhcp snooping
SW1(config)# ip dhcp snooping vlan 10
SW1(config)# no ip dhcp snooping information option
SW1(config)# interface GigabitEthernet0/1
SW1(config-if)# description to-R1-DHCP-server
SW1(config-if)# ip dhcp snooping trust
SW1(config-if)# interface GigabitEthernet0/2
SW1(config-if)# ip dhcp snooping limit rate 15
SW1(config-if)# exit
SW1(config)# errdisable recovery cause dhcp-rate-limit
```

查看狀態：

```
SW1# show ip dhcp snooping
Switch DHCP snooping is enabled
DHCP snooping is configured on following VLANs:
10
DHCP snooping is operational on following VLANs:
10
DHCP snooping is configured on the following L3 Interfaces:

Insertion of option 82 is disabled
   circuit-id default format: vlan-mod-port
   remote-id: 0cab.cd00.0100 (MAC)
Option 82 on untrusted port is not allowed
Verification of hwaddr field is enabled
Verification of giaddr field is enabled
DHCP snooping trust/rate is configured on the following Interfaces:

Interface                  Trusted    Allow option    Rate limit (pps)
-----------------------    -------    ------------    ----------------
GigabitEthernet0/1         yes        yes             unlimited
GigabitEthernet0/2         no         no              15
```

（欄位細節會隨 IOS 版本略有不同，例如新版可能多出 `Smartlog` 等行。）

PC1 成功取得 IP 之後，binding table（注意：這張表的 MAC 用冒號格式顯示）：

```
SW1# show ip dhcp snooping binding
MacAddress          IpAddress        Lease(sec)  Type           VLAN  Interface
------------------  ---------------  ----------  -------------  ----  --------------------
00:50:79:66:68:01   192.168.10.11    86250       dhcp-snooping  10    GigabitEthernet0/2
Total number of bindings: 1
```

若 PC1 的介面收到超量 DHCP 訊息，會看到類似下列訊息，介面進入 err-disabled：

```
%PM-4-ERR_DISABLE: dhcp-rate-limit error detected on Gi0/2, putting Gi0/2 in err-disable state
```

## 考試會怎麼考

1. **漏指定 VLAN**：只打 `ip dhcp snooping` 不打 `ip dhcp snooping vlan 10`，該 VLAN 並沒有被保護。
2. **忘記 trust 上行口** → 合法 OFFER 被丟，用戶端拿不到 IP。這是最常見的故障。
3. **Rate limit 超標 → err-disabled**；恢復原因名稱是 `dhcp-rate-limit`（與 port security 的 `psecure-violation` 不同）。
4. CLI 判讀：看 `show ip dhcp snooping binding` 有沒有該 PC 的 MAC/IP；沒有就代表它沒走完整個 DORA，或介面沒被信任。
5. Option 82 陷阱：非 relay 的交換器串接時，用 `no ip dhcp snooping information option`。考試出現機率不高，但實作排錯很常見。

## Exam Keywords

| English term | 中文 | Definition |
|---|---|---|
| ip dhcp snooping | 全域啟用 | Enables DHCP snooping globally; it is not enough without the VLAN command. |
| ip dhcp snooping vlan | 指定 VLAN | Enables DHCP snooping on the specified VLANs. |
| ip dhcp snooping trust | 信任上行口 | Configures an interface as trusted. |
| DHCP snooping rate limiting | DHCP 限速 | Limits DHCP messages per second on an interface; the interface is err-disabled if the limit is exceeded. |
| ip dhcp snooping limit rate | 限速指令 | Sets the maximum DHCP messages per second (pps) allowed on the interface. |
| dhcp-rate-limit | dhcp-rate-limit | The errdisable recovery cause for DHCP snooping rate-limit violations. |
| Option 82 | Option 82 | The DHCP relay agent information option; it identifies the relay agent, interface and VLAN. |
| no ip dhcp snooping information option | 停用 Option 82 插入 | Stops the switch from adding Option 82 when it is not acting as a DHCP relay agent. |
| show ip dhcp snooping binding | 查看綁定表 | Displays the DHCP snooping binding table entries. |

## 記憶口訣

「**開、指、信**」：開全域、指 VLAN、信上行。
限速超標＝**關**門（err-disabled），原因叫 **dhcp-rate-limit**。

## Check-in

**Q1.** An administrator enters only `ip dhcp snooping` in global configuration mode. Is VLAN 10 now protected?
A. Yes, all VLANs are protected automatically once global snooping is enabled
B. No; you must also configure `ip dhcp snooping vlan 10` and `ip dhcp snooping trust` on the uplink port toward the DHCP server
C. Yes, as long as PortFast is enabled
D. No; DHCP snooping only protects VLAN 1

**Q2.** Clients in VLAN 10 cannot obtain IP addresses, and `show ip dhcp snooping binding` is empty. The legitimate DHCP server connects to `Gi0/1`. What should you check first?
A. Whether `Gi0/1` is configured with `ip dhcp snooping trust` (and whether Option 82 insertion needs `no ip dhcp snooping information option`)
B. Whether `Gi0/1` has `switchport port-security maximum 1`
C. Whether the client-facing ports are configured with `ip dhcp snooping trust`
D. Whether STP root guard is enabled on `Gi0/1`

**Q3.** Which global command enables automatic recovery for interfaces err-disabled due to exceeding the DHCP snooping rate limit?
A. `errdisable recovery cause psecure-violation`
B. `errdisable recovery cause dhcp-rate-limit`
C. `errdisable recovery cause arp-inspection`
D. `errdisable recovery cause dhcp-snooping`

<!-- AI-ONLY -->
**Q1 答案：B。** 中文大意：只打 `ip dhcp snooping` 就能保護 VLAN 10 嗎？不夠；還必須用 `ip dhcp snooping vlan 10` 指定 VLAN，並把朝向合法 DHCP 伺服器的上行口設為 `ip dhcp snooping trust`。
**Q2 答案：A。** 中文大意：VLAN 10 用戶拿不到 IP 且 binding 表為空，DHCP 伺服器接在 `Gi0/1`，最先該查什麼？檢查 `Gi0/1` 是否忘記設 `ip dhcp snooping trust`（未信任會丟掉合法 OFFER），以及若為非 relay 的純 L2 交換器是否需下 `no ip dhcp snooping information option`。
**Q3 答案：B。** 中文大意：因 DHCP 限速超標而 err-disabled 的介面，自動恢復的 cause 名稱是什麼？`errdisable recovery cause dhcp-rate-limit`（不是 `dhcp-snooping`）。
<!-- /AI-ONLY -->

## 來源

- Cisco Catalyst 9300 Configuration Guide（DHCP Snooping 設定、rate limit、binding database、Option 82）— https://www.cisco.com/c/en/us/td/docs/switches/lan/catalyst9300/software/release/16-12/configuration_guide/ip/b_1612_ip_9300_cg/configuring_dhcp.html （經 WebSearch 摘要確認）
- Cisco：Operate and Troubleshoot DHCP Snooping — https://www.cisco.com/c/en/us/support/docs/ip/dynamic-host-configuration-protocol-dhcp-dhcpv6/217055-operate-and-troubleshoot-dhcp-snooping.html ；IETF RFC 3046（DHCP Relay Agent Information Option / Option 82）— https://www.rfc-editor.org/rfc/rfc3046 （皆經 WebSearch 摘要確認，原文未直接開啟）。
