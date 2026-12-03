---
id: ch11-boss
title: Boss 戰：Hex 入侵封包城
xp: 150
stages: 4
pass: 全部 4 關通過
---

```
╔═ 第 11 章 · 駭客攻防戰 · BOSS ═╗
           Hex 入侵封包城
╚════════════════════════════════╝
```

## 劇情

警報大作，封包城主螢幕變成黑底紅字：`Nice try, intern. Let's see if your switches can survive tonight. — Hex`。

同一時間，四路攻擊齊發：財務部收到偽裝成老闆的假信、會議室網路孔被插上陌生筆電、員工 PC 突然拿到奇怪的預設閘道，而核心區出現滿天飛的偽造 ARP！Rooty 雙手抱胸站到你身後：「四關，全部親自扛下來。從資安基本功一路封鎖到 Layer 2。」

**題目與選項為英文（模擬考試）；你的解說可以用中文或英文。**

---

## 關卡 1：Incident Triage, MFA & AAA Hardening

Before touching any switch CLI, triage Hex's opening moves and harden management access.

**1-1.** Match each incident to its **attack type** and **primary CIA triad pillar(s)** compromised:
1. Hex calls a junior operator pretending to be the NOC director to trick them into revealing a password.
2. Hex uses a botnet of 10,000 infected IoT devices to flood the city's web portal with TCP SYN packets.
3. Hex sends forged gratuitous ARP replies so employees send all traffic through Hex's laptop before forwarding it to the real gateway.

**1-2.** The manager suggests requiring **both a fingerprint scan and a retina scan** at the data center door to achieve MFA, and using **RADIUS** so the NOC can authorize individual Cisco IOS commands per administrator. Identify what is wrong with **both** suggestions and recommend the correct alternatives.

**驗收條件**
- 1-1 三起事件正確辨識為 `Vishing`（打 Confidentiality）、`DDoS / TCP SYN flood`（打 Availability）、`ARP poisoning / spoofing MITM`（打 Confidentiality + Integrity）。
- 1-2 指出指紋 + 視網膜同屬 `something you are` 不是 MFA（須跨類別如 badge + fingerprint 或 PIN + fingerprint），並指出逐條指令授權應改用 **TACACS+**（TCP 49、全封包本文加密、分離 AAA；RADIUS 為 UDP 1812/1813、只加密密碼、合併 Auth+Authz）。

**提示**
- L1：電話社交工程是什麼英文？MFA 要跨幾個因素類別？RADIUS 與 TACACS+ 誰支援逐條指令授權？
- L2：Vishing；fingerprints + retina 都是 biometric（something you are）；設備管理逐條指令授權是 TACACS+ 的強項。
- L3：TACACS+ 使用 TCP 49、加密整個封包本文並分離三個 A；RADIUS 使用 UDP 1812/1813、只加密密碼並合併 Authentication 與 Authorization。

---

## 關卡 2：Lock Down the Meeting Room (Port Security)

Hex plugged a rogue laptop (`0050.7966.6899`) into `SW1 Fa0/5`, which currently has default port settings (`dynamic auto`, VLAN 10).

**2-1.** Write the exact Cisco IOS commands on `SW1` to:
- Make `Fa0/5` a static access port in VLAN 10.
- Enable Port Security with a maximum of **2** MAC addresses (for an IP phone + PC), **sticky** MAC learning, and violation mode **`restrict`**.
- Globally enable automatic err-disable recovery for port security violations with a **180-second** timer.

**2-2.** Later, on another port (`Fa0/6`, violation mode `shutdown`, dynamic learning), a violation occurs and `show interfaces status` shows `err-disabled`. The junior intern unplugs Hex's laptop and wonders why `Fa0/6` is still down. Explain the exact manual recovery steps and why disconnecting Hex's laptop **first** is critical.

