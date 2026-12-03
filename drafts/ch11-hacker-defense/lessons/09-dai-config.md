---
id: ch11-l09
title: DAI 設定：trust、validate、rate limit 與 ARP ACL
days: [51]
videos: [HwbTKaIvL6s]
exam: [5.7]
xp: 10
---

# DAI 設定：trust、validate、rate limit 與 ARP ACL

## 故事鉤子

名冊有了，風紀股長也上任了。Switchy 不小心把交換器之間的連線忘了設 trusted，結果整棟樓的 ARP 都被丟，全城 PC 找不到閘道。Rooty：「上線前，先確認哪幾條路是『自己人』。」

## 比喻

叮！DAI 的額外檢查像海關的三道關卡：護照上的名字要跟登機證一致（src-mac）、收件人跟信封一致（dst-mac）、地址不能是「0.0.0.0」這種不可能的鬼地方（ip）。速率限制則像「每秒最多收幾份文件」，狂塞文件的人直接被請出去。比喻在此為止：dst-mac 只檢查 ARP reply；ip 驗證擋的是 0.0.0.0、255.255.255.255、組播這類不合理位址，不是「地址不存在」。

## 正式說明

**基本設定只有兩步**：
1. `ip arp inspection vlan <id>`：對該 VLAN 啟用 DAI（**不像 DHCP snooping，沒有全域啟用的指令**）。
2. 介面下 `ip arp inspection trust`：把連到交換器、路由器的口設 trusted。

**Rate limiting**：`ip arp inspection limit rate <pps> [burst interval <秒>]`。
- DAI 預設：**untrusted 口啟用，15 pps**；trusted 口預設不限速（none）。（DHCP snooping 的限速預設全部關閉，這是兩者差異。）
- DAI 可以設 **burst interval**，變成「X 個封包 / Y 秒」，例如 `limit rate 25 burst interval 2` 是 2 秒內 25 個；沒寫 burst interval 預設 1 秒。
- 限制的是「**收到**」的速率。超標 → 介面 **err-disabled**。恢復：`shutdown` + `no shutdown`，或 `errdisable recovery cause arp-inspection`。
- 平均相同但行為不同：`limit rate 15` 每一秒都嚴格不超過 15；`limit rate 45 burst interval 3` 平均也是每秒 15，但允許短暫爆量（例如某一秒 30 個）。

**額外驗證 `ip arp inspection validate`**（選用，在 binding table 檢查**之外**再加）：

| 選項 | 檢查內容 |
|---|---|
| `src-mac` | Ethernet 標頭的**來源 MAC** 要等於 ARP 裡的 **sender MAC** |
| `dst-mac` | Ethernet 標頭的**目的 MAC** 要等於 ARP 裡的 **target MAC**（只檢查 reply） |
| `ip` | 不允許 0.0.0.0、255.255.255.255、組播等不合理 IP；sender IP 在 request 與 reply 都檢查，target IP 只在 reply 檢查 |

**陷阱**：多個檢查要寫在**同一行**，否則後面的指令會覆蓋前面的：
```
SW1(config)# ip arp inspection validate src-mac dst-mac ip
```
順序無所謂。

**ARP ACL**：給靜態 IP 主機放行用（CCNA 不要求細節）。
```
SW1(config)# arp access-list STATIC-HOSTS
SW1(config-arp-nacl)# permit ip host 192.168.10.100 mac host 0050.7966.6810
SW1(config-arp-nacl)# exit
SW1(config)# ip arp inspection filter STATIC-HOSTS vlan 10
```
建立 ACL 不夠，必須用 `ip arp inspection filter` 套用才有效。另外注意選用關鍵字 **`static`**：不加 `static` 時，若 ARP 沒命中 ARP ACL，交換器會**繼續查 DHCP snooping binding table**；加上 `static` 則只信 ARP ACL，未命中就直接丟棄。

> **Packet Tracer 小提醒**：真實 Cisco IOS 上，trusted 介面的 DAI 限速預設為 `None`（不限速）；但部分 Packet Tracer 版本的 `show ip arp inspection interfaces` 可能會在 trusted 口仍顯示 `15`，屬模擬器顯示差異，考試與實務以真實 IOS 行為為準。

