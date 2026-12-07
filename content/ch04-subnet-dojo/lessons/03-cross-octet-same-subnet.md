---
id: ch04-l03
title: 跨 Octet 的魔術數字與「同不同子網」
days: [14, 15]
videos: [IGhd-0di0Qo, z-JqCedc9EI]
exam: [1.6]
xp: 10
---

# 跨 Octet 的魔術數字與「同不同子網」

## 故事鉤子

叮！道場的第二扇門比較大：不是只有 `/24` 到 `/30`，連 `/12`、`/20` 這種「前面 octet 也被借走」的大網路都要會切。路由老大 Rooty 把一張 `172.16.45.200/20` 拍在桌上：「這台在哪個子網？十秒。」

## 比喻

把 IP 位址想成「縣市、路、巷、門牌」四層地址。魔術數字就像找「這條路到底在哪一段」：你只需要盯著**會變的那一層**，其他層要嘛整段照抄（mask 是 255），要嘛整段歸零或填滿（mask 是 0）。

（比喻在此為止：真實地址的每一層都是 8 個 bit，而 mask 的邊界可以落在 octet 中間；那種情況就是「有趣的 octet」。）

## 正式說明

### 1. 找出「有趣的 octet」

看 subnet mask 的四個 octet：

- `255`：這個 octet 全是網路部分，網路位址**照抄**。
- `0`：全是主機部分，網路位址填 **0**，廣播位址填 **255**。
- **既不是 255 也不是 0 的那個 octet**（128、192、224、240、248、252、254）：就是「有趣的 octet」，在這裡用魔術數字。

| Prefix 範圍 | 有趣的 octet | 範例 |
|---|---|---|
| /1 - /7 | 第 1 個（考試少見） | /4 → 240.0.0.0 |
| /9 - /15 | 第 2 個 | /12 → 255.240.0.0 |
| /17 - /23 | 第 3 個 | /20 → 255.255.240.0 |
| /25 - /30 | 第 4 個 | /26 → 255.255.255.192 |
| /8、/16、/24 | 沒有（剛好整數 octet） | 直接照抄 |

**block size = 256 − 有趣 octet 的 mask 值**，作用在**那個 octet**。

### 2. 跨 octet 速算流程

1. 找有趣的 octet 與 block size。
2. 該 octet 的 IP 值往下對齊 block size 的倍數 → 網路位址在這個 octet 的值。
3. 它**之前**的 octet 照抄；它**之後**的 octet 填 0。
4. 廣播位址：該 octet 取 `網路值 + block − 1`；它之後的 octet 填 255。

例 1：`172.16.45.200/20`
mask `255.255.240.0`，有趣的是第 3 個 octet，block = 256 − 240 = 16。45 落在 32 到 47。
- 網路：`172.16.32.0/20`
- 廣播：`172.16.47.255`
- 可用：`172.16.32.1 - 172.16.47.254`，共 2^12 − 2 = 4094 台。

例 2：`10.77.200.9/12`
mask `255.240.0.0`，有趣的是第 2 個 octet，block = 16。77 落在 64 到 79。
- 網路：`10.64.0.0/12`
- 廣播：`10.79.255.255`
- 可用：`10.64.0.1 - 10.79.255.254`，共 2^20 − 2 = 1,048,574 台。

例 3：`10.10.50.1/22`
mask `255.255.252.0`，第 3 個 octet，block = 4。50 落在 48 到 51。
- 網路：`10.10.48.0/22`，廣播：`10.10.51.255`，可用 1022 台。

例 4（Class A 大題）：`10.217.182.223/11`
mask `255.224.0.0`，第 2 個 octet，block = 32。217 落在 192 到 223。
- 網路：`10.192.0.0/11`，第一個可用：`10.192.0.1`
- 廣播：`10.223.255.255`，最後可用：`10.223.255.254`
- 可用主機：2^21 − 2 = 2,097,150 台

例 5（Class A 切子網）：`10.0.0.0/8` 要切出至少 2000 個子網：2^11 = 2048，借 11 bit，prefix = `/19`（mask `255.255.224.0`），主機位元剩 13，每個子網 2^13 − 2 = 8190 台。

Class A、B、C 的算法完全一樣，只是數字比較大。

（均已用 `python3 -I` + `ipaddress` 驗算。）

### 3. 從需求反推：Class B 的例子

- 手上 `172.16.0.0/16`，要 **80 個子網**：借 6 bit 只有 64 個不夠；借 7 bit 有 128 個，所以 `/23`（mask `255.255.254.0`）。子網依序是 `172.16.0.0/23`、`172.16.2.0/23`、`172.16.4.0/23`...，每個 block = 2。
- 同一個 `/16` 要 **500 個子網**：2^9 = 512，借 9 bit 變 `/25`。**你可以從第 3 個 octet 一路借到第 4 個 octet**，Class B 一樣能用 `/25`、`/26`。
- 要 **250 個子網且每個至少 250 台主機**：借 8 bit 得 256 個子網，主機位元 8 得 254 台，兩個條件都滿足，所以 `/24`。