**驗收條件**
- 2-1 指令順序正確（先 `switchport mode access` 再 `switchport port-security`）、含 `maximum 2`、`violation restrict`、`mac-address sticky`、`errdisable recovery cause psecure-violation` 與 `errdisable recovery interval 180`，並提醒存檔（`write memory`）保留 sticky MAC。
- 2-2 正確說出「先拔違規裝置 → `shutdown` → `no shutdown`」，並說明若不先拔除，動態學來的原 MAC 已清空，違規裝置可能反客為主變成新合法 MAC。

**提示**
- L1：預設 `dynamic auto` 不能直接開 port security；sticky 寫在 running-config 要不要存檔？
- L2：err-disabled 恢復的 cause 名稱不是 `port-security`，而是 `psecure-violation`。
- L3：先 `switchport mode access`，接著 `switchport port-security`、`maximum 2`、`violation restrict`、`mac-address sticky`；全域 `errdisable recovery cause psecure-violation` + `interval 180`。

---

## 關卡 3：Stop the Rogue DHCP Counter (DHCP Snooping)

Topology: `R1 (Legitimate DHCP Server 192.168.10.1/24)` — `Gi0/1 [SW1] Fa0/1..Fa0/10` — `Clients` (all in VLAN 10).
Hex connected a rogue DHCP server on `Fa0/8` and also attempted a DHCP starvation flood.

**3-1.** Write the Cisco IOS commands on `SW1` to:
- Enable DHCP snooping globally and for **VLAN 10**.
- Disable Option 82 insertion (since `SW1` is a pure L2 switch directly connected to `R1`).
- Configure `Gi0/1` as trusted, and limit `Fa0/1–10` to **10 pps**.
- Enable err-disable auto-recovery for DHCP snooping rate-limit violations.

**3-2.** Answer two quick questions:
- (a) Which three DHCP message types will `SW1` immediately drop if Hex sends them from `Fa0/8`?
- (b) Why is `ip dhcp snooping limit rate` still necessary even though DHCP snooping already verifies that the Ethernet source MAC matches the DHCP `CHADDR` field?

**驗收條件**
- 3-1 包含 `ip dhcp snooping`、`ip dhcp snooping vlan 10`、`no ip dhcp snooping information option`、`Gi0/1` `ip dhcp snooping trust`、`Fa0/1–10` `ip dhcp snooping limit rate 10`、`errdisable recovery cause dhcp-rate-limit`。
- 3-2 (a) `DHCPOFFER`、`DHCPACK`、`DHCPNAK`；(b) 攻擊者可同時偽造 frame 來源 MAC 與 `CHADDR` 繞過比對，因此必須靠 rate limit 擋住 DHCP starvation。

**提示**
- L1：DHCP snooping 口訣「開、指、信」，再加 Option 82 與限速。
- L2：伺服器送出的三種訊息在 untrusted 口一律丟棄；DHCP 限速的 err-disable cause 叫 `dhcp-rate-limit`。
- L3：`no ip dhcp snooping information option`；OFFER / ACK / NAK；同時偽造 MAC 與 CHADDR 可繞過單純比對。

---

## 關卡 4：Neutralize ARP Poisoning (DAI & Static Server Exception)

Using the same VLAN 10 topology on `SW1`, you also have a static-IP finance server `SRV1` (`192.168.10.100`, MAC `0050.7966.6810`) on `Fa0/12`.

**4-1.** Write the Cisco IOS commands on `SW1` to:
- Enable Dynamic ARP Inspection on **VLAN 10** and trust `Gi0/1`.
- Enable **all three** additional DAI validation checks (`src-mac`, `dst-mac`, `ip`) properly so none is overwritten.
- Create an ARP ACL named `STATIC-SRV` permitting `SRV1` and apply it to VLAN 10 **without** skipping the DHCP snooping binding table for dynamic clients.
- Enable err-disable auto-recovery for DAI rate-limit violations.

