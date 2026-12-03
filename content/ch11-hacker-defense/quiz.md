---
id: ch11-quiz
title: 駭客攻防戰 章節測驗
chapter: ch11-hacker-defense
questions: 15
pass: 80%
xp: 50
---

# 第 11 章測驗：駭客攻防戰（Dr. Dot 主考）

> Dr. Dot：「題目與選項一律英文，這是考場的規矩。解析才是中文。標示 Choose two 或 Choose three 的題目必須全對才算對。」
> 通過標準：80% 以上（15 題中答對 12 題）。涵蓋考綱 5.1（CIA／概念／攻擊，Q1–Q3）、5.2 & 5.4（資安計畫／MFA／憑證，Q4–Q5）、5.8（AAA 與 RADIUS vs TACACS+，Q6–Q7）、5.7（Port Security、DHCP Snooping、DAI，Q8–Q15）。其中 Q9、Q11、Q13、Q15 為 CLI 輸出判讀或排錯情境題。多選題：Q3、Q7、Q12、Q14。

---

### Q1 [security-concepts] [難度 1]
An unpatched web server flaw could allow an attacker to gain shell access. A security researcher publishes a Python script that takes advantage of this flaw, and a hacker group actively scans the Internet looking for unpatched servers. Respectively, what are the flaw, the script, and the potential for the flaw to be leveraged?

A. Threat; vulnerability; exploit
B. Vulnerability; exploit; threat
C. Exploit; threat; mitigation technique
D. Mitigation technique; vulnerability; exploit

<!-- AI-ONLY -->
答案：B
中文大意：未修補的伺服器缺陷、利用該缺陷的腳本、以及該缺陷可能被利用的潛在風險，依序對應哪三個名詞？
解析：系統本身的缺陷是 **vulnerability（弱點）**；用來利用弱點的工具或腳本是 **exploit（利用手段）**；弱點可能被利用的潛在風險是 **threat（威脅）**；修補或防火牆規則則是 mitigation technique（緩解措施）。
<!-- /AI-ONLY -->

### Q2 [attack-types] [難度 1]
Which malware type is standalone, does not require a host program, and can replicate itself across a network without user interaction?

A. Virus
B. Worm
C. Trojan horse
D. Phishing

<!-- AI-ONLY -->
答案：B
中文大意：哪一種惡意軟體不需依附宿主程式，也不需使用者操作就能自行在網路擴散？
解析：**Worm（蠕蟲）**是獨立程式，能自行利用漏洞在網路散播（擴散流量甚至本身就會造成網路壅塞）。Virus 需要依附宿主程式並透過使用者分享／執行散播；Trojan horse（木馬）偽裝成合法軟體誘騙使用者執行；Phishing 屬社交工程而非惡意軟體分類。
<!-- /AI-ONLY -->

### Q3 [attack-types-cia] [難度 2]
Which two statements accurately match an attack to the CIA triad pillar(s) it primarily threatens? (Choose two.)

A. A TCP SYN flood primarily threatens Availability.
B. ARP poisoning (man-in-the-middle) primarily threatens Confidentiality and Integrity.
C. DHCP exhaustion (starvation) primarily threatens Confidentiality only.
D. Reconnaissance via `whois` directly destroys data Integrity.
E. DDoS attacks using a botnet primarily threaten Integrity rather than Availability.

<!-- AI-ONLY -->
答案：A、B
中文大意：下列哪兩項正確配對了攻擊類型與主要威脅的 CIA 項目？（選兩個）
解析：TCP SYN flood 塞滿連線表屬於 DoS，破壞 **Availability**（A 正確）；ARP poisoning 讓攻擊者成為 MITM 竊聽與竄改封包，破壞 **Confidentiality 與 Integrity**（B 正確）。C 錯：DHCP exhaustion 把位址池吃光讓合法主機拿不到 IP，屬 DoS（打 Availability）；D 錯：reconnaissance 蒐集公開資訊本身不直接破壞資料完整性；E 錯：DDoS 主要打 Availability。
<!-- /AI-ONLY -->

### Q4 [mfa-passwords] [難度 2]
A server room door requires employees to scan their smart badge and enter a 6-digit PIN. Which security program element and authentication factor categories are being used?

A. User awareness; something you are + something you are
B. Physical access control; something you have + something you know (MFA)
C. User training; something you know + something you know
D. Physical access control; single-factor authentication

<!-- AI-ONLY -->
答案：B
中文大意：機房門禁要求刷門禁卡並輸入 6 位數 PIN 碼，這屬於哪項資安計畫要素與哪些認證因素？
解析：管制機房實體進出屬於 **physical access control**；門禁卡屬於 **something you have**，PIN 屬於 **something you know**，跨越兩個不同類別因此構成 **MFA（2FA）**。（若只用指紋 + 視網膜則同屬 something you are，不算 MFA。）
<!-- /AI-ONLY -->

