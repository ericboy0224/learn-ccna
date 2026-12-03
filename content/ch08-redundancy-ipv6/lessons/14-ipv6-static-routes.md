---
id: ch08-l14
title: IPv6 靜態路由：三種寫法、四種用途
days: [33]
videos: [rwkHfsWQwy8, WSBEVFANMmc]
exam: [3.3]
xp: 10
---

# IPv6 靜態路由：三種寫法、四種用途

## 故事鉤子

叮！新城的最後一關：讓 PC1 找到 PC2，而且主線斷了要自動走備援。Rooty：「你在 ch03 已經學過 IPv4 靜態路由。IPv6 的差別只有三件事：指令是 `ipv6 route`、別忘了 `ipv6 unicast-routing`，還有 link-local next hop 的特殊規則。」

## 比喻

靜態路由是「手寫路標」。三種寫法就像三種路標：

- **只寫出口**（directly attached）：「往 3 號門走」。
- **只寫下一站**（recursive）：「去找小華」，但要先查小華在哪個門（要查兩次路由表）。
- **兩個都寫**（fully specified）：「從 3 號門找小華」，最明確。

> **比喻在此為止：** 路標是單向的指示；真實網路要 **雙向都有路由**（回程路由），否則封包去得了回不來。而且 IPv6 的 directly attached 在 Ethernet 上不能用，路標比喻無法解釋這個特例。

## 正式說明

**IPv6 靜態路由格式：**

```
ipv6 route <prefix>/<length> { <exit-interface> | <next-hop> | <exit-interface> <next-hop> } [AD]
```

**三種寫法（IPv4 也一樣）：**

| 類型 | 指定了什麼 | 範例 |
|---|---|---|
| Directly attached | 只有 exit interface | `ipv6 route 2001:db8:0:3::/64 s0/0/0` |
| Recursive | 只有 next hop | `ipv6 route 2001:db8:0:3::/64 2001:db8:0:13::2` |
| Fully specified | 兩者都有 | `ipv6 route 2001:db8:0:3::/64 g0/0 2001:db8:0:13::2` |

> **IPv6 特例：** directly attached 的靜態路由 **不能用在 Ethernet 介面**（IOS 接受這條指令，但 IPv6 沒有類似 proxy ARP 的機制，路由器會對每個目的位址直接送 NS，通常無法正常轉送）。Ethernet 上請用 recursive 或 fully specified。序列（serial）介面可以。

**四種用途：**

| 類型 | 寫法 |
|---|---|
| Network route | `/64` 這類子網 |
| Host route | `/128` |
| Default route | `::/0`（對應 IPv4 `0.0.0.0/0`） |
| Floating static | 最後加上較大的 AD，例如 `ipv6 route 2001:db8:0:3::/64 s0/0/0 fe80::2 5` |

**Floating static：** 靜態路由預設 AD（Administrative Distance）是 **1**。要當備援就設 **比主路由大** 的 AD；若主路由是 OSPF（AD 110），備援 AD 要大於 110；EIGRP（AD 90）則大於 90。

**Link-local 當 next hop：** 必須同時指定 exit interface（fully specified），因為路由器無法自己判斷這個 link-local 位於哪個介面。

```
R1(config)# ipv6 route 2001:db8:0:3::/64 fe80::2
%Interface has to be specified for a link-local nexthop
R1(config)# ipv6 route 2001:db8:0:3::/64 s0/0/0 fe80::2
```

**IPv6 路由表與 IPv4 路由表是分開的。** `show ipv6 route` 會自動產生：

- `C`：直連網路（`/64`）
- `L`：本機位址的 host route（`/128`）
- `L FF00::/8 [0/0] via Null0, receive`：IOS 自動建立的內建項目（涵蓋整個 multicast 範圍），不是你設定的；確切語意依平台而異，考綱不要求，看到時知道是正常內建項目即可。
- link-local 位址 **不會** 出現在路由表。

## 指令與輸出

R1（LAN `2001:db8:0:1::/64`，通往 R3 的主線 `2001:db8:0:13::/64`）：

```
R1(config)# ipv6 unicast-routing
R1(config)# ipv6 route 2001:db8:0:3::/64 g0/0 2001:db8:0:13::2
R1(config)# ipv6 route 2001:db8:0:3::/64 s0/0/0 fe80::2 5
```

```
R1# show ipv6 route
IPv6 Routing Table - default - 6 entries
Codes: C - Connected, L - Local, S - Static, ...（略）
C   2001:DB8:0:1::/64 [0/0]
     via GigabitEthernet0/1, directly connected
L   2001:DB8:0:1::1/128 [0/0]
     via GigabitEthernet0/1, receive
C   2001:DB8:0:13::/64 [0/0]
     via GigabitEthernet0/0, directly connected
L   2001:DB8:0:13::1/128 [0/0]
     via GigabitEthernet0/0, receive
S   2001:DB8:0:3::/64 [1/0]
     via 2001:DB8:0:13::2, GigabitEthernet0/0
L   FF00::/8 [0/0]
     via Null0, receive
```

