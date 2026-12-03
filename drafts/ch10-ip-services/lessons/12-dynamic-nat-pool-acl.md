---
id: ch10-l12
title: Dynamic NAT：用 ACL 點名、用 Pool 發號碼牌
days: [45]
videos: [kILDNs4KjYE]
exam: [4.1]
xp: 10
---

# Dynamic NAT：用 ACL 點名、用 Pool 發號碼牌

╔═ 第 10 章 · IP 服務中心 ═╗

## 故事鉤子

上一堂你替三台 PC 各配了一個 Static NAT：一個私有 IP 永遠對應一個公開 IP。Rooty 翻了翻公司的 IP 清單，皺眉：「五十個員工，每人都要一個專屬公開 IP？ISP 又不是我們家開的。」他把一張紙推到你面前：「有沒有辦法讓路由器『需要的時候才發 IP，用完就收回』？」

## 比喻

叮！Switchy 說：Dynamic NAT 像「共用腳踏車站」。站裡有一排公開 IP 腳踏車（**NAT pool**），門口有一份「會員名單」（**ACL**）：名單上的人來借車，管理員就從空車裡給一台；沒在名單上的人不是被趕走，只是「沒車可借，自己走路」（封包照送，只是沒翻譯）。借了很久沒騎，車會被收回；但車借光的時候，下一位會員不是排隊，而是這次的封包直接被路由器丟棄。

> 比喻在此為止：真實的 pool 是一組 inside global IP，每個對應是 IP 位址一對一，靠閒置逾時回收，不是人在借還。

> 小鉤子：名單外的人到底是「被擋下來」還是「沒換 IP 就放行」？這是考試最愛挖的坑。

## 正式說明

**先複習三個名詞（Day 44）：**

- **Inside local**：內網主機真正的（通常是私有）IP，例如 `192.168.0.167`。
- **Inside global**：這台內網主機在外面世界「被看到的」IP，例如 `100.0.0.1`。
- **Outside local / outside global**：對方的 IP；一般 inside source NAT 兩者都是對方的真實 IP（如 `8.8.8.8`）。

**Dynamic NAT 的運作：**

1. 用 **ACL** 指出「哪些來源 IP 要被翻譯」。
2. 用 **NAT pool** 定義「可以拿來用的 inside global 位址範圍」。
3. 用一行 `ip nat inside source list <ACL> pool <名稱>` 把兩者綁起來。
4. 內網封包送出時，路由器臨時從 pool 挑一個未使用的位址配給它，建立 **一對一** 對應；對應閒置一段時間後自動過期，位址還回 pool。

**三個一定要記的重點：**

| 重點 | 說明 |
|---|---|
| ACL 只是「點名」 | 這裡的 ACL **不**套在介面上（沒有 `ip access-group`），所以不是用來過濾。`permit` = 要翻譯；`deny` = **不翻譯**，**不是丟棄**。 |
| 一對一 | 一個 inside local 同時只能佔一個 inside global。pool 有 10 個位址，同時最多 10 台主機能出去。 |
| Pool 用光（pool exhaustion） | 位址全被佔住時，新的主機封包**被路由器丟棄**，直到有位址過期或被手動清掉。 |

**Static 與 Dynamic 比較：**

| | Static NAT | Dynamic NAT |
|---|---|---|
| 對應 | 手動、永久 | 自動、暫時 |
| 外部可否主動連進來 | 可以（對應永遠存在） | 一般不行（要內部先出去才有對應） |
| 位址消耗 | 一台一個，不釋放 | 用完才釋放，但同時間仍是一對一 |

> 補充：Static NAT 其實是**雙向**的，外部主機能直接連 inside global（例如 `100.0.0.1`），路由器會翻成 `192.168.0.167`。Dynamic NAT 的對應要等內部先發起流量才會產生。

**Dynamic mapping 的壽命：** 依 Cisco IOS 預設值，一般動態對應與 TCP 條目為 **86400 秒（24 小時）**，每次用到會重新計時；底下的短命協定條目預設為 **UDP 300 秒（5 分鐘）**、**DNS 60 秒**、**ICMP 60 秒**、**TCP FIN/RST 60 秒**。調整計時器不在 CCNA 範圍。

