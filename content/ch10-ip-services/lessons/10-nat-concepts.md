---
id: ch10-l10
title: NAT 概念：私有位址與四個「位址名字」
days: [44]
videos: [2TZCfTgopeg]
exam: [4.1]
xp: 10
---

# NAT 概念：私有位址與四個「位址名字」

╔═ 第 10 章 · IP 服務中心 ═╗

## 故事鉤子

封包城 IP 服務中心的牆上貼著一張告示：「IPv4 位址已發完，請改用 IPv6。」Rooty 嘆氣：「全世界還沒搬完家，所以要先靠兩招續命：私有位址，和 **NAT**。」他指著你的筆電，「你現在這個 IP，在公司外面一個人都找不到你。可是你還是能上網，怎麼辦到的？」

## 比喻

叮！Switchy 戴上大樓警衛的帽子：

公司大樓裡的員工用**內線分機號碼**（101、102…），很多公司都有 101，沒關係，因為只在大樓內有效。這就是**私有 IP**。要打外線時，電話總機會把內線換成**公司對外的總機號碼**，對方回撥時，總機再轉回你的分機。這個「換號碼」的總機，就是 **NAT（Network Address Translation，網路位址轉換）**。

> 比喻在此為止：真正的 NAT 是路由器改封包的 IP 欄位（還可能改 port），並在翻譯表裡記住對應；它不是人工轉接，也不會改變「私有位址在 Internet 上不能用」這件事。

## 正式說明

### 私有 IPv4 位址（RFC 1918）

RFC（Request For Comments）是網際網路標準文件。RFC 1918 把三段位址留給內部網路隨便用，**不需要全球唯一**：

| 範圍 | 前綴 | 位址數 |
|---|---|---|
| 10.0.0.0 – 10.255.255.255 | 10.0.0.0/8 | 16,777,216 |
| 172.16.0.0 – 172.31.255.255 | 172.16.0.0/12 | 1,048,576 |
| 192.168.0.0 – 192.168.255.255 | 192.168.0.0/16 | 65,536 |

重點：