**4-2.** Refer to the `show ip arp inspection vlan 10` counter snippet after Hex launches an ARP spoofing attack:
```
 Vlan      Forwarded        Dropped     DHCP Drops      ACL Drops
 ----      ---------        -------     ----------      ---------
   10             42              9              9              0
```
What does `DHCP Drops: 9` tell you? And if you accidentally appended the `static` keyword to `ip arp inspection filter STATIC-SRV vlan 10 static`, what would happen to normal DHCP clients in VLAN 10?

**驗收條件**
- 4-1 包含 `ip arp inspection vlan 10`、`Gi0/1` `ip arp inspection trust`、單行 `ip arp inspection validate src-mac dst-mac ip`、`arp access-list STATIC-SRV` + `permit ip host 192.168.10.100 mac host 0050.7966.6810`、`ip arp inspection filter STATIC-SRV vlan 10`（**不加 `static`**）、`errdisable recovery cause arp-inspection`。
- 4-2 解釋 `DHCP Drops: 9` 代表有 9 個 ARP 封包的 sender MAC／IP 在 DHCP snooping binding table 找不到對應而被丟棄；加上 `static` 會讓 DAI 跳過 binding table，導致所有只靠 DHCP 拿 IP 的合法 PC 的 ARP 全被丟棄。

**提示**
- L1：DAI 沒有全域開關；`validate` 三個選項一定要寫在同一行。
- L2：ARP ACL 建完要用 `ip arp inspection filter` 套用到 VLAN，注意 `static` 關鍵字的副作用。
- L3：不加 `static` 才會先查 ARP ACL 再回頭查 DHCP snooping binding table；自動恢復 cause 是 `arp-inspection`。

---

## 通關

```
★ BOSS DEFEATED ★   Hex 入侵封包城
```

封包城螢幕恢復平靜。Hex 的最後一行訊息閃過：`Impressive, intern. Now try defending a whole WAN, cloud, and wireless campus...` Rooty 拍了拍你的肩膀：「還行。三個 L2 防線都站穩了。」

---

## AI-ONLY

### 關卡 1 答案

中文大意：分類三起攻擊與受損的 CIA 項目；指出指紋+視網膜不是 MFA 與逐條指令授權應選 TACACS+ 而非 RADIUS。

- 1-1：
  1. **Vishing**（語音釣魚／社交工程）→ 主要打 **Confidentiality**（密碼外洩，進而可能影響 I／A）。
  2. **DDoS / TCP SYN flood** → 主要打 **Availability**。
  3. **ARP poisoning / ARP spoofing（MITM）** → 主要打 **Confidentiality + Integrity**。
- 1-2：
  - 指紋與視網膜都屬於 **something you are（生物辨識）**，屬同一類別，不符合 MFA（須從 know／have／are 三類至少挑兩類，例如門禁卡 have + 指紋 are 或 PIN know + 指紋 are）。
  - **RADIUS**（UDP 1812/1813）把 Authentication 與 Authorization 合併且只加密密碼，適合 802.1X 網路存取而非逐條指令控制；對 Cisco 設備做逐條 CLI 指令授權應使用 **TACACS+**（TCP 49，RFC 8907，加密整個封包本文且完全分離 Authentication、Authorization、Accounting）。

### 關卡 2 答案

中文大意：在 `SW1 Fa0/5` 設定靜態 access、Port Security（max 2、sticky、restrict）與全域 180 秒自動恢復；說明 `Fa0/6` 手動恢復順序與原因。

