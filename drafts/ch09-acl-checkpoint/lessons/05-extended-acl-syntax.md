---
id: ch09-l05
title: Extended ACL：能看全部資訊的守衛
days: [35]
videos: [dUttKY_CNXE]
exam: [5.6]
xp: 10
---

## 故事鉤子

Standard ACL 只能說「這個人不准進伺服器農場」，但老闆開始挑剔：「`172.16.2.0/24` 可以上網頁，但不能用 DNS；可以 ping 隔壁，但不能連到 PC1。」Rooty 嘆氣：「名牌不夠用了。要用**能看協定、來源、目的地、port 的守衛**——Extended ACL。」

## 比喻

叮！Standard ACL 只看名牌；Extended ACL 像**機場安檢加海關**：他會看你的護照（來源 IP）、機票（目的地 IP）、搭哪種交通工具（協定 TCP/UDP/ICMP），還會看你要進哪個登機口（port）。**每一項都對上，這條規則才算命中**——差一項就不算。

> 比喻在此為止：海關人員會檢查行李裡面的貨物（應用程式內容），但傳統 Extended ACL 只檢查 Layer 3 與 Layer 4 標頭欄位（IP、協定號、TCP/UDP port、TCP flags），看不到加密 payload 或 Layer 7 應用內容，也不會像狀態防火牆那樣自動記住雙向連線表。

## 正式說明

**Extended ACL 可比對**：協定、來源 IP、來源 port、目的 IP、目的 port（以及 TCP flag、DSCP 等進階項目）。其餘運作（top-down、implicit deny、套 interface、in/out）與 Standard 完全一樣。

| 類型 | Numbered 範圍 | Named |
|---|---|---|
| Standard | **1–99、1300–1999** | `ip access-list standard NAME` |
| Extended | **100–199、2000–2699** | `ip access-list extended NAME` |

**語法骨架**

```
{permit|deny} 協定 來源 [來源port] 目的 [目的port]
```

- **協定**：`ip`（所有 IP 封包，相當於 Standard 的 any）、`tcp`、`udp`、`icmp`、`ospf`、`eigrp` 等；也可用 IP 協定號碼（IPv4 header 的 Protocol 欄位）。

| 協定 | ICMP | TCP | UDP | EIGRP | OSPF |
|---|---|---|---|---|---|
| 號碼 | 1 | 6 | 17 | 88 | 89 |

- **位址**：`any`、`host x.x.x.x`、或 `網段 wildcard`。**Extended 不能只寫單一位址不加 `host` 或 wildcard**（Standard 可以）。
- **Port 運算子**（只有 tcp/udp 能用）：`eq`（等於）、`gt`（大於）、`lt`（小於）、`neq`（不等於）、`range 起 迄`。
- 位置決定意義：port 放在**來源位址後面**是**來源 port**，放在**目的位址後面**才是目的 port。常見用 `eq` 比對目的 port。
- 不寫 port 就是**所有 port**。常見關鍵字：`www`（80）、`telnet`（23）、`ftp`（21）、`domain`（53）、`smtp`（25）、`tftp`（69）。不少 port 沒有關鍵字，要記數字。

## 指令與輸出

```
R1(config)# ip access-list extended WEB_BLOCK
R1(config-ext-nacl)# deny tcp 172.16.2.0 0.0.0.255 host 192.168.2.100 eq www
R1(config-ext-nacl)# deny tcp 172.16.2.0 0.0.0.255 host 192.168.2.100 eq 443
R1(config-ext-nacl)# permit ip any any
R1(config-ext-nacl)# end
R1# show access-lists WEB_BLOCK
Extended IP access list WEB_BLOCK
    10 deny tcp 172.16.2.0 0.0.0.255 host 192.168.2.100 eq www
    20 deny tcp 172.16.2.0 0.0.0.255 host 192.168.2.100 eq 443
    30 permit ip any any
```

**六個範例 ACE**（單獨看，不在同一份 ACL）

| 需求 | ACE |
|---|---|
| 放行所有 | `permit ip any any` |
| 擋 `10.1.0.0/16` 對 TFTP 主機 `192.168.5.5` | `deny udp 10.1.0.0 0.0.255.255 host 192.168.5.5 eq 69` |
| 擋 `172.16.1.0/24` ping `192.168.7.0/24` | `deny icmp 172.16.1.0 0.0.0.255 192.168.7.0 0.0.0.255 echo` |
| `10.0.0.0/16` 可用 HTTPS 連 `2.2.2.2` | `permit tcp 10.0.0.0 0.0.255.255 host 2.2.2.2 eq 443` |
| 擋來源 UDP port 5000–5100 到 `8.8.8.8` | `deny udp any range 5000 5100 host 8.8.8.8` |
| `172.16.1.0/24` 用大於 9999 的 TCP 來源 port 連 `4.4.4.4`，除 23 以外都可 | `permit tcp 172.16.1.0 0.0.0.255 gt 9999 host 4.4.4.4 neq 23` |

## 考試會怎麼考