- 私有位址**不能**在 Internet 上使用，ISP 會直接丟掉來源或目的是私有位址的封包。
- 公有（public）位址必須全球唯一，而且要「擁有」它（向機構註冊），不能亂拿來用。
- 172.16.0.0/**12** 與 192.168.0.0/**16** 只是「範圍」，不是 class B / class C 的遮罩，內部怎麼切子網隨你。
- 長期解法是 IPv6；短期延壽 IPv4 的三招：**CIDR、私有位址、NAT**。

### NAT 在做什麼

NAT 讓路由器修改封包的**來源和/或目的 IP**。最常見的用途：讓使用私有位址的內部主機能上 Internet。CCNA 重點是 **source NAT**（改來源位址）：

```
PC1 192.168.10.11 ──► R1 ──► Internet ──► Server 198.51.100.53
 來源 192.168.10.11        來源改成 203.0.113.11
                          （回程時 R1 再改回去）
```

回程封包 R1 把「目的」改回 PC1 的真實位址，這**不是** destination NAT，只是還原原本的翻譯。

### 四個位址名字（本課最重要）

先搞清兩組詞：

- **inside / outside**：這台主機**住在哪裡**。路由器內部網路的主機是 inside；Internet 那一側是 outside。
- **local / global**：**誰的視角**。local = 內部網路看到的；global = 外部網路（Internet）看到的。

| 名字 | 意思 | 範例（PC1 ping 198.51.100.53） |
|---|---|---|
| **inside local** | inside 主機，在內部看到的位址（真正設在 PC 上的） | 192.168.10.11 |
| **inside global** | inside 主機，在外部看到的位址（NAT 之後） | 203.0.113.11 |
| **outside local** | outside 主機，在內部看到的位址 | 198.51.100.53 |
| **outside global** | outside 主機，在外部看到的位址 | 198.51.100.53 |

沒做 destination NAT（超出 CCNA 範圍）時，**outside local 與 outside global 永遠相同**。

換句話說：NAT 處理的是 inside 那一側的主機，「翻譯前」是 local，「翻譯後」是 global。

### Static NAT 的特性

**Static NAT** 是手動設定的**一對一**對應：一個 inside local ↔ 一個 inside global。因為每台主機都要自己一個公有位址，它**不能節省**公有位址，適合需要「固定對外位址」的伺服器。省位址的技巧（NAT pool、PAT overload）留到 lesson 12–13。

## 考試會怎麼考

1. **背三段私有範圍**：10/8、172.16/12、192.168/16。常考陷阱：`172.15.x.x`、`172.32.x.x`、`192.169.x.x` 都**不是**私有；`100.64.x.x` 與 `169.254.x.x` 也不是 RFC 1918。
2. **四個名字的配對**：看一個 `show ip nat translations` 或封包流程圖，指出哪個是 inside local / global。問「HostA 的 IP 是什麼」又沒說哪一種時，通常指**真正設在 HostA 上的位址**＝inside local。
3. **為何需要 NAT**：私有位址不能上 Internet、位址不夠用。
4. **outside local 與 outside global** 在 CCNA 範圍內相同。
5. 陷阱：「local/global」是**視角**，不是位置；位置是 inside/outside。

## Exam Keywords

| English term | 中文 | 一句英文定義 |
|---|---|---|
| RFC 1918 private address | 私有位址 | Address ranges (10.0.0.0/8, 172.16.0.0/12, 192.168.0.0/16) that are not globally unique and are not routable on the Internet. |
| NAT (Network Address Translation) | 網路位址轉換 | A feature that translates the source and/or destination IP address of a packet. |
| source NAT | 來源位址轉換 | NAT that translates the source IP address of packets leaving the inside network. |
| inside local | 內部本地位址 | The IP address of an inside host as seen from the inside (local) network, usually the address configured on the host. |
| inside global | 內部全域位址 | The IP address of an inside host as seen from the outside (global) network, after NAT. |
| outside local | 外部本地位址 | The IP address of an outside host as seen from the inside network. |
| outside global | 外部全域位址 | The IP address of an outside host as seen from the outside network; without destination NAT it equals the outside local address. |
| static NAT | 靜態 NAT | A manually configured one-to-one mapping of an inside local address to an inside global address. |
| CIDR | 無類別域間路由 | Classless Inter-Domain Routing; allows any prefix length regardless of address class, which slows IPv4 exhaustion. |

## 記憶口訣

- **內 L 外 G 看自己人**：**L**ocal 是「內網人眼中」，**G**lobal 是「網際網路眼中」。
- 內部主機：**翻譯前是 local，翻譯後是 global**。
- 私有三段：**10 / 172.16–31 / 192.168**。

## Check-in

**Q1.** Which three IPv4 addresses belong to the RFC 1918 private address ranges? (Choose three.)
- A. `172.15.0.1`
- B. `172.31.255.254`
- C. `192.169.1.1`
- D. `10.200.1.5`
- E. `192.168.255.1`
- F. `100.64.0.1`

**Q2.** Inside host PC1 (`192.168.10.11`) connects through NAT router R1 to Internet server `198.51.100.53`. R1 translates PC1's source IP to `203.0.113.11`. Which NAT term describes `203.0.113.11`?
- A. Inside local
- B. Inside global
- C. Outside local
- D. Outside global

**Q3.** Why does static NAT NOT conserve public IPv4 addresses?
- A. It uses TCP ports instead of IP addresses
- B. It requires a dedicated one-to-one public IP address for each inside host
- C. It drops packets when more than one host accesses the Internet
- D. It only translates destination IP addresses

<!-- AI-ONLY -->
**Q1 答案：B、D、E。**
中文大意：下列哪三個 IPv4 位址屬於 RFC 1918 私有位址範圍？（複選三項）
RFC 1918 三段是 `10.0.0.0/8`、`172.16.0.0/12`（`172.16`–`172.31`）、`192.168.0.0/16`。`172.15.0.1` 與 `192.169.1.1` 在範圍外；`100.64.0.1` 是 RFC 6598 的 CGNAT 共享位址空間，不是 RFC 1918。

**Q2 答案：B。**
中文大意：內網主機 PC1（`192.168.10.11`）經 R1 存取外部伺服器 `198.51.100.53`，來源被翻成 `203.0.113.11`，哪個 NAT 名稱代表 `203.0.113.11`？
`203.0.113.11` 是內網主機在外部世界被看到的位址 → **inside global**。（inside local = `192.168.10.11`；outside local = outside global = `198.51.100.53`。）

**Q3 答案：B。**
中文大意：為什麼 Static NAT 不能節省公有 IPv4 位址？
Static NAT 是手動一對一對應，每台內部主機都需要佔用一個專屬公有 IP。

**答錯引導：** Q2 若混淆 local 與 global，提醒「inside/outside 看主機住哪裡，local/global 看誰的視角（翻譯前 local、翻譯後 global）。」
<!-- /AI-ONLY -->

## 來源

- RFC 1918 — Address Allocation for Private Internets：https://datatracker.ietf.org/doc/html/rfc1918
- RFC 3022 — Traditional IP Network Address Translator (Traditional NAT)：https://datatracker.ietf.org/doc/html/rfc3022
- Cisco IOS IP Addressing Services Configuration Guide — NAT Overview：https://www.cisco.com/c/en/us/td/docs/ios-xml/ios/ipaddr_nat/configuration/15-mt/nat-15-mt-book/iadnat-addr-consv.html
- Cisco CCNA 200-301 v1.1 Exam Topics（Exam 4.1）：https://learningnetwork.cisco.com/s/ccna-exam-topics
