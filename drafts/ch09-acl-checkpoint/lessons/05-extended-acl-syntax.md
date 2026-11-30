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

## 記憶口訣

**「協定、來、去，port 跟後面：source 後面是來源 port，destination 後面是目的 port。」**
號碼：**「1 ICMP、6 TCP、17 UDP、88 EIGRP、89 OSPF」**。

## Check-in

**Q1.** 寫出一條 ACE：拒絕 `10.0.0.0/16` 以 TCP 連到 `1.1.1.1` 的 port 80。

**Q2.** `deny tcp any eq 23 host 1.1.1.1` 在擋什麼？

**Q3.** OSPF 的 IP 協定號碼是多少？

<!-- AI-ONLY -->
**Q1 答案：** `deny tcp 10.0.0.0 0.0.255.255 host 1.1.1.1 eq 80`（`eq www` 同義）。

**Q2 答案：** 擋「來源 port 為 23、目的為 1.1.1.1」的 TCP 封包（Telnet 伺服器回給 1.1.1.1 的流量）；不是擋去連 Telnet。

**Q3 答案：** 89（EIGRP 是 88）。
<!-- /AI-ONLY -->
