# 第 11 章速查表：駭客攻防戰（Security Fundamentals & L2 Security）

> 考綱範圍：CCNA 200-301 v1.1 **5.1**（安全概念與攻擊）、**5.2**（資安計畫）、**5.4**（密碼政策與 MFA）、**5.7**（Port Security／DHCP Snooping／DAI）、**5.8**（AAA）。

## 1. CIA 三角與四個核心詞（5.1）

- **CIA**：**C**onfidentiality（機密性：授權者才看得到）、**I**ntegrity（完整性：未被竄改）、**A**vailability（可用性：需要時能正常用）。沒有 100% 絕對安全。
- **四詞**：**Vulnerability**（弱點／系統缺陷）、**Exploit**（利用弱點的工具／手法）、**Threat**（弱點可能被利用的潛在風險）、**Mitigation technique**（緩解措施，軟硬體與實體皆需）。

## 2. 常見攻擊速查（5.1）

| 攻擊 | 主要打 CIA | 核心特徵 |
|---|---|---|
| **DoS / DDoS**（如 TCP SYN flood、botnet） | **A** | 塞滿連線表或頻寬讓服務癱瘓 |
| **DHCP exhaustion / starvation** | **A** | 偽造大量來源 MAC 狂送 DISCOVER 吃光位址池（亦塞滿 MAC 表） |
| **Rogue DHCP server / poisoning** | **C + I** | 冒牌伺服器搶先回 OFFER 把自己設成預設閘道（MITM） |
| **ARP spoofing / poisoning** | **C + I** | 偽造 ARP／GARP 竄改 ARP 表把流量導向攻擊者（MITM） |
| **Reflection / Amplification** | **A** | 偽造受害者為來源 IP 送給反射器，小請求換大回應灌向受害者 |
| **Reconnaissance**（`whois`、`nslookup`、掃埠） | 無直接破壞 | 蒐集公開情報，為後續攻擊鋪路 |
| **Malware** | 視行為 | **Virus**（需宿主程式）、**Worm**（獨立自動擴散）、**Trojan**（偽裝合法軟體） |
| **Social engineering** | 人的防線 | Phishing（信）、Spear phishing（特定目標）、Whaling（高管）、**Vishing**（電話）、**Smishing**（簡訊）、Watering hole、**Tailgating**（尾隨進管制區） |

## 3. MFA、資安計畫、AAA 與 RADIUS vs TACACS+（5.2 / 5.4 / 5.8）

- **MFA**：三類因素（**Know** 密碼/PIN、**Have** 門禁卡/手機、**Are** 指紋/人臉）至少**跨兩類**。指紋 + 視網膜同屬 Are → **不是 MFA**。
- **數位憑證**：申請者送 **CSR** 給 **CA** 簽發，用來驗證身分。
- **資安計畫三要素**：**User awareness**（認知，如模擬釣魚信）、**User training**（正式課程與政策訓練）、**Physical access control**（門禁、機櫃上鎖）。
- **AAA**：**Authentication**（你是誰）→ **Authorization**（你能做什麼）→ **Accounting**（記下你做了什麼）。Cisco AAA 伺服器產品：**ISE**。

| 比較 | **RADIUS**（RFC 2865/2866） | **TACACS+**（Cisco 開發／RFC 8907） |
|---|---|---|
| 傳輸層與埠 | **UDP 1812 / 1813**（舊 1645/1646） | **TCP 49** |
| 加密範圍 | **只加密密碼** | **加密整個封包本文** |
| AAA 處理 | 合併 Auth + Authz | **完全分離**三個 A（支援**逐條指令授權**） |
| 常見用途 | 網路存取（802.1X Wi-Fi、VPN） | 網路設備管理（SSH／Console） |

## 4. Port Security（5.7）

- **前提**：必先設為靜態 **`switchport mode access`**（或 `trunk`）；預設 `dynamic auto` / `desirable` 會被拒絕。
- **預設值**：`maximum 1`、`violation shutdown`、`aging time 0`（不老化）、`aging type absolute`。
- **三種 Violation Mode**：

| 模式 | 丟違規 frame | 介面 err-disabled | Syslog / SNMP | Violation Count |
|---|---|---|---|---|
| **shutdown**（預設） | 是 | **是**（`Secure-shutdown`） | 是（關門時） | 增加 |
| **restrict** | 是 | 否（維持 `Secure-up`） | 是（每次違規） | 每個違規 frame +1 |
| **protect** | 是 | 否（維持 `Secure-up`） | **否** | **不增加** |

- **Sticky**（`switchport port-security mac-address sticky`）：動態學到的 MAC 寫入 `running-config`（顯示 `SecureSticky`），**不會老化**（即使開 `aging static`），必須 **`write memory`** 才保留過重開機。
- **恢復順序**：**先拔違規裝置** → `shutdown` → `no shutdown`（或全域 `errdisable recovery cause psecure-violation`，預設 300 秒）。

## 5. DHCP Snooping（5.7）

- **預設**：所有介面皆 **untrusted**；上行（往合法 DHCP 伺服器／relay）手動設 `ip dhcp snooping trust`。
- **三步設定**：`ip dhcp snooping` → `ip dhcp snooping vlan <id>` → 介面 `ip dhcp snooping trust`。
- **Untrusted 過濾規則**：
  - **OFFER / ACK / NAK**（伺服器訊息）→ **一律丟棄**。
  - **DISCOVER / REQUEST** → 比對 frame 來源 MAC 與 DHCP **CHADDR**（但攻擊者可兩者皆偽造 → 須靠 **`ip dhcp snooping limit rate <pps>`** 擋耗盡，超標 err-disabled）。
  - **RELEASE / DECLINE** → 比對 **binding table**（含 MAC、IP、lease、type、VLAN、interface；**不含預設閘道**）。
- **Option 82（RFC 3046）**：Cisco 交換器啟用 snooping 預設會插入 Option 82 且在 untrusted 口丟棄含 Option 82 的封包；非 relay 的純 L2 交換器常下 **`no ip dhcp snooping information option`**。

## 6. Dynamic ARP Inspection — DAI（5.7）

- **依賴 DHCP snooping binding table**（靜態 IP 主機須建 `arp access-list` + `ip arp inspection filter <name> vlan <id>`；**不加 `static`** 才會繼續查 binding table，加 `static` 則只信 ARP ACL）。
- **沒有全域啟用指令**：直接 `ip arp inspection vlan <id>` + 上行口 `ip arp inspection trust`（預設全部 untrusted）。
- **限速差異**：DAI 預設 untrusted 口 **15 pps**（trusted 口 `None`），支援 **`burst interval`**；DHCP snooping 預設不限速且無 burst interval。
- **額外驗證（必寫同一行，分行會覆蓋！）**：`ip arp inspection validate src-mac dst-mac ip`。

## 7. 三個 Err-disable Recovery Cause（考前 10 秒必背）

| 來源功能 | 全域自動恢復指令（預設皆 Disabled，預設計時 **300 秒**） |
|---|---|
| Port Security | `errdisable recovery cause psecure-violation` |
| DHCP Snooping 限速 | `errdisable recovery cause dhcp-rate-limit` |
| DAI 限速 | `errdisable recovery cause arp-inspection` |

## 來源

- 彙整自 lessons 01–09 的 `## 來源`；原文未直接開啟，細節以官方文件為準。