### Q5 [security-program] [難度 1]
An IT security team sends simulated, harmless phishing emails to employees and notifies anyone who clicks the link about red flags to watch for. Which security program element does this represent?

A. Physical access control
B. User awareness
C. Dynamic ARP Inspection
D. Accounting

<!-- AI-ONLY -->
答案：B
中文大意：資安團隊寄送無害的模擬釣魚信，對點擊者提醒風險徵兆，這屬於資安計畫的哪一項？
解析：讓員工認識潛在威脅與警覺徵兆屬於 **user awareness（使用者認知）**（較正式的定期課程與政策教學則偏向 user training）。
<!-- /AI-ONLY -->

### Q6 [aaa] [難度 1]
In an AAA framework, which component records when a network administrator logged in, which commands were executed, and when the session ended?

A. Authentication
B. Authorization
C. Accounting
D. Availability

<!-- AI-ONLY -->
答案：C
中文大意：在 AAA 架構中，哪一項負責記錄管理員何時登入、執行了哪些指令與何時登出？
解析：Authentication 驗證「你是誰」、Authorization 控制「你能做什麼」、**Accounting（記帳／稽核）**記錄「你做了什麼」。Availability 是 CIA 的 A，不要與 AAA 混淆。
<!-- /AI-ONLY -->

### Q7 [radius-tacacs] [難度 2]
Which two statements accurately compare **TACACS+** and **RADIUS**? (Choose two.)

A. TACACS+ uses TCP port 49 and encrypts the entire packet body.
B. RADIUS uses UDP ports 1812 and 1813 and encrypts only the password in the Access-Request packet.
C. RADIUS separates Authentication and Authorization, making it ideal for per-command CLI authorization.
D. TACACS+ combines Authentication and Authorization into a single UDP exchange.
E. RADIUS uses TCP port 49 and is Cisco-proprietary.

<!-- AI-ONLY -->
答案：A、B
中文大意：下列哪兩項正確比較 TACACS+ 與 RADIUS？（選兩個）
解析：TACACS+（Cisco 開發、RFC 8907）使用 **TCP 49**、**加密整個封包本文**，且分離三個 A 支援逐條指令授權（A 對、D 錯）；RADIUS（開放標準、RFC 2865/2866）使用 **UDP 1812／1813**、**只加密密碼**且將認證與授權合併（B 對、C/E 錯）。
<!-- /AI-ONLY -->

### Q8 [port-security-defaults] [難度 2]
An administrator configures `switchport mode access` and `switchport port-security` on `Gi0/5` without entering any additional port-security subcommands. A second host with a different MAC address later connects to `Gi0/5`. What happens?

A. The switch allows up to 2 MAC addresses by default and forwards both hosts' frames.
B. The switch drops the unauthorized frame silently without logging or incrementing the violation counter.
C. The switch puts `Gi0/5` into the `err-disabled` (`Secure-shutdown`) state and logs a security violation.
D. The switch rejects the `switchport port-security` command because `Gi0/5` is an access port.

<!-- AI-ONLY -->
答案：C
中文大意：在已設為 `switchport mode access` 的 `Gi0/5` 上只輸入 `switchport port-security`，第二台不同 MAC 主機接上時會怎樣？
解析：Port security 的預設值為 **maximum = 1**、**violation mode = shutdown**。第二個 MAC 觸發違規後，介面立刻進入 **`err-disabled`（`Secure-shutdown`）** 並發出 syslog／SNMP 通知。B 描述的是 `protect` 模式；D 錯（只有 `dynamic auto`/`desirable` 才會被拒絕，靜態 access 合法）。
<!-- /AI-ONLY -->

### Q9 [port-security-cli] [難度 2]
Refer to the exhibit. How many MAC addresses on `Gi0/1` were learned dynamically (and converted to sticky), and what happens if a fifth unique MAC address sends a frame into `Gi0/1`?

```
SW2# show port-security interface GigabitEthernet0/1
Port Security              : Enabled
Port Status                : Secure-up
Violation Mode             : Restrict
Aging Time                 : 0 mins
Aging Type                 : Absolute
SecureStatic Address Aging : Disabled
Maximum MAC Addresses      : 4
Total MAC Addresses        : 4
Configured MAC Addresses   : 1
Sticky MAC Addresses       : 3
Security Violation Count   : 0
```

