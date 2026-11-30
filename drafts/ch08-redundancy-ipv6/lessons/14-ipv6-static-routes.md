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

> **IPv6 特例：** directly attached 的靜態路由 **不能用在 Ethernet 介面**（設定指令能輸入，但路由不會正常運作）。Ethernet 上請用 recursive 或 fully specified。序列（serial）介面可以。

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
- `FF00::/8` 指向 `Null0`（把 multicast 範圍丟棄，不用管）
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

**Lab 重點（WSBEVFANMmc）：** PC 用 SLAAC 取得位址與 default gateway（從 RA 的 link-local 來源學到）；R1 到 R3 LAN 走 `g0/1 + 2001:db8:0:13::2`（主線，fully specified），經 R2 的序列線路因為只有 link-local 位址，備援路由必須用 fully specified + AD 5。拔掉 R1–R3 線後，ping 仍通；traceroute 在 R2 那一跳會逾時一下，因為 R2 只有 link-local 位址、不可路由。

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

**Q1.** `ipv6 route 2001:db8:5::/64 g0/1 2001:db8:0:9::2` 是哪兩種類型？

**Q2.** 下一跳要用 link-local 位址，指令只寫了 next hop，IOS 會怎樣？

**Q3.** 主路由是 OSPF，要設 floating static 備援，AD 要設多少以上？

<!-- AI-ONLY -->
**Q1 答案：** Fully specified 與 network route。
**Q2 答案：** 顯示 `%Interface has to be specified for a link-local nexthop`，需補上 exit interface。
**Q3 答案：** 大於 110（例如 111 以上）。
<!-- /AI-ONLY -->

## 來源

- 逐字稿：rwkHfsWQwy8（三種靜態路由類型、Ethernet 不能用 directly attached、link-local next hop 錯誤訊息、floating AD）、WSBEVFANMmc（Lab）。
- 補充：Cisco 文件指出 ping link-local 位址時需要指定輸出介面（https://www.cisco.com/c/en/us/support/docs/ip/ip-version-6-ipv6/113328-ipv6-lla.html），與「link-local next hop 要指定 exit interface」同一原因（link-local 只在單一 link 有意義）。靜態路由的錯誤訊息文字與規則以逐字稿 Lab 為準；該 Cisco 頁面未列出此錯誤訊息。