AD 5 的 floating 路由此時不在路由表中（被 AD 1 的主路由壓過），但在 `show running-config | include ipv6 route` 看得到。主線斷開後它才會出現。

**實作觀察：** PC 用 SLAAC 取得位址，default gateway 取自 RA 來源（路由器的 link-local）。R1 到 R3 LAN 平常走 `g0/0` + `2001:db8:0:13::2`（主線，fully specified，AD 1）；拔掉 R1–R3 主線後，備援（AD 5，經 R2 序列線，next hop 為 R2 的 link-local）才進入路由表，ping 仍通。traceroute 經過只有 link-local 位址的 R2 時，該跳的回應來源是 link-local，可能顯示逾時或位址異常；這是預期現象，不代表轉送失敗。

## 考試會怎麼考

- 判斷一條指令是哪一種：是 recursive 還是 fully specified？是 network 還是 host？（可同時選兩個：例如 fully specified + network）
- **link-local next hop 一定要寫 exit interface。**
- **漏了 `ipv6 unicast-routing`** → 一切設定正確卻不通，還送不出 RA。
- **選 AD**：備援路由 AD 要大於主路由。
- 排錯題：R3 沒有回程路由。要 ping 通，兩邊都要有路由。

## Exam Keywords

| English term | 中文 | One-line definition |
|---|---|---|
| ipv6 route | IPv6 靜態路由指令 | Global config command that adds an IPv6 static route. |
| Directly attached static route | 直連式靜態路由 | A static route that specifies only the exit interface. |
| Recursive static route | 遞迴式靜態路由 | A static route that specifies only the next-hop address. |
| Fully specified static route | 完整指定靜態路由 | A static route that specifies both the exit interface and the next-hop address. |
| Host route (/128) | 主機路由 | A route to a single host using a /128 prefix length. |
| Default route (::/0) | 預設路由 | The IPv6 route that matches any destination. |
| Floating static route | 浮動靜態路由 | A backup static route with an administrative distance higher than the primary route. |

## 記憶口訣

**「寫出口、寫下一站、兩個都寫；/128 找人、::/0 兜底、AD 大的當備胎。」**

## Check-in

**Q1.** Which two static route classifications apply to `ipv6 route 2001:db8:5::/64 g0/1 2001:db8:0:9::2`? (Choose two.)
- A. Directly attached
- B. Recursive
- C. Fully specified
- D. Network route
- E. Host route

**Q2.** An administrator configures `ipv6 route 2001:db8:0:3::/64 fe80::2` without specifying an exit interface. What happens on Cisco IOS?
- A. IOS installs it as a recursive static route
- B. IOS rejects it with `%Interface has to be specified for a link-local nexthop`
- C. IOS automatically binds it to `GigabitEthernet0/0`
- D. IOS installs it with Administrative Distance 255

**Q3.** A router's primary route to `2001:db8:99::/64` is learned via OSPFv3 (AD `110`). What Administrative Distance must be configured on a floating static backup route so it only enters the routing table if the OSPF route fails?
- A. `1`
- B. `90`
- C. `110`
- D. Greater than `110` (for example, `115` or `120`)

<!-- AI-ONLY -->
**Q1 答案：C、D。**
中文大意：`ipv6 route 2001:db8:5::/64 g0/1 2001:db8:0:9::2` 同時屬於哪兩種靜態路由類型？（複選兩項）
解析：同時寫了出口介面 `g0/1` 與下一跳位址 `2001:db8:0:9::2` → **Fully specified**；目的為 `/64` 網段 → **Network route**（`/128` 才是 host route）。

**Q2 答案：B。**
中文大意：用 link-local `fe80::2` 當下一跳卻沒寫出口介面，Cisco IOS 會如何回應？
解析：Link-local 只在單一鏈路有效、路由器無法自行判別該從哪個介面送出，因此 IOS 會拒絕並顯示 `%Interface has to be specified for a link-local nexthop`。

**Q3 答案：D。**
中文大意：主路由來自 OSPF（AD 110），浮動靜態備援路由的 AD 應設為多少？
解析：備援靜態路由的 AD 必須**大於主路由（> 110）**，平常才不會蓋掉 OSPF，等 OSPF 失效時才浮上路由表。

**答錯引導：** Q3 若選 A（1），提醒「AD 越小越優先！設 1 的話靜態路由會直接壓過 OSPF（110）變成主路由！」
<!-- /AI-ONLY -->

## 來源

- Cisco IOS IPv6 Configuration Guide — Implementing Static Routes for IPv6（directly attached / recursive / fully specified / floating static）：https://www.cisco.com/c/en/us/td/docs/ios-xml/ios/ipv6/configuration/15-2mt/ip6-15-2mt-book/ip6-stat-routes.html
- Cisco Support — IPv6 Link-Local Addresses（link-local 必須指定出口介面之原因）：https://www.cisco.com/c/en/us/support/docs/ip/ip-version-6-ipv6/113328-ipv6-lla.html
- Cisco CCNA 200-301 v1.1 Exam Topics（Exam 3.3）：https://learningnetwork.cisco.com/s/ccna-exam-topics
