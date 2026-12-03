---
id: ch08-l13
title: NDP 全家桶：NS/NA、RS/RA、SLAAC 與 DAD
days: [33]
videos: [rwkHfsWQwy8, WSBEVFANMmc]
exam: [1.8, 1.9]
xp: 10
---

# NDP 全家桶：NS/NA、RS/RA、SLAAC 與 DAD

## 故事鉤子

叮！IPv6 沒有 ARP，也沒有廣播。那電腦怎麼找到對方的 MAC？怎麼知道誰是路由器？Rooty 翻出一份新名單：「NDP，Neighbor Discovery Protocol，鄰居探索協定。它把 ARP、找路由器、自動設位址、檢查重複位址全包了。」

## 比喻

NDP 像社區的住戶手冊：

- **NS / NA**：敲鄰居的門問「你家是哪間？」（NS），鄰居回「我是 0x… 號。」（NA）。
- **RS / RA**：新搬來的住戶大喊「有管理員嗎？」（RS），管理員回「我是，這裡是 2001:db8::/64。」（RA）。
- **SLAAC**：拿到社區編號後，自己用門牌（MAC）編一個住址。
- **DAD**：在自己門口喊「有人跟我同一個住址嗎？」

> **比喻在此為止：** NDP 不是「一位管理員」，而是主機與路由器之間用 ICMPv6 訊息直接對話；NS/NA 是用 multicast（solicited-node）而不是挨家挨戶敲門，RA 也是路由器主動定期廣告，不必有人來問。

## 正式說明

**NDP 使用 ICMPv6 訊息：**

| 訊息 | ICMPv6 type | 目的位址 | 功能 |
|---|---|---|---|
| NS（Neighbor Solicitation） | 135 | 對方的 solicited-node multicast | 相當於 ARP request，問 MAC |
| NA（Neighbor Advertisement） | 136 | 對方的 unicast | 相當於 ARP reply，答 MAC |
| RS（Router Solicitation） | 133 | `ff02::2`（all routers） | 主機問「誰是路由器？」 |
| RA（Router Advertisement） | 134 | `ff02::1`（all nodes） | 路由器通告 prefix、自己的存在；也會定期主動發 |

**Solicited-node multicast：** 由 unicast 位址產生 = `ff02::1:ff` + unicast 位址 **最後 6 個 hex 字元**。

```
2001:db8::78:9abc → ff02::1:ff78:9abc
```

好處：NS 只送給可能的目標，不像 ARP 吵醒整個子網。

**IPv6 沒有 ARP table，改用 neighbor table**（`show ipv6 neighbors`）。

**SLAAC（Stateless Address Autoconfiguration）：** 主機用 RS/RA 學到 prefix（如 `2001:db8::/64`），再自己產生 interface ID（EUI-64 或隨機，視裝置而定）→ 完整位址。路由器上的指令：`ipv6 address autoconfig`。注意：路由器要有 `ipv6 unicast-routing`，否則不送 RA，SLAAC 無法運作。主機也可從 RA 的 source（路由器的 link-local）學到 default gateway。

**DAD（Duplicate Address Detection）：** 介面啟用或設定新位址時，裝置先將該位址標為 tentative，並以**未指定來源位址 `::`** 對**自己的位址**發送 NS（目的為自己的 solicited-node multicast，依 RFC 4862）。沒人回 NA → 位址唯一、正式啟用；有人回 NA → 偵測到重複。

## 指令與輸出

```
R1# show ipv6 neighbors
IPv6 Address                              Age Link-layer Addr State Interface
2001:DB8::78:9ABC                           0 0019.e8a1.7800  REACH Gi0/0
FE80::219:E8FF:FEA1:7800                    0 0019.e8a1.7800  REACH Gi0/0
```

`REACH` = reachable。同一台 R2 有兩筆（global 與 link-local），MAC 相同。

SLAAC：

```
R2(config)# interface g0/0
R2(config-if)# ipv6 address autoconfig
R2(config-if)# end
R2# show ipv6 interface brief g0/0
GigabitEthernet0/0     [up/up]
    FE80::219:E8FF:FEA1:7800
    2001:DB8::219:E8FF:FEA1:7800
```

R2 從 R1 的 RA 學到 `2001:db8::/64`，再用 EUI-64 補上後 64 bit。

DAD 偵測到重複時，console 會看到類似：

```
%IPV6_ND-4-DUPLICATE: Duplicate address 2001:DB8::1 on GigabitEthernet0/0
```

**進階補充：SLAAC 與 DHCPv6 的 RA 旗標。** 路由器發 RA 時帶有 M（Managed）與 O（Other）兩個旗標：

| 方式 | RA 旗標 | 位址從哪來 | 其他資訊（如 DNS） |
|---|---|---|---|
| SLAAC | M=0、O=0（Cisco 路由器預設） | 主機自己用 RA 的 prefix + interface ID 產生 | 無 |
| Stateless DHCPv6 | O=1、M=0 | SLAAC | DHCPv6 伺服器提供 |
| Stateful DHCPv6 | M=1 | DHCPv6 伺服器配發並記錄 | DHCPv6 伺服器提供 |

IOS 介面指令：`ipv6 nd other-config-flag`、`ipv6 nd managed-config-flag`。

## 考試會怎麼考

