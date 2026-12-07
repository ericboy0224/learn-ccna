---
id: ch03-l01
title: 路由是什麼？路由表、C 與 L 路由、最長前綴比對
days: [11]
videos: [aHwAm8GYbn8]
exam: [3.1, 3.2, 3.2.a]
xp: 10
---

## 故事鉤子

封包城的十字路口亮起紅燈：一個封包停在路口，東張西望。「我要去 192.168.4.10，請問往哪走？」交通警察 Rooty 抬起眼皮：「路徑，永遠要先問下一跳在哪。」小交 Switchy 在旁邊舉手：「叮！先別急，要知道封包怎麼被指路，得先看懂路由器腦袋裡那本『路線指南』。」

## 比喻

叮！把 **switch** 想成社區警衛：他背熟每戶人家的**門牌（MAC address）**，只要信封上的門牌他認得，就直接遞過去；不認得就大喊「誰是 aa:bb:cc？」（flood）。

把 **router** 想成捷運總站的指路員：他手上有一本**路線指南（routing table）**，裡面寫的是「去 X 區請搭哪條線」。信封上的地區他完全沒聽過？他不會大喊，只會說「查無此地」，把信丟掉（drop）。

> 比喻在此為止：真實的 switch 看的是 frame 的 MAC address（只比對「完全相同」），router 看的是 IP packet 的目的 IP（比對「前綴範圍」，選最具體的）。警衛與指路員只是幫你記住「誰會 flood、誰會 drop」。

## 正式說明

**Routing（路由）**：router 決定 IP 封包（packet）該走哪條路到達目的地的過程。

- Switch 有 **MAC address table**（記「MAC → 哪個 port」）；Router 有 **routing table**（記「目的網路 → 下一步怎麼走」）。
- Router 學路由的方式：
  - **Dynamic routing（動態路由）**：用 OSPF 等協定自動互相交換（之後的章節會學）。
  - **Static routing（靜態路由）**：管理員手動輸入（下一課）。
  - **Connected / Local 路由**：不屬於上面兩種，設定 IP 位址並啟用介面時**自動出現**。
- 每一條 route 就是一道「指令」：
  - 「要去網路 X，請交給 next hop（下一跳，也就是路徑上的下一台 router）Y」
  - 「目的地就在我直接連的網路上，從這個介面直接送」
  - 「目的地是我自己的 IP，自己收下，不要轉送」

### C 與 L 兩種自動路由

設定好介面 IP 並 `no shutdown` 之後，**每個介面自動多兩條路由**：

| 代碼 | 名稱 | 目的地 | 遮罩 | 意思 |
|---|---|---|---|---|
| **C** | Connected | 介面所在的**整個網路** | 介面設定的遮罩（如 /24） | 這網段的主機，從該介面直接送 |
| **L** | Local | 介面**自己那一個 IP** | 固定 **/32** | 這是我自己的 IP，收下別轉送 |

例：介面 IP 是 `192.168.1.1/24`，把主機位元全改成 0 得到 `192.168.1.0/24` 的 C 路由，再加一條 `192.168.1.1/32` 的 L 路由。介面如果被 `shutdown`，這兩條就會消失。

### Match（符合）與 Longest Prefix Match（最長前綴比對）

- 路由「符合」封包：封包的**目的 IP 落在該路由的網路範圍內**。`192.168.1.0/24` 涵蓋 192.168.1.0 ~ 192.168.1.255，所以 192.168.1.60 符合，192.168.2.1 不符合。
- 若**多條路由同時符合**，router 選**前綴長度（prefix length）最長**的那條，也就是「最具體（most specific）」的那條。
- 完全沒有符合的路由：**drop 封包**。Router **不會 flood**。

```
目的 IP 192.168.1.1 同時符合：
  192.168.1.0/24   (涵蓋 256 個位址)   ← 較籠統
  192.168.1.1/32   (只涵蓋 1 個位址)   ← 最具體，贏！→ L 路由 → 自己收下
```

> 這就是 L 路由存在的意義：靠 /32 贏過 /24，讓 router 知道「這封是寄給我的」。

## 指令與輸出

R1 的三個介面設定（示範拓樸：R1 連 LAN 192.168.1.0/24、R2 的 192.168.12.0/24、R3 的 192.168.13.0/24）：

```
R1(config)# interface g0/0
R1(config-if)# ip address 192.168.13.1 255.255.255.0
R1(config-if)# no shutdown
R1(config-if)# interface g0/1
R1(config-if)# ip address 192.168.12.1 255.255.255.0
R1(config-if)# no shutdown
R1(config-if)# interface g0/2
R1(config-if)# ip address 192.168.1.1 255.255.255.0
R1(config-if)# no shutdown
R1(config-if)# end
```

> 小技巧：在介面設定模式中可以直接輸入 `interface g0/1` 換介面，不必先 `exit`。

```
R1# show ip route
Codes: L - local, C - connected, S - static, R - RIP, M - mobile, B - BGP
       D - EIGRP, EX - EIGRP external, O - OSPF, IA - OSPF inter area
       N1 - OSPF NSSA external type 1, N2 - OSPF NSSA external type 2
       E1 - OSPF external type 1, E2 - OSPF external type 2
       i - IS-IS, su - IS-IS summary, L1 - IS-IS level-1, L2 - IS-IS level-2
       ia - IS-IS inter area, * - candidate default, U - per-user static route
       o - ODR, P - periodic downloaded static route, H - NHRP, l - LISP
       a - application route
       + - replicated route, % - next hop override, p - overrides from PfR

Gateway of last resort is not set

      192.168.1.0/24 is variably subnetted, 2 subnets, 2 masks
C        192.168.1.0/24 is directly connected, GigabitEthernet0/2
L        192.168.1.1/32 is directly connected, GigabitEthernet0/2
      192.168.12.0/24 is variably subnetted, 2 subnets, 2 masks
C        192.168.12.0/24 is directly connected, GigabitEthernet0/1
L        192.168.12.1/32 is directly connected, GigabitEthernet0/1
      192.168.13.0/24 is variably subnetted, 2 subnets, 2 masks
C        192.168.13.0/24 is directly connected, GigabitEthernet0/0
L        192.168.13.1/32 is directly connected, GigabitEthernet0/0
```