## 指令與輸出

拓樸：`R1(閘道 192.168.10.1/DHCP) -- Gi0/1 [SW1] Gi0/2 -- PC1`，VLAN 10。前一課的 DHCP snooping 已設好。

```
SW1(config)# ip arp inspection vlan 10
SW1(config)# ip arp inspection validate src-mac dst-mac ip
SW1(config)# interface GigabitEthernet0/1
SW1(config-if)# ip arp inspection trust
SW1(config-if)# interface GigabitEthernet0/2
SW1(config-if)# ip arp inspection limit rate 25 burst interval 2
SW1(config-if)# exit
SW1(config)# errdisable recovery cause arp-inspection
```

```
SW1# show ip arp inspection interfaces

 Interface        Trust State     Rate (pps)    Burst Interval
 ---------------  -----------     ----------    --------------
 Gi0/1            Trusted               None               N/A
 Gi0/2            Untrusted               25                 2
```

```
SW1# show ip arp inspection

Source Mac Validation      : Enabled
Destination Mac Validation : Enabled
IP Address Validation      : Enabled

 Vlan     Configuration    Operation   ACL Match          Static ACL
 ----     -------------    ---------   ---------          ----------
   10     Enabled          Active

 Vlan     ACL Logging      DHCP Logging      Probe Logging
 ----     -----------      ------------      -------------
   10     Deny             Deny              Off

 Vlan      Forwarded        Dropped     DHCP Drops      ACL Drops
 ----      ---------        -------     ----------      ---------
   10              8              4              4              0

 Vlan   DHCP Permits    ACL Permits  Probe Permits   Source MAC Failures
 ----   ------------    -----------  -------------   -------------------
   10              8              0              0                     0

 Vlan   Dest MAC Failures   IP Validation Failures   Invalid Protocol Data
 ----   -----------------   ----------------------   ---------------------
   10                   0                        0                       0
```

讀法：`Dropped 4` 且 `DHCP Drops 4`，代表有 4 個 ARP 因為 sender 在 binding table 找不到而被丟。

攻擊者（MAC 0050.7966.6802）偽造「閘道 192.168.10.1」的 ARP 時，會在 log 看到類似：

```
%SW_DAI-4-DHCP_SNOOPING_DENY: 1 Invalid ARPs (Req) on Gi0/2, vlan 10.([0050.7966.6802/192.168.10.1/0000.0000.0000/192.168.10.11/10:21:34 UTC Fri Nov 27 2026])
```

括號內依序為 sender MAC / sender IP / target MAC / target IP / 時間。

若超速：

```
%PM-4-ERR_DISABLE: arp-inspection error detected on Gi0/2, putting Gi0/2 in err-disable state
```

## 考試會怎麼考

1. **DAI 啟用方式**：只有 `ip arp inspection vlan`，沒有全域開關；缺少 VLAN 指令，則該 VLAN 沒保護。
2. **忘記 trust 上行口**：被保護 VLAN 的 ARP 全被丟，網路不通。
3. **validate 覆蓋陷阱**：分三行下，只剩最後一行；要一行寫完。
4. **速率差異**：DAI 預設 untrusted 15 pps（可設 burst interval）；DHCP snooping 預設無限速、只能 pps。
5. 恢復原因：ARP 是 `arp-inspection`、DHCP 是 `dhcp-rate-limit`、port security 是 `psecure-violation`，三個不要混。
6. CLI 判讀：`DHCP Drops` 增加＝ binding table 查不到；`Source MAC Failures` 增加＝ validate src-mac 抓到不一致。

## Exam Keywords

