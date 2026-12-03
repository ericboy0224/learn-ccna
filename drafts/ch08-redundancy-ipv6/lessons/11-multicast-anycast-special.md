---
id: ch08-l11
title: Multicast、Anycast 與特殊位址
days: [32]
videos: [BrTMMOXFhDU]
exam: [1.9]
xp: 10
---

# Multicast、Anycast 與特殊位址

## 故事鉤子

叮！IPv6 把「廣播」整個拔掉了。Rooty 敲敲黑板：「那全城要怎麼公告？用 multicast，只通知有加入群組的人。」今天的主角：multicast、anycast，以及兩個超短的位址 `::` 和 `::1`。

## 比喻

- **Unicast**：一對一寫信。
- **Broadcast**（IPv4 才有）：對著全場大喊。
- **Multicast**：在 LINE 群組貼公告，只有加入群組的人收到。
- **Anycast**：同一個客服號碼由多個據點共用，來電會被接到「路由上離你最近」的那一個據點。

> **比喻在此為止：** LINE 群組是應用層軟體，而 IPv6 multicast 是網路層位址，靠主機「加入群組」並由交換器／路由器轉送；anycast 的「最近」是依路由協定的 metric，而不是地理距離，也不是某個中央總機在轉接。

## 正式說明

**四種傳送類型：** unicast（一對一）、broadcast（一對全部，IPv6 沒有）、multicast（一對多，限已加入群組者）、anycast（一對「多個中最近的一個」）。

**IPv6 multicast：** `ff00::/8`。必背常用位址：

| 用途 | IPv6 | IPv4 對照 |
|---|---|---|
| All nodes（等同廣播） | `ff02::1` | `224.0.0.1` |
| All routers | `ff02::2` | `224.0.0.2` |
| OSPF 路由器 | `ff02::5` | `224.0.0.5` |
| OSPF DR/BDR | `ff02::6` | `224.0.0.6` |
| RIP | `ff02::9` | `224.0.0.9` |
| EIGRP | `ff02::a` | `224.0.0.10` |

**Scope（範圍）：** 第 4 個 hex 字元決定範圍（`ff0X`）：

| 前綴 | 範圍 |
|---|---|
| `ff01` | interface-local（不出本機） |
| `ff02` | link-local（本子網，不被路由） |
| `ff05` | site-local |
| `ff08` | organization-local |
| `ff0e` | global |

> 注意：multicast 的「link-local scope」與 `fe80::` 的 link-local **位址** 是不同概念，但都不離開本子網。

**Anycast：** 沒有專屬位址範圍。把同一個 unicast 位址設在多台路由器上，用 `anycast` 關鍵字標記，路由協定通告後，封包會送往 metric 最小（最近）的那一台。

```
R1(config-if)# ipv6 address 2001:db8:0:1::99/128 anycast
```

**特殊位址：**

- `::`（unspecified）：裝置還不知道自己位址時用；預設路由是 `::/0`（對應 IPv4 的 `0.0.0.0/0`）。
- `::1`（loopback）：測本機協定堆疊（對應 IPv4 的 `127.0.0.1`，但 IPv6 只用一個位址，不浪費一整段）。

## 指令與輸出

```
R1# show ipv6 interface g0/1
GigabitEthernet0/1 is up, line protocol is up
  IPv6 is enabled, link-local address is FE80::212:7FFF:FE00:A1C2
  Global unicast address(es):
    2001:DB8:0:1:212:7FFF:FE00:A1C2, subnet is 2001:DB8:0:1::/64 [EUI]
    2001:DB8:0:1::99, subnet is 2001:DB8:0:1::99/128 [ANY]
  Joined group address(es):
    FF02::1
    FF02::2
    FF02::1:FF00:99
    FF02::1:FF00:A1C2
```

`[EUI]` 代表 EUI-64 產生，`[ANY]` 代表 anycast。`FF02::1` 與 `FF02::2` 是路由器自動加入的群組（`FF02::2` 需有 `ipv6 unicast-routing`）；每個單播／anycast 位址各對應一個 solicited-node 群組（anycast `::99` 對應 `FF02::1:FF00:99`；link-local 與 EUI-64 位址末 24 bit 相同，所以共用同一組）；`FF02::1:FFxx:xxxx` 是 solicited-node multicast（第 13 課解釋）。

