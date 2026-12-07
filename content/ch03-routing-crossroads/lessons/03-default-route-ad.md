---
id: ch03-l03
title: 預設路由、Gateway of last resort 與 AD 的初次登場
days: [11]
videos: [YCv4-_sMvYE]
exam: [3.1, 3.2, 3.2.a, 3.2.b, 3.2.c, 3.3, 3.3.a]
xp: 10
---

## 故事鉤子

R1 手上的路線指南越寫越厚：10 號區、172.16 區……可是網際網路有幾十萬個網段，總不能全抄。Rooty 啪地闔上本子：「剩下的，通通丟給 ISP（Internet Service Provider，網際網路服務供應商）。」Switchy 興奮跳起來：「叮！那就是傳說中的『其他請洽服務台』路由！」

## 比喻

叮！**Default route（預設路由）** 就是大賣場的「其他商品請洽服務台」。你想買洗髮精？去 B 區（具體路由）。想買一把會唱歌的獨角獸？沒有具體走道符合，那就一律走服務台（0.0.0.0/0）。**服務台是最不具體的選擇，但保證有人接手，不會讓你空手而返（drop）。**

至於 **AD（Administrative Distance，管理距離）**，就是「消息來源的信用分數」：同一個目的地如果有兩個人告訴你不同的走法，你信誰？數字越小越可信。

> 比喻在此為止：服務台是「最後選擇」這點沒錯，但真實的 default route 是一條實際寫在 routing table 的路由（0.0.0.0/0），也一樣會遵守最長前綴比對；AD 則只是 Cisco 路由器本地的一個數值，不會被傳給鄰居。

## 正式說明

### Default route

- 目的 `0.0.0.0/0`：`/0` 表示 32 個位元全都不固定，涵蓋全部 2^32（約 43 億）個 IPv4 位址，是**前綴最短、最不具體**的路由。
- 只有在**沒有任何更具體路由符合**時才被用到（最長前綴比對仍然適用）。
- 常見用途：通往 Internet。內部網路用具體路由，其他一律丟給 ISP。
- 設定與一般 static 相同，只是網路與遮罩都寫 0.0.0.0：

```
ip route 0.0.0.0 0.0.0.0 <next-hop 或 exit-interface>
```

- **Gateway of last resort（最後手段閘道）**：routing table 上標示預設路由的位置；沒有設就顯示 `not set`。預設路由的代碼會多一個 `*`（candidate default，候選預設路由），例如 `S*`。

### Metric 與 AD：兩個容易搞混的數字

`[110/20]` 這種方括號：**左邊是 AD，右邊是 metric**。

| 名詞 | 比的是什麼 | 誰決定 |
|---|---|---|
| **AD** | 「**不同來源**」（路由協定 / static / connected）誰比較可信 | Cisco 預設值，數字小者勝 |
| **Metric（度量）** | 「**同一種協定內**」哪條路比較便宜（例如 OSPF 用 cost） | 各協定自己的算法，數字小者勝 |

預設 AD 值（CCNA 要背）：

| 路由來源 | AD |
|---|---|
| Connected | **0** |
| Static | **1** |
| eBGP | 20 |
| EIGRP（內部） | **90** |
| OSPF | **110** |
| IS-IS | 115 |
| RIP | **120** |
| EIGRP（外部） | 170 |
| iBGP | 200 |

### 路由器怎麼決定走哪條？三步驟，順序不能亂

1. **最長前綴比對（Longest Prefix Match）**：先看誰最具體。
2. 如果「前綴長度相同」但來自不同來源：比 **AD**，小者勝。
3. 如果 AD 也相同（同一種協定）：比 **metric**，小者勝。metric 也一樣就都放進路由表，**負載平衡（load balancing）**。

> AD 不是萬能的！**AD 只在「前綴一模一樣」時才出場。** 前綴不同時，永遠是最長前綴先贏。

### Floating static route（浮動靜態路由）預告

在 static 指令尾端加一個數字，就是把這條 static 的 AD 改掉：

```
ip route 192.168.4.0 255.255.255.0 192.168.12.2 200
```