- 2-1：
```
SW1(config)# interface FastEthernet0/5
SW1(config-if)# switchport mode access
SW1(config-if)# switchport access vlan 10
SW1(config-if)# switchport port-security
SW1(config-if)# switchport port-security maximum 2
SW1(config-if)# switchport port-security violation restrict
SW1(config-if)# switchport port-security mac-address sticky
SW1(config-if)# exit
SW1(config)# errdisable recovery cause psecure-violation
SW1(config)# errdisable recovery interval 180
SW1(config)# end
SW1# write memory
```
（記得提醒 `write memory` 才會把寫進 running-config 的 sticky MAC 永久留存。）
- 2-2：必須先**拔掉 Hex 的違規筆電**，接回合法裝置後在 `Fa0/6` 依序輸入 **`shutdown`** → **`no shutdown`**（只拔線介面仍會停在 `err-disabled`）。因為 `Fa0/6` 用動態學習，介面關閉時原本的合法 MAC 已清空，如果沒先拔掉 Hex 的筆電就恢復介面，Hex 的筆電搶先送出 frame 反而會被交換器學成新的合法 MAC。

### 關卡 3 答案

中文大意：在 SW1 設定 VLAN 10 DHCP Snooping（關 Option 82、信任 Gi0/1、Fa0/1–10 限速 10 pps、自動恢復）；回答 untrusted 丟棄的三種訊息與 rate limit 的必要性。

- 3-1：
```
SW1(config)# ip dhcp snooping
SW1(config)# ip dhcp snooping vlan 10
SW1(config)# no ip dhcp snooping information option
SW1(config)# interface GigabitEthernet0/1
SW1(config-if)# ip dhcp snooping trust
SW1(config-if)# interface range FastEthernet0/1 - 10
SW1(config-if-range)# ip dhcp snooping limit rate 10
SW1(config-if-range)# exit
SW1(config)# errdisable recovery cause dhcp-rate-limit
```
- 3-2：
  - (a) 伺服器訊息：**`DHCPOFFER`**、**`DHCPACK`**、**`DHCPNAK`**。
  - (b) DHCP snooping 預設會比對 Ethernet frame 來源 MAC 與 DHCP `CHADDR`，但攻擊者可以**同時偽造兩者**使它們相符而繞過比對，因此仍必須用 `ip dhcp snooping limit rate` 限速擋住 DHCP starvation 洪水攻擊。

### 關卡 4 答案

中文大意：設定 VLAN 10 DAI（信任 Gi0/1、單行 validate、ARP ACL 放行靜態伺服器 SRV1、自動恢復），並解讀 `DHCP Drops: 9` 與 `static` 關鍵字的影響。

- 4-1：
```
SW1(config)# ip arp inspection vlan 10
SW1(config)# ip arp inspection validate src-mac dst-mac ip
SW1(config)# arp access-list STATIC-SRV
SW1(config-arp-nacl)# permit ip host 192.168.10.100 mac host 0050.7966.6810
SW1(config-arp-nacl)# exit
SW1(config)# ip arp inspection filter STATIC-SRV vlan 10
SW1(config)# interface GigabitEthernet0/1
SW1(config-if)# ip arp inspection trust
SW1(config-if)# exit
SW1(config)# errdisable recovery cause arp-inspection
```
- 4-2：
  - `DHCP Drops: 9` 代表有 9 個來自 untrusted 介面的 ARP 封包，其 sender MAC／IP 配對在 DHCP snooping binding table 中查無紀錄（例如 Hex 偽造閘道 IP 192.168.10.1）而被 DAI 丟棄。
  - 若多加了 `static` 關鍵字（`ip arp inspection filter STATIC-SRV vlan 10 static`），DAI 只會檢查 `STATIC-SRV` 這個 ARP ACL 而**完全跳過 DHCP snooping binding table**，導致所有靠 DHCP 取得 IP 的正常用戶端 ARP 全被丟棄而斷網。

### 通關評分

- 4 關全過且未用 L3 → 150 XP；用了 L3 → XP 減半，並將對應主題加入 `weak_topics`。
- 常見弱點標記：RADIUS vs TACACS+、MFA 跨類別、Port Security `dynamic auto` 限制、DHCP Option 82、DAI `validate` 單行指令與 `static` 關鍵字、三個 `errdisable recovery cause`。

## 來源

- 同 quiz.md：見 lessons 04–09 的 `## 來源`；IP 範例已用 `python3 -I` 驗算。