- **R2 告訴 R1 自己的 MAC，這是什麼訊息？** NA。
- **DAD 送的訊息：** NS（目的是自己的 solicited-node multicast）。
- **RA 的目的位址：** `ff02::1`；**RS** 是 `ff02::2`。
- **陷阱**：NS/NA 不是 RS/RA。RS/RA 是找路由器與 prefix；NS/NA 是解 MAC 與 DAD。
- **陷阱**：IPv6 沒有 ARP、沒有 broadcast，換成 NDP 與 multicast。
- **陷阱**：SLAAC 需要路由器送 RA，路由器沒開 `ipv6 unicast-routing` 就不送 RA。
- **陷阱**：`ipv6 address autoconfig` 不需要輸入 prefix（prefix 從 RA 學到）；`ipv6 address <prefix>/64 eui-64` 才要手動給 prefix。

## Exam Keywords

| English term | 中文 | One-line definition |
|---|---|---|
| Neighbor Discovery Protocol (NDP) | 鄰居探索協定 | The IPv6 protocol that replaces ARP and also discovers routers, supports SLAAC and DAD. |
| Neighbor Solicitation (NS) / Advertisement (NA) | 鄰居請求／通告 | ICMPv6 types 135/136; the NDP equivalents of ARP request/reply. |
| Router Solicitation (RS) / Advertisement (RA) | 路由器請求／通告 | ICMPv6 types 133/134; hosts discover routers and the local prefix. |
| Solicited-node multicast address | 被請求節點群播位址 | FF02::1:FF plus the last 24 bits of a unicast address. |
| SLAAC | 無狀態位址自動設定 | A host builds its own IPv6 address from the RA prefix and a generated interface ID. |
| Duplicate Address Detection (DAD) | 重複位址偵測 | A device sends an NS for its own address to check that no one else uses it. |
| IPv6 neighbor table | IPv6 鄰居表 | The table (show ipv6 neighbors) that replaces the ARP table. |

## 記憶口訣

**「N 找鄰居（MAC 與 DAD），R 找路由器（prefix 與 gateway）。」**
**「Solicit 是問，Advertise 是答。RS 去 2，RA 去 1。」**

## Check-in

**Q1.** A newly booted IPv6 host wants to immediately discover local routers, the network prefix, and its default gateway. Which NDP message does it send, and to which destination address?
- A. Neighbor Solicitation (NS, type 135) to `ff02::1`
- B. Router Solicitation (RS, type 133) to `ff02::2`
- C. Router Advertisement (RA, type 134) to `ff02::2`
- D. Neighbor Advertisement (NA, type 136) to `ff02::1`

**Q2.** What is the solicited-node multicast address for the IPv6 unicast address `2001:db8::78:9abc`?
- A. `ff02::1:ff78:9abc`
- B. `ff02::1:ff00:9abc`
- C. `ff02::2:ff78:9abc`
- D. `ff02::1:ffdb:8078`

**Q3.** Why do LAN hosts fail to obtain a global unicast address via SLAAC when `ipv6 unicast-routing` is NOT configured on their default gateway router?
- A. Because `ipv6 unicast-routing` is required to enable DHCPv6 on PCs
- B. Because without `ipv6 unicast-routing`, the Cisco router does not send Router Advertisements (RAs), so hosts never learn the network prefix
- C. Because DAD drops all RS messages unless `ipv6 unicast-routing` is enabled
- D. Because interfaces have no link-local address without `ipv6 unicast-routing`

<!-- AI-ONLY -->
**Q1 答案：B。**
中文大意：新開機的 IPv6 主機想立刻發現本地路由器、網路前綴與預設閘道，會先送哪種 NDP 訊息、目的地為何？
解析：主機送 **RS（Router Solicitation，ICMPv6 type 133）** 到 All-Routers 群播 **`ff02::2`**，路由器則回覆 RA（type 134）。

**Q2 答案：A。**
中文大意：`2001:db8::78:9abc` 對應的 solicited-node multicast 位址為何？
解析：固定前綴 `ff02::1:ff` 加上單播位址最後 24 bit（最後 6 個 hex 字元 `78:9abc`）→ **`ff02::1:ff78:9abc`**。

**Q3 答案：B。**
中文大意：為何路由器沒開 `ipv6 unicast-routing` 時，LAN 主機無法透過 SLAAC 拿到位址？
解析：Cisco 路由器未啟用 `ipv6 unicast-routing` 時不會發送 RA（Router Advertisement），主機因此無法學到 `/64` prefix 與預設閘道。

**答錯引導：** Q1 若選 A，提醒口訣「R 找路由器（RS 去 `ff02::2`、RA 去 `ff02::1`），N 找鄰居（解 MAC 與 DAD）！」
<!-- /AI-ONLY -->

## 來源

- RFC 4861 — Neighbor Discovery for IP version 6 (NDP)（RS 133 / RA 134 / NS 135 / NA 136）：https://datatracker.ietf.org/doc/html/rfc4861
- RFC 4862 — IPv6 Stateless Address Autoconfiguration (SLAAC) & DAD（`::` 來源 NS）：https://datatracker.ietf.org/doc/html/rfc4862
- RFC 4291 §2.7.1 — Solicited-Node Multicast Address：https://datatracker.ietf.org/doc/html/rfc4291
- Cisco IPv6 Troubleshooting Guide（M/O flags 與 SLAAC/DHCPv6）：https://www.cisco.com/c/en/us/support/docs/ip/ip-version-6-ipv6/213272-troubleshoot-ipv6-dynamic-address-assign.html
- Cisco CCNA 200-301 v1.1 Exam Topics（Exam 1.8, 1.9）：https://learningnetwork.cisco.com/s/ccna-exam-topics