這條 static 的 AD 是 200，比 OSPF 的 110 大，所以只要 OSPF 學得到同一個網路，這條 static 就不會進 routing table（平常「潛水」）；OSPF 的路由消失時，它才「浮上來」當備援。注意：static 的 AD 必須設得比動態協定高才有這個效果。這招在第 7 章會正式練習，這裡只要知道「指令尾端那個數字是 AD」。

> AD 255 代表「完全不可信」，這種來源的路由不會被裝進 routing table（Cisco 文件：AD 255 表示該來源不可信，路由不會被安裝）。

## 指令與輸出

R1 有三個方向：g0/0 通往 R2、g0/1 通往 R3、g0/2 通往 ISP（203.0.113.2）。

```
R1(config)# ip route 10.0.0.0 255.0.0.0 192.168.12.2
R1(config)# ip route 172.16.0.0 255.255.0.0 192.168.13.3
R1(config)# ip route 0.0.0.0 0.0.0.0 203.0.113.2
R1(config)# end
```

設定前先看一次，會看到 `Gateway of last resort is not set`。設定後：

```
R1# show ip route
...
Gateway of last resort is 203.0.113.2 to network 0.0.0.0

S*    0.0.0.0/0 [1/0] via 203.0.113.2
S     10.0.0.0/8 [1/0] via 192.168.12.2
S     172.16.0.0/16 [1/0] via 192.168.13.3
      192.168.12.0/24 is variably subnetted, 2 subnets, 2 masks
C        192.168.12.0/24 is directly connected, GigabitEthernet0/0
L        192.168.12.1/32 is directly connected, GigabitEthernet0/0
      192.168.13.0/24 is variably subnetted, 2 subnets, 2 masks
C        192.168.13.0/24 is directly connected, GigabitEthernet0/1
L        192.168.13.1/32 is directly connected, GigabitEthernet0/1
      203.0.113.0/24 is variably subnetted, 2 subnets, 2 masks
C        203.0.113.0/24 is directly connected, GigabitEthernet0/2
L        203.0.113.1/32 is directly connected, GigabitEthernet0/2
```

R1 對不同目的地的選路結果（已用腳本驗算）：

| 目的 IP | 符合的路由 | 結果 |
|---|---|---|
| 10.5.5.5 | `10.0.0.0/8`、`0.0.0.0/0` | /8 勝，交給 R2 |
| 172.16.9.9 | `172.16.0.0/16`、`0.0.0.0/0` | /16 勝，交給 R3 |
| 8.8.8.8 | 只有 `0.0.0.0/0` | 走預設路由，用 g0/2 送給 203.0.113.2 |
| 172.17.0.1 | 只有 `0.0.0.0/0` | **不是** 172.16/16 的範圍，走預設路由 |

怎麼知道 8.8.8.8 從 g0/2 出去？預設路由只寫了 next hop 203.0.113.2，R1 再查「203.0.113.2 在哪個網段」，找到 `203.0.113.0/24` 的 C 路由 → g0/2。這就是**遞迴查表（recursive lookup）**。

## 考試會怎麼考

1. **設定預設路由的正確指令**：`ip route 0.0.0.0 0.0.0.0 <next hop>`。遮罩寫成 255.255.255.255、或用 `/0` 都是錯的。
2. **判讀 `[AD/metric]`**：`[1/0]` = static；`[110/2]` = OSPF；`[120/1]` = RIP；`[90/…]` = EIGRP。
3. **經典陷阱**：static `192.168.0.0/16`（AD 1）與 OSPF `192.168.4.0/24`（AD 110）同時符合 192.168.4.10 → 走 **OSPF /24**，因為前綴比 AD 優先。
4. **AD 比的是不同來源，metric 比的是同協定。** 題目問「OSPF 與 RIP 都學到同一網路，哪個進表？」→ 看 AD（OSPF 110 < RIP 120），不能比 metric（單位不同）。
5. `Gateway of last resort is not set` 代表沒有預設路由；`S*` 代表 static 預設路由。

## Exam Keywords