小提醒：在 Cisco CLI 設定介面 IP 時要輸入 **點分十進位 mask**（如 `255.255.254.0`），不能輸入 `/23`。

### 4. 兩台主機在不在同一個子網？

做法：用同一個 prefix 把兩台都算成網路位址，比對是否相同。

| 主機 A | 主機 B | Prefix | 網路 A | 網路 B | 同子網？ |
|---|---|---|---|---|---|
| 192.168.1.70 | 192.168.1.120 | /26 | 192.168.1.64 | 192.168.1.64 | 是 |
| 192.168.1.70 | 192.168.1.130 | /26 | 192.168.1.64 | 192.168.1.128 | 否 |
| 10.0.15.200 | 10.0.16.5 | /20 | 10.0.0.0 | 10.0.16.0 | 否 |
| 10.0.15.200 | 10.0.16.5 | /16 | 10.0.0.0 | 10.0.0.0 | 是 |

不同子網的主機互相通訊，必須經過 **router**（預設 gateway）。同子網則可直接用 ARP 找對方。

## 考試會怎麼考

1. 給 `172.x.y.z/20` 之類的跨 octet 位址，求網路位址或廣播位址。
2. 「哪個 IP 不屬於這個子網？」或「哪個位址可以分配給這台主機（不是網路／廣播位址）？」
3. 「為什麼 PC A 不能直接 ping PC B？」：mask 不一致，或根本不在同子網。
4. 陷阱：廣播位址不只是最後 octet 填 255，**有趣 octet 之後的每個 octet 都填 255**（`172.16.47.255`，不是 `172.16.32.255`）。
5. 陷阱：`/20` 的有趣 octet 是第 **3** 個，不是第 4 個。

## Exam Keywords

| English term | 中文 | One-line definition |
|---|---|---|
| interesting octet | 有趣的 octet | The octet whose mask value is neither 0 nor 255; the block size is applied there. |
| same subnet | 同一個子網 | Two hosts whose addresses give the same network address when the same mask is applied. |
| default gateway | 預設閘道 | The router address a host uses to reach destinations outside its own subnet. |
| dotted-decimal mask | 點分十進位遮罩 | The mask format required when configuring an IP address on a Cisco CLI (for example 255.255.254.0). |
| first / last usable address | 第一個／最後一個可用位址 | Network address + 1 and broadcast address − 1. |

## 記憶口訣

「**看 mask 找 255 和 0 中間的那一個**」，它是魔術數字的戰場；之前抄、之後零（廣播之後 255）。

## Check-in

**Q1.** What are the network and broadcast addresses of host 172.20.200.5/21?
A. 172.20.200.0 / 172.20.207.255　B. 172.20.192.0 / 172.20.199.255　C. 172.20.200.0 / 172.20.200.255　D. 172.20.200.0 / 172.20.215.255

**Q2.** Host 10.5.130.1/17 sends a packet to 10.5.100.1/17. Which statement is true?
A. Both hosts are in 10.5.0.0/17, so they communicate directly　B. The hosts are in different subnets (10.5.128.0/17 and 10.5.0.0/17), so a router is required　C. Both hosts are in 10.5.0.0/16, so no router is needed　D. The hosts are in different subnets because their last octets differ

**Q3.** You must divide 172.16.0.0/16 into at least 30 subnets. Which prefix length should you choose to keep the most hosts per subnet?
A. /20　B. /21　C. /22　D. /19

<!-- AI-ONLY -->
先用 `python3 -I` 驗算過：`172.20.200.5/21`，有趣 octet 是第 3 個，mask 248，block = 8，200 / 8 = 25 整，所以 200 在 200 到 207。

**Q1** 答案：A。中文大意：172.20.200.5/21 的網路與廣播位址？網路 `172.20.200.0/21`，廣播 `172.20.207.255`。B 是用錯 block（192–199）；C 是 /24 的答案；D 範圍 16 太大（是 /20）。

**Q2** 答案：B。中文大意：10.5.130.1/17 與 10.5.100.1/17 能直接通訊嗎？/17 的 block = 128（第 3 個 octet）：130 落在 128–255，網路 `10.5.128.0/17`；100 落在 0–127，網路 `10.5.0.0/17`，不同子網，要經過 router。C 把 /17 誤當 /16；D 理由錯（要看 mask 切在哪，不是看最後一個 octet）。

**Q3** 答案：B。中文大意：把 /16 切成至少 30 個子網，保留最多主機該用哪個 prefix？2^5 = 32 ≥ 30，借 5 bit，prefix = /21。A（/20）只有 16 個子網，不夠；C（/22）有 64 個但主機較少；D（/19）只有 8 個。
<!-- /AI-ONLY -->


## 來源

- 計算皆以 `python3 -I` + `ipaddress` 驗算。
- 同子網通訊用 ARP、跨子網交給 default gateway：RFC 826（ARP）— https://www.rfc-editor.org/rfc/rfc826 ；ch03 routing 內容。
- `ip address <ip> <dotted-decimal mask>` 語法：Cisco IOS Configuring IPv4 Addresses — https://www.cisco.com/en/US/docs/ios-xml/ios/ipaddr_ipv4/configuration/15-1s/config-ipv4-addr.html