## 指令與輸出

情境：內網 `192.168.0.0/24`，G0/1 接內網、G0/0 接 ISP，公開位址 `100.0.0.1`–`100.0.0.10`。

```
R1(config)# interface g0/1
R1(config-if)# ip nat inside
R1(config-if)# interface g0/0
R1(config-if)# ip nat outside
R1(config-if)# exit
R1(config)# access-list 1 permit 192.168.0.0 0.0.0.255
R1(config)# ip nat pool POOL1 100.0.0.1 100.0.0.10 netmask 255.255.255.0
R1(config)# ip nat inside source list 1 pool POOL1
```

逐行拆解：

- `ip nat inside` / `ip nat outside`：**一定要設**，路由器靠這兩個標籤判斷「從哪邊進、往哪邊出」才會翻譯。
- `access-list 1 permit 192.168.0.0 0.0.0.255`：ACL 用的是 **wildcard mask**（`0.0.0.255`），不是子網路遮罩（`255.255.255.0`）。
- `ip nat pool POOL1 <起> <訖> netmask <遮罩>`：也可寫 `prefix-length 24`。遮罩只是讓 IOS 檢查起訖位址是否在同一子網，起訖若不在同一子網，指令會被拒絕。
- `ip nat inside source list 1 pool POOL1`：把 ACL 1 與 POOL1 綁起來。

驗證：

```
R1# show ip nat translations
Pro Inside global      Inside local       Outside local      Outside global
--- 100.0.0.1          192.168.0.167      ---                ---
icmp 100.0.0.1:1       192.168.0.167:1    8.8.8.8:1          8.8.8.8:1
--- 100.0.0.2          192.168.0.168      ---                ---
udp 100.0.0.2:56811    192.168.0.168:56811 8.8.8.8:53        8.8.8.8:53

R1# show ip nat statistics
Total active translations: 4 (0 static, 4 dynamic; 2 extended)
Outside interfaces:
  GigabitEthernet0/0
Inside interfaces:
  GigabitEthernet0/1
Dynamic mappings:
-- Inside Source
[Id: 1] access-list 1 pool POOL1 refcount 4
 pool POOL1: netmask 255.255.255.0
        start 100.0.0.1 end 100.0.0.10
        type generic, total addresses 10, allocated 2 (20%), misses 0
```

> 實際欄位與計數依 IOS 版本略有不同（Packet Tracer 甚至不會顯示 `---` 那種簡單對應）。考試只要你能讀出「誰對應到誰」、以及 `access-list 1 pool POOL1` 這行。

手動清除：`clear ip nat translation *`（清所有動態對應；靜態對應不會被清）。

## 考試會怎麼考

1. **ACL deny ≠ 丟棄**：被 ACL deny 的來源，封包「不翻譯、照常轉送」（私有 IP 出去後多半在 Internet 被丟，但那不是 NAT 做的）。
2. **Wildcard 陷阱**：選項把 ACL 寫成 `255.255.255.0` 就是錯的；`/27` 的 wildcard 是 `0.0.0.31`。
3. **Pool 範圍陷阱**：`netmask 255.255.255.128`（/25）搭配 `203.0.113.0`–`203.0.113.255` 會被拒絕，`.255` 不在 `203.0.113.0/25`。
4. **Pool exhaustion**：全部用光、又有新主機要出去 → **路由器丟棄該封包**。
5. **漏設 `ip nat inside/outside`** 是最常見的「設了卻沒翻譯」原因。

## Exam Keywords