重點：

- `Codes:` 是圖例，查代碼用的。
- `... is variably subnetted, 2 subnets, 2 masks` **不是路由**，只是分組標題（意思是這個大網段底下有兩條不同遮罩的路由），先忽略它。
- 三個介面共 6 條路由，一條 static 都沒設。

### 路由選擇練習（用上面的 R1 表）

| 封包目的 IP | 符合的路由 | 結果 |
|---|---|---|
| 192.168.1.1 | `192.168.1.0/24`、`192.168.1.1/32` | 選 /32（L），R1 自己收下 |
| 192.168.13.3 | `192.168.13.0/24` | 從 g0/0 直接送出 |
| 192.168.1.244 | `192.168.1.0/24` | 從 g0/2 直接送出 |
| 192.168.12.1 | `192.168.12.0/24`、`192.168.12.1/32` | 選 /32（L），自己收下 |
| 192.168.4.10 | 無 | **drop** |

## 考試會怎麼考

1. **「介面 IP 在 routing table 以什麼類型出現？」** 答 **Local**（/32）；網路本身是 **Connected**。
2. **陷阱：** 設好 IP 但介面是 `shutdown`（或 line protocol down），C 與 L **不會出現**。
3. **看 routing table 判斷封包去向**：若符合的是 L 路由，答案是「router 自己接收」，不是轉送。
4. **選兩個題：** Switch 對 unknown unicast 會 flood；Router 沒有符合路由就 drop，**永不 flood**。
5. **陷阱：** `is variably subnetted` 那行不是路由，不要把它數進路由條數。

## Exam Keywords

| English term | 中文 | 一句英文定義 |
|---|---|---|
| routing table | 路由表 | A database a router uses to decide where to forward IP packets. |
| connected route (C) | 直連路由 | A route to the network attached to an interface that is configured and enabled. |
| local route (L) | 本機路由 | A /32 route to the exact IP address configured on a router interface. |
| longest prefix match | 最長前綴匹配 | The router chooses the matching route with the longest prefix length (most specific). |
| match | 符合 | A route matches when the packet's destination IP is part of the route's network. |
| next hop | 下一跳 | The next router in the path to the destination. |
| drop | 丟棄 | A router discards a packet when no route matches; it never floods. |
| unknown unicast | 未知單播 | A frame whose destination MAC is not in the MAC address table; a switch floods it. |

## 記憶口訣

**C = 網路（Connected 連一整片），L = 我自己（Local 就在我身上，/32）。**
選路只看一件事：**能符合 + 前綴最長 = 贏家**。

## Check-in

**Q1.** R1 interface g0/1 is configured with `10.1.1.1/24` and is up/up. R1 receives a packet destined to `10.1.1.1`. What does R1 do with it?

A. Forwards it out g0/1　B. Processes it locally (the packet is for the router itself)　C. Drops it　D. Broadcasts it out all interfaces

**Q2.** After you configure an IP address on an interface and enable it, which two route types are automatically added to the routing table? (Choose two.)

A. S　B. C　C. L　D. O

**Q3.** A router receives a packet, and no route in the routing table matches the destination address and no default route exists. What does the router do?

A. Floods the packet out all interfaces except the incoming one　B. Drops the packet　C. Sends the packet to the default gateway of the sender　D. Broadcasts an ARP request for the destination IP address

<!-- AI-ONLY -->
**Q1** 答案：B。中文大意：R1 的 g0/1 是 10.1.1.1/24，收到目的地為 10.1.1.1 的封包會怎麼處理？`10.1.1.1/32` 的 L（local）路由比 `10.1.1.0/24` 的 C 路由更具體（longest prefix match），L 代表「給我自己的」，所以 R1 自己接收（de-encapsulate 後處理內容）。A 是 C 路由的行為，但被更長的前綴蓋過；D 錯，router 不廣播。

**Q2** 答案：B、C。中文大意：設定 IP 並啟用介面後，會自動出現哪兩種路由（選兩個）？Connected（C）與 Local（L）。S 是手動設定的 static，O 是 OSPF，兩者都不會自動出現。

**Q3** 答案：B。中文大意：router 沒有任何符合的路由（也沒有預設路由）時怎麼辦？直接 drop，不會 flood（switch 遇到 unknown unicast 才會 flood）；router 也不會幫忙問 ARP，因為沒有路由就沒有 next hop。若玩家答 flood，先問他是不是把 switch 和 router 搞混，再用「指路員查無此地就丟信」的比喻修正（比喻在此為止）。
<!-- /AI-ONLY -->

## 來源

- Routing table 組成與 Codes 圖例：Cisco IOS IP Routing 設定指南（`show ip route` 說明）— https://www.cisco.com/c/en/us/td/docs/routers/ios/config/17-x/ip-routing/b-ip-routing/m_iri-ip-prot-indep-0.html
- 考綱 3.1（Interpret the components of a routing table）、3.2（forwarding decision：longest prefix match、AD、metric）：https://learningnetwork.cisco.com/s/ccna-exam-topics
- 路由選擇三步（最長前綴 → AD → metric）：Cisco, Understand Administrative Distance — https://www.cisco.com/c/en/us/support/docs/ip/border-gateway-protocol-bgp/15986-admin-distance.html