| English term | 中文 | 一句英文定義 |
|---|---|---|
| default route | 預設路由 | A route to 0.0.0.0/0 that matches every destination; used when no more specific route matches. |
| gateway of last resort | 最後手段閘道 | The router's default route target shown at the top of the routing table. |
| candidate default (*) | 候選預設路由 | The asterisk marking a route that is a candidate to be the default route. |
| administrative distance (AD) | 管理距離 | A value that ranks the trustworthiness of different route sources; lower is preferred. |
| metric | 度量值 | A value a routing protocol uses to rank routes learned by the same protocol; lower is better. |
| floating static route | 浮動靜態路由 | A static route with a higher AD than the dynamic route, so it is used only as a backup. |
| equal-cost load balancing | 等價負載平衡 | Installing multiple routes with the same prefix, AD and metric and sharing traffic across them. |

## 記憶口訣

**選路三步：先比長、再比信、最後比便宜**（Prefix → AD → Metric）。
AD 排行：**0 連、1 靜、90 E、110 O、120 R**（連線 Connected、靜態 Static、EIGRP、OSPF、RIP）。

## Check-in

**Q1.** R1 has these routes: `S* 0.0.0.0/0 via 203.0.113.2` and `S 10.0.0.0/8 via 192.168.12.2`. R1 receives a packet destined to `10.9.9.9`. Which next hop does R1 use?

A. 203.0.113.2　B. 192.168.12.2　C. Both (load balancing)　D. None; the packet is dropped

**Q2.** R1 learns the same network `192.168.4.0/24` from a static route (`[1/0]`) and from OSPF (`[110/2]`). Which route is installed in the routing table?

A. The OSPF route, because its metric is lower　B. The static route, because its administrative distance is lower　C. Both routes　D. Neither route

**Q3.** The routing table has `192.168.4.0/25` learned from OSPF (AD 110) and `192.168.4.0/24` configured as a static route (AD 1). Which route does R1 use to forward a packet destined to `192.168.4.10`?

A. The static /24 route, because AD 1 is lower than 110　B. The OSPF /25 route, because it is the longest prefix match　C. Both routes (load balancing)　D. The default route

<!-- AI-ONLY -->
**Q1** 答案：B。中文大意：路由表有預設路由與 10.0.0.0/8，目的地 10.9.9.9 走哪條？兩條都符合，但 /8 比 /0 更具體（longest prefix match），所以交給 192.168.12.2。預設路由只在沒有更具體路由時才用。

**Q2** 答案：B。中文大意：同一個 192.168.4.0/24 同時從 static 與 OSPF 學到，哪條進表？前綴相同（都是 /24），比 administrative distance（AD）：1 < 110，static 進表。OSPF 的路由待命，static 消失才會進表。A 錯在 metric 只在同一來源（同 AD）時才比，不同來源的 metric 不可比。

**Q3** 答案：B。中文大意：/25 OSPF 與 /24 static 並存，目的地 192.168.4.10 走哪條？192.168.4.10 落在 192.168.4.0–127 內，符合 /25，/25 比 /24 更具體，AD 不能推翻前綴優先。（192.168.4.200 才會走 static /24。）若玩家選 A，請他回想三步驟順序：先 prefix length，再 AD，最後 metric。
<!-- /AI-ONLY -->

## 來源

- 逐字稿：`YCv4-_sMvYE`（default route、Gateway of last resort、S*）、`xSTgb8JLkvs`（AD 數值表、floating static、AD 255）。
- AD 值與「255 不安裝」：Cisco, Understand Administrative Distance — https://www.cisco.com/c/en/us/support/docs/ip/border-gateway-protocol-bgp/15986-admin-distance.html
- 補充查證（AD 預設值表：connected 0、static 1、eBGP 20、EIGRP 90、OSPF 110、IS-IS 115、RIP 120、EIGRP external 170、iBGP 200）：Cisco, *IP Routing Configuration Guide, Cisco IOS XE 17.x – Configuring IP Routing Protocol-Independent Features* https://www.cisco.com/c/en/us/td/docs/routers/ios/config/17-x/ip-routing/b-ip-routing/m_iri-ip-prot-indep-0.html