| English term | 中文 | 一句英文定義 |
|---|---|---|
| dynamic NAT | 動態 NAT | NAT in which the router automatically maps inside local addresses to inside global addresses from a pool, one-to-one. |
| NAT pool | NAT 位址池 | A range of inside global addresses available for translation, defined with ip nat pool. |
| ip nat inside source list | 以 ACL 綁定 pool 的指令 | Command that binds an ACL (which hosts to translate) to a NAT pool (which addresses to use). |
| pool exhaustion | 位址池耗盡 | All addresses in the NAT pool are in use, so packets from additional hosts are dropped. |
| ACL in NAT | NAT 中的 ACL | An ACL used only to identify traffic: permit means translate, deny means do not translate (not drop). |
| wildcard mask | 萬用遮罩 | The inverse mask used in ACLs; for a /24 it is 0.0.0.255, for a /27 it is 0.0.0.31. |
| translation timeout | 翻譯逾時 | A dynamic mapping expires after being idle (24 hours by default for the simple entry). |
| one-to-one | 一對一 | Each inside local address uses its own inside global address at any one time. |

## 記憶口訣

- **「ACL 點名，Pool 發牌，List 接 Pool」**：`ip nat inside source list X pool Y`。
- **Dynamic NAT 一對一，PAT 才是多對一。**

## Check-in

**Q1.** A router is configured with `access-list 1 permit 192.168.0.0 0.0.0.255` bound to a dynamic NAT pool (not applied to any interface with `ip access-group`). What does the router do with a packet arriving from `192.168.1.5`?
- A. Drops the packet immediately because of the implicit deny
- B. Translates the packet using the router's outside interface IP
- C. Forwards the packet according to the routing table without translating its source IP
- D. Sends an ICMP Destination Unreachable message to `192.168.1.5`

**Q2.** A dynamic NAT pool contains 10 public IP addresses, and all 10 are currently allocated to active inside hosts. What happens when an 11th inside host sends traffic destined for the Internet?
- A. The router automatically enables PAT overload on the 10th address
- B. The router drops the packet until a pool address becomes available
- C. The router queues the packet in RAM until a translation times out
- D. The router overwrites the oldest translation entry immediately

**Q3.** Which global configuration command binds ACL 1 to NAT pool `POOL1` for dynamic NAT?
- A. `ip nat pool POOL1 list 1`
- B. `ip nat inside source list 1 pool POOL1`
- C. `ip nat outside source list 1 pool POOL1`
- D. `ip access-group 1 pool POOL1`

<!-- AI-ONLY -->
**Q1 答案：C。**
中文大意：路由器用 `access-list 1 permit 192.168.0.0 0.0.0.255` 綁定 dynamic NAT pool（沒套用 `ip access-group`），來自 `192.168.1.5` 的封包會怎麼處理？
ACL 用在 NAT 時只是「挑選哪些流量要翻譯」：不符合條件（隱含 deny）代表**不翻譯、但照常依路由表轉送**，不會在此被 NAT 丟棄。

**Q2 答案：B。**
中文大意：Dynamic NAT pool 有 10 個公開 IP 且全被佔用，第 11 台主機送封包上網會發生什麼事？
發生 **pool exhaustion（位址池耗盡）**，路由器會**丟棄該封包**，直到有對應逾時、`clear ip nat translation *` 清除，或改設成 PAT（`overload`）。

**Q3 答案：B。**
中文大意：哪個全域設定指令把 ACL 1 與 `POOL1` 綁在一起啟用 dynamic NAT？
`ip nat inside source list 1 pool POOL1`。A、D 語法不存在；C 是 outside source NAT。

**答錯引導：** Q1 若選 A，提醒玩家「這條 ACL 有套在介面上的 `ip access-group` 嗎？沒有的話它只是點名名單，不是警衛！」
<!-- /AI-ONLY -->

## 來源

- Cisco IOS IP Addressing Services Command Reference（`ip nat translation` 各 timeout 預設值：86400s / UDP 300s / DNS 60s / ICMP 60s）：https://www.cisco.com/c/en/us/td/docs/ios-xml/ios/ipaddr/command/ipaddr-cr-book/ipaddr-i4.html
- Cisco IOS IP Addressing Services Configuration Guide — Configuring Dynamic NAT：https://www.cisco.com/c/en/us/td/docs/ios-xml/ios/ipaddr_nat/configuration/15-mt/nat-15-mt-book/iadnat-addr-consv.html
- Cisco CCNA 200-301 v1.1 Exam Topics（Exam 4.1）：https://learningnetwork.cisco.com/s/ccna-exam-topics