A. 1 dynamically learned; the port enters `err-disabled`
B. 3 dynamically learned (sticky); the switch drops the unauthorized frame, logs a message, increments the violation counter, and keeps `Gi0/1` up
C. 4 dynamically learned; the switch drops the frame silently with no log and no counter increment
D. 3 dynamically learned; the sticky MACs will age out automatically if `aging static` is enabled

<!-- AI-ONLY -->
答案：B
中文大意：參考 `show port-security interface` 輸出，`Gi0/1` 有幾個 MAC 是動態學到（並轉成 sticky）的？第 5 個 MAC 進來會發生什麼事？
解析：Total 4 = Configured 1（手動靜態）+ **Sticky 3（動態學到並寫入 running-config）**。因為 Violation Mode 是 **Restrict**，第 5 個 MAC 的 frame 會被丟棄、產生 syslog、Security Violation Count 加 1，但介面維持 **Secure-up**（不會 err-disabled）。另外依 Cisco 文件，即使啟用 `aging static`，sticky 位址也不會老化（D 錯）。
<!-- /AI-ONLY -->

### Q10 [port-security-recovery] [難度 2]
A switch port using dynamic port security entered the `err-disabled` state after an unauthorized laptop was plugged in. Which sequence properly recovers the port?

A. Unplug the unauthorized laptop; the port automatically returns to `up/up` immediately.
B. Run `no shutdown` while the unauthorized laptop is still plugged in.
C. Disconnect the unauthorized laptop first, then issue `shutdown` followed by `no shutdown` on the interface (or wait for `errdisable recovery cause psecure-violation` if enabled).
D. Run `clear ip dhcp binding *` on the switch.

<!-- AI-ONLY -->
答案：C
中文大意：啟用動態 port security 的介面因未授權筆電進入 `err-disabled`，正確的恢復順序是什麼？
解析：必須**先移除違規裝置**，再執行 `shutdown` → `no shutdown`（或等已啟用的 `errdisable recovery cause psecure-violation`，預設 300 秒）。只拔線介面不會自己起來（A 錯）；裝置沒拔就重開，動態學來的原 MAC 已清空，違規筆電反而可能被學成合法 MAC（B 錯）。
<!-- /AI-ONLY -->

### Q11 [dhcp-snooping-cli] [難度 2]
Refer to the exhibit. After an engineer enables DHCP snooping on SW1, clients in VLAN 10 can no longer obtain IP addresses from the legitimate DHCP server connected to `Gi0/1`, and `show ip dhcp snooping binding` is empty. What is the root cause?

```
SW1# show ip dhcp snooping
Switch DHCP snooping is enabled
DHCP snooping is configured on following VLANs:
10
Insertion of option 82 is disabled
Interface                  Trusted    Allow option    Rate limit (pps)
-----------------------    -------    ------------    ----------------
GigabitEthernet0/2         no         no              10
```

A. `no ip dhcp snooping information option` broke DHCP.
B. `Gi0/1` (facing the legitimate DHCP server) is still untrusted by default, so SW1 drops all `DHCPOFFER` and `DHCPACK` messages arriving on `Gi0/1`.
C. `Gi0/2` must be configured as `trusted` so clients can send `DHCPDISCOVER`.
D. DHCP snooping does not support VLAN 10.

<!-- AI-ONLY -->
答案：B
中文大意：啟用 DHCP snooping 後 VLAN 10 用戶拿不到 IP，binding 表為空，依輸出根因為何？
解析：所有介面預設皆為 untrusted；輸出中只看到 `Gi0/2`，完全沒有 `Gi0/1` 被設為 `Trusted: yes`。因此合法伺服器從 `Gi0/1` 送回的 `DHCPOFFER`／`DHCPACK` 全被當成冒牌伺服器訊息丟棄。修正：在 `Gi0/1` 下 `ip dhcp snooping trust`。
<!-- /AI-ONLY -->

### Q12 [dhcp-snooping-messages] [難度 2]
Which three DHCP message types are always discarded by DHCP snooping when received on an **untrusted** port? (Choose three.)

A. `DHCPDISCOVER`
B. `DHCPOFFER`
C. `DHCPREQUEST`
D. `DHCPACK`
E. `DHCPNAK`
F. `DHCPRELEASE`

<!-- AI-ONLY -->
答案：B、D、E
中文大意：在 untrusted 介面收到哪三種 DHCP 訊息時，DHCP snooping 會一律丟棄？（選三個）
解析：**伺服器發出的訊息**（`DHCPOFFER`、`DHCPACK`、`DHCPNAK`）在 untrusted 口一律直接丟棄。用戶端訊息（`DISCOVER`、`REQUEST`、`RELEASE`、`DECLINE`）則會進一步檢查 MAC／CHADDR 或比對 binding table。
<!-- /AI-ONLY -->