## 考試會怎麼考

- 「所有路由器的 link-local multicast 位址」→ `ff02::2`（不是 `ff02::1`、不是 `ff01`）。
- 不可被路由的前綴：link-local `fe80::/10`、`ff02::` 範圍的 multicast。
- 配對題：unicast / broadcast / multicast / anycast 的箭頭圖。
- **陷阱**：IPv6 沒有 broadcast。「類似廣播」的是 `ff02::1`。
- **陷阱**：`ff01`（interface-local）連本子網都不到。
- **陷阱**：anycast 位址看起來就是普通 unicast，沒有特殊範圍。

## Exam Keywords

| English term | 中文 | One-line definition |
|---|---|---|
| Multicast (FF00::/8) | 群播 | One-to-many delivery to hosts that have joined the group. |
| All-nodes multicast (FF02::1) | 所有節點群播 | The link-local group that behaves like a broadcast. |
| All-routers multicast (FF02::2) | 所有路由器群播 | The link-local group joined by all IPv6 routers. |
| Scope | 範圍 | The fourth hex digit of a multicast address: 1 interface-local, 2 link-local, 5 site-local, 8 organization-local, E global. |
| Anycast | 任播 | One-to-one-of-many; the packet goes to the nearest device sharing the address. |
| Unspecified address (::) | 未指定位址 | All zeros; used when a device does not yet have an address; ::/0 is the default route. |
| Loopback (::1) | 回送位址 | Tests the local IPv6 stack; never leaves the device. |

## 記憶口訣

**「IPv4 的尾數照搬：5 是 OSPF，9 是 RIP，A（10）是 EIGRP。」**
**「ff0 後面的數字越大，傳得越遠：1 本機、2 本線、5 本站、8 本組織、e 全球。」**

## Check-in

**Q1.** Which IPv6 link-local multicast address targets **all routers** on the local link?
- A. `ff02::1`
- B. `ff02::2`
- C. `ff01::2`
- D. `ff02::5`

**Q2.** How is the IPv6 default route represented?
- A. `0.0.0.0/0`
- B. `::1/128`
- C. `::/0`
- D. `ff00::/8`

**Q3.** Multiple servers share the exact same IPv6 unicast address, and routers deliver each client's packet to whichever server is **closest** according to the routing protocol metric. Which delivery method is this?
- A. Unicast
- B. Broadcast
- C. Multicast
- D. Anycast

<!-- AI-ONLY -->
**Q1 答案：B。**
中文大意：哪個 IPv6 link-local 群播位址指向本地鏈路上的「所有路由器」？
解析：`ff02::2` 是 All-Routers multicast；`ff02::1` 是 All-Nodes；`ff01::2` 是 interface-local（不出本機）；`ff02::5` 是所有 OSPFv3 路由器。

**Q2 答案：C。**
中文大意：IPv6 的預設路由怎麼表示？
解析：`::/0`（對應 IPv4 的 `0.0.0.0/0`）；`::1/128` 是 loopback；`ff00::/8` 是 multicast 前綴。

**Q3 答案：D。**
中文大意：多台設備共用同一個 IPv6 單播位址，封包自動送到路由上「最近」的那一台，這叫什麼？
解析：**Anycast**（一對「多者中最近的一個」），沒有獨立前綴，取自一般 unicast 位址空間。

**答錯引導：** Q1 若選 A（`ff02::1`），記住「1 是全部節點（all nodes），2 才是路由器（all routers）」。
<!-- /AI-ONLY -->

## 來源

- RFC 4291 — IP Version 6 Addressing Architecture（`FF00::/8`、scope 1/2/5/8/E、Anycast、`::/128`、`::1/128`）：https://datatracker.ietf.org/doc/html/rfc4291
- IANA IPv6 Multicast Address Space Registry（`FF02::1` All Nodes、`FF02::2` All Routers、`FF02::5` OSPFv3、`FF02::6` OSPF DR、`FF02::9` RIPng、`FF02::A` EIGRP）：https://www.iana.org/assignments/ipv6-multicast-addresses/ipv6-multicast-addresses.xhtml
- Cisco CCNA 200-301 v1.1 Exam Topics（Exam 1.9）：https://learningnetwork.cisco.com/s/ccna-exam-topics