- **陷阱 1**：port 擺錯位置。`deny tcp any eq 80 host 1.1.1.1` 擋的是**來源 port 80**（伺服器的回應），不是連到網站的請求。
- **陷阱 2**：HTTP/HTTPS 是 **TCP**；ping 是 **ICMP**；DNS 通常 UDP 53，但也會用 TCP 53（區域傳輸或大回應），要擋就兩個都擋。
- **陷阱 3**：`permit ip any any` 才是 extended 的「全部放行」，不是 `permit any`。
- **陷阱 4**：協定號碼：OSPF 是 **89**，EIGRP 是 **88**，別弄反。
- **陷阱 5**：extended 數字範圍：100–199、2000–2699。選項裡出現 `access-list 150 permit 10.1.1.1` 這種 standard 語法是錯的。
- 一個封包必須**每個欄位都符合**才算命中該 ACE。

## Exam Keywords

| English term | 中文 | 一句英文定義（考試措辭） |
|---|---|---|
| extended ACL | 延伸存取控制清單 | An ACL (`100–199`, `2000–2699`, or named) that filters on protocol, source/destination IP, and Layer 4 ports. |
| protocol field | 協定欄位 | Specifies which Layer 3/4 protocol an extended ACE matches (`ip`, `tcp`, `udp`, `icmp`, `ospf` 89, `eigrp` 88). |
| port operator (`eq`, `neq`, `gt`, `lt`, `range`) | 埠號運算子 | Operators used with `tcp` or `udp` to match equal, not equal, greater than, less than, or a range of port numbers. |
| source port vs. destination port | 來源埠 vs 目的埠 | A port clause placed right after the source IP matches the source port; placed after the destination IP, it matches the destination port. |
| `permit ip any any` | 延伸 ACL 全部放行 | The extended ACL equivalent of `permit any` used to override the implicit `deny ip any any`. |

## 記憶口訣

**「協定、來、去，port 跟後面：source 後面是來源 port，destination 後面是目的 port。」**
號碼：**「1 ICMP、6 TCP、17 UDP、88 EIGRP、89 OSPF」**。

## Check-in

**Q1.** Which extended ACE correctly blocks all hosts in `10.0.0.0/16` from accessing HTTP (TCP port 80) on host `1.1.1.1`?
- A. `deny tcp 10.0.0.0 255.255.0.0 host 1.1.1.1 eq 80`
- B. `deny tcp 10.0.0.0 0.0.255.255 eq 80 host 1.1.1.1`
- C. `deny tcp 10.0.0.0 0.0.255.255 host 1.1.1.1 eq 80`
- D. `deny ip 10.0.0.0 0.0.255.255 host 1.1.1.1 eq 80`

**Q2.** What traffic is matched by the extended ACE `deny tcp any eq 23 host 1.1.1.1`?
- A. Telnet connection requests initiated from any host to `1.1.1.1`
- B. TCP packets with **source port 23** (such as replies from a Telnet server) destined to `1.1.1.1`
- C. All UDP and TCP packets destined to port 23 on `1.1.1.1`
- D. Only ICMP echo packets to `1.1.1.1`

**Q3.** Which IP protocol numbers correspond to ICMP, TCP, UDP, EIGRP, and OSPF, respectively?
- A. 1, 6, 17, 88, 89
- B. 1, 17, 6, 89, 88
- C. 6, 17, 1, 88, 89
- D. 1, 6, 17, 89, 88

<!-- AI-ONLY -->
**Q1 答案：C。**
中文大意：哪條 extended ACE 正確阻擋 `10.0.0.0/16` 以 HTTP（TCP 80）連線到 `1.1.1.1`？
解析：`/16` wildcard 是 `0.0.255.255`，目的埠 `eq 80`（或 `eq www`）必須放在目的位址 `host 1.1.1.1` 後面。A 寫成 subnet mask；B 把 `eq 80` 放在來源位址後變成比對來源埠；D 協定寫 `ip` 不能接 port 運算子。

**Q2 答案：B。**
中文大意：`deny tcp any eq 23 host 1.1.1.1` 比對的是什麼流量？
解析：`eq 23` 緊接在來源位址 `any` 後面，所以比對的是**來源 port 23**（例如 Telnet 伺服器回傳給 `1.1.1.1` 的封包），不是去連 `1.1.1.1` 的 Telnet 請求！

**Q3 答案：A。**
中文大意：ICMP、TCP、UDP、EIGRP、OSPF 的 IP 協定號碼依序為何？
解析：ICMP = 1、TCP = 6、UDP = 17、EIGRP = 88、OSPF = 89（常考陷阱是把 EIGRP 88 與 OSPF 89 顛倒）。

**答錯引導：** Q2 若選 A，把這條 ACE 切成「協定 | 來源 | 目的」三欄，讓玩家一眼看出 `eq 23` 黏在誰後面。
<!-- /AI-ONLY -->

## 來源

- IANA Protocol Numbers（1 ICMP、6 TCP、17 UDP、88 EIGRP、89 OSPF）：https://www.iana.org/assignments/protocol-numbers/protocol-numbers.xhtml
- Cisco Support — Configuring IP Access Lists（Extended ACL 範圍 `100–199` / `2000–2699` 與埠運算子）：https://www.cisco.com/c/en/us/support/docs/security/ios-firewall/23602-confaccesslists.html
- Cisco CCNA 200-301 v1.1 Exam Topics（Exam 5.6）：https://learningnetwork.cisco.com/s/ccna-exam-topics