### Q13 [dai-validate-cli] [難度 3]
An engineer wants to enable all three optional DAI validation checks (`src-mac`, `dst-mac`, and `ip`) on SW1, and enters them on three separate lines. Refer to the resulting verification output. Why are two checks still `Disabled`?

```
SW1(config)# ip arp inspection validate src-mac
SW1(config)# ip arp inspection validate dst-mac
SW1(config)# ip arp inspection validate ip

SW1# show ip arp inspection vlan 10
Source Mac Validation      : Disabled
Destination Mac Validation : Disabled
IP Address Validation      : Enabled
```

A. Catalyst switches only allow one validation check at a time.
B. Each `ip arp inspection validate` command overwrites the previous one; all desired options must be entered on a single line (`ip arp inspection validate src-mac dst-mac ip`).
C. `src-mac` and `dst-mac` only work on trusted interfaces.
D. You must first run `ip arp inspection` globally before enabling `src-mac`.

<!-- AI-ONLY -->
答案：B
中文大意：工程師分三行輸入 DAI 的 `validate` 指令，結果前兩項都是 Disabled、只剩 `IP Address Validation : Enabled`，為什麼？
解析：`ip arp inspection validate` 後下的指令會**覆蓋**前一條設定，因此要同時啟用多個檢查必須寫在同一行：`ip arp inspection validate src-mac dst-mac ip`。另外 D 也埋了陷阱：DAI 沒有全域啟用指令，只有 `ip arp inspection vlan <id>`。
<!-- /AI-ONLY -->

### Q14 [dai-concepts] [難度 2]
Which two statements about Dynamic ARP Inspection (DAI) are true on real Cisco IOS switches? (Choose two.)

A. DAI has a global enable command (`ip arp inspection`) that must be entered in addition to `ip arp inspection vlan`.
B. By default, untrusted ports have an ARP rate limit of 15 pps, while trusted ports have no rate limit (`None`).
C. DAI relies on the DHCP snooping binding table (and optional ARP ACLs) to validate the sender MAC and sender IP of ARP packets on untrusted ports.
D. DAI checks the Layer 3 IP header of every ARP packet.
E. Adding the `static` keyword to `ip arp inspection filter` tells DAI to fall back to the DHCP snooping binding table if the ARP ACL does not match.

<!-- AI-ONLY -->
答案：B、C
中文大意：在真實 Cisco IOS 交換器上，關於 DAI 哪兩項敘述正確？（選兩個）
解析：DAI 預設在 untrusted 口限速 **15 pps**、trusted 口不限速（B 正確）；並以 **DHCP snooping binding table**（加上選用 ARP ACL）驗證 untrusted 口 ARP 的 sender MAC 與 sender IP（C 正確）。A 錯（DAI 沒有全域啟用指令）；D 錯（ARP 沒有 IP 標頭）；E 錯（不加 `static` 才會 fallback 到 binding table，加上 `static` 反而會跳過 binding table 直接丟棄未命中 ARP ACL 的封包）。
<!-- /AI-ONLY -->

### Q15 [errdisable-causes] [難度 3]
Refer to the syslog excerpt below. What caused `Gi0/3` to shut down, and which global command enables automatic recovery for this specific cause?

```
%SW_DAI-4-PACKET_RATE_EXCEEDED: 21 packets received in 412 milliseconds on Gi0/3.
%PM-4-ERR_DISABLE: arp-inspection error detected on Gi0/3, putting Gi0/3 in err-disable state
```

A. Port security violation; `errdisable recovery cause psecure-violation`
B. DHCP snooping rate limit exceeded; `errdisable recovery cause dhcp-rate-limit`
C. DAI ARP packet rate limit exceeded; `errdisable recovery cause arp-inspection`
D. BPDU Guard triggered; `errdisable recovery cause bpduguard`

<!-- AI-ONLY -->
答案：C
中文大意：參考 syslog 輸出，`Gi0/3` 為何被關閉？哪條全域指令可針對此原因啟用自動恢復？
解析：`%SW_DAI-4-PACKET_RATE_EXCEEDED` 與 `arp-inspection error detected` 代表該介面收到的 ARP 封包速率超過 DAI 門檻而被 err-disabled；自動恢復的 cause 名稱正是 **`errdisable recovery cause arp-inspection`**。（區分三兄弟：`psecure-violation`、`dhcp-rate-limit`、`arp-inspection`。）
<!-- /AI-ONLY -->

## 來源

- 各題依據見對應 lesson 的 `## 來源`（Cisco Port Security／DHCP Snooping／DAI 設定指南、RFC 2865／2131／3046／8907）；原文未直接開啟，細節以官方文件為準。