| English term | 中文 | Definition |
|---|---|---|
| ip arp inspection vlan | 啟用 DAI | Enables DAI on a VLAN; there is no global enable command. |
| ip arp inspection trust | 信任介面 | Configures an interface as trusted for DAI. |
| ip arp inspection limit rate | ARP 限速 | Limits ARP messages received per second; default 15 pps on untrusted ports, none on trusted ports. |
| burst interval | 突發間隔 | Lets DAI rate limiting be measured as X packets per Y seconds; default 1 second. |
| ip arp inspection validate | 額外驗證 | Optional checks performed in addition to the binding table check; all must be entered in a single command. |
| src-mac | 來源 MAC 驗證 | Checks the Ethernet source MAC against the ARP sender MAC. |
| dst-mac | 目的 MAC 驗證 | Checks the Ethernet destination MAC against the ARP target MAC (ARP replies). |
| ip (validation) | IP 驗證 | Drops ARP messages with invalid addresses such as 0.0.0.0, 255.255.255.255 and multicast. |
| arp-inspection | arp-inspection | The errdisable recovery cause for DAI rate-limit violations. |
| ip arp inspection filter | 套用 ARP ACL | Applies an ARP ACL to a VLAN; creating the ACL alone has no effect. |

## 記憶口訣

三個 err-disable 原因：「**p**secure、**d**hcp-rate、**a**rp」＝ **psecure-violation**、**dhcp-rate-limit**、**arp-inspection**。
validate 三兄弟（src-mac、dst-mac、ip）：**一行寫完，不然只剩最後一個**。

## Check-in

**Q1.** An engineer enters these three commands sequentially in global configuration mode:
```
SW1(config)# ip arp inspection validate dst-mac
SW1(config)# ip arp inspection validate ip
SW1(config)# ip arp inspection validate src-mac
```
Which validation check(s) are active afterward?
A. All three (`dst-mac`, `ip`, and `src-mac`)
B. Only `src-mac`, because each new `ip arp inspection validate` command overwrites the previous one
C. Only `dst-mac`
D. None, because `validate` requires a VLAN number

**Q2.** What is the default DAI rate limit on **untrusted** interfaces compared to **trusted** interfaces on real Cisco IOS switches?
A. 15 pps on untrusted interfaces; unlimited (`None`) on trusted interfaces
B. Unlimited on untrusted interfaces; 15 pps on trusted interfaces
C. 15 pps on both trusted and untrusted interfaces
D. 100 pps on untrusted interfaces; 100 pps on trusted interfaces

**Q3.** Which global configuration command enables automatic recovery for switch ports err-disabled by DAI rate limiting?
A. `errdisable recovery cause psecure-violation`
B. `errdisable recovery cause dhcp-rate-limit`
C. `errdisable recovery cause arp-inspection`
D. `errdisable recovery cause dai-limit`

<!-- AI-ONLY -->
**Q1 答案：B。** 中文大意：分三行依序輸入 `validate dst-mac`、`ip`、`src-mac` 後，最後哪些驗證有效？只剩最後一行 **`src-mac`**，因為 `ip arp inspection validate` 後下的會覆蓋前一次設定；三項都要開必須寫在同一行 `ip arp inspection validate src-mac dst-mac ip`。
**Q2 答案：A。** 中文大意：真實 Cisco IOS 上，DAI 預設對 untrusted 與 trusted 介面的限速各是多少？untrusted 口預設 **15 pps**（burst interval 1 秒），trusted 口預設 **None（不限速）**。
**Q3 答案：C。** 中文大意：因 DAI 超速而 err-disabled 的介面，自動恢復的 cause 指令是什麼？`errdisable recovery cause arp-inspection`。
<!-- /AI-ONLY -->

## 來源

- Cisco Catalyst Dynamic ARP Inspection Configuration Guide（`ip arp inspection vlan`、`trust`、`limit rate` 預設 15 pps / burst interval、`validate` 覆蓋行為、`filter ... [static]` 與 `errdisable recovery cause arp-inspection`）— https://www.cisco.com/ （經 WebSearch 查詢 Cisco 官方文件摘要確認，原文未直接開啟）
- Cisco 社群：`%SW_DAI-4-DHCP_SNOOPING_DENY` 訊息格式 — https://community.cisco.com/t5/networking-documents/the-quot-sw-dai-4-dhcp-snooping-deny-quot-error-message-is/ta-p/3132652 （經 WebSearch 摘要確認）。
