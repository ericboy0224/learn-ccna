---
id: ch07-l02
title: Metric、AD 與浮動靜態路由
days: [24]
videos: [xSTgb8JLkvs, KuKC0G3LZc8]
exam: [3.1, 3.2, 3.3]
xp: 10
---

# Metric、AD 與浮動靜態路由

## 故事鉤子

R1 同時從 OSPF 和一條手寫靜態路由學到去 10.0.2.0/24 的路。Rooty 指著 `show ip route`：「哪條會進路由表？別猜，講理由。」你要先搞懂：路由器怎麼在一堆候選路由裡挑出唯一的贏家。

## 比喻

叮！Switchy 說，選路像「選舉」，有三輪：

1. **Longest prefix match（最長前綴比對）**：先看誰的地址「寫得最具體」。送信到「忠孝東路 100 號 5 樓」，有「5 樓」這條就不會走「忠孝東路」那條。
2. **AD（Administrative Distance，管理距離）**：同一個目的地、不同協定報價，先比「這個消息來源可不可信」。AD 越小越可信，像是「市長說的」勝過「路人說的」。
3. **Metric（度量值）**：同一個協定內才比，越小越好。

> **比喻在此為止：** 現實選舉是一次投票決定；路由器是「先比前綴長度、同一目的地才比 AD、同協定才比 metric」的固定流程。AD 也不是「誰比較有權威」，只是 Cisco 對各來源可信度的預設排序（其他廠商可能不同）。

## 正式說明

### 路由表怎麼看

```
O    192.168.4.0/24 [110/3] via 10.0.12.2, 00:05:12, GigabitEthernet0/0
 │         │           │  │      │          │             └ 出口介面
 │         │           │  │      │          └ 路由存在多久
 │         │           │  │      └ next hop（下一跳）
 │         │           │  └ metric
 │         │           └ AD
 │         └ prefix / mask
 └ 路由來源碼 (routing protocol code)
```

常見代碼：`C` connected、`L` local、`S` static、`R` RIP、`D` EIGRP、`O` OSPF、`S*` 靜態預設路由（candidate default）。

### 三輪選舉的規則

- **輪一：最長前綴**。目的地 `10.20.0.14` 同時符合 /22、/24、/26、/28 四條路由，一定選 **/28**，不管來源是誰、AD 多少。因為前綴長度不同＝不同的目的地，AD 和 metric 根本不會拿來比。
- **輪二：AD**。同一目的地（相同網段 + 相同前綴長度）由不同協定學到，AD 小的贏，輸的不會進路由表。
- **輪三：Metric**。同協定、同目的地，metric 小的贏。

### AD 速記表（Cisco 預設，一定要背）

| 來源 | AD |
|---|---|
| Connected | 0 |
| Static | 1 |
| eBGP | 20 |
| EIGRP（內部） | 90 |
| IGRP（已淘汰） | 100 |
| OSPF | 110 |
| IS-IS | 115 |
| RIP | 120 |
| EIGRP external | 170 |
| iBGP | 200 |
| 不可用 | 255 |

### 各協定的 metric 是什麼

| 協定 | metric |
|---|---|
| RIP | hop count（經過幾台路由器，不管速度） |
| EIGRP | 預設用頻寬 + 延遲（只取路徑上最慢頻寬，延遲全部加總） |
| OSPF | cost，由頻寬算出，路徑上每條鏈路的 cost 加總 |
| IS-IS | cost，預設每條鏈路都是 10（效果像 hop count） |

### ECMP

同一協定學到「**相同目的地 + 相同 metric**」的多條路徑，全部放進路由表，流量分攤，叫 **ECMP（Equal Cost MultiPath）**。靜態路由也能 ECMP（兩條 AD 同為 1 的 `ip route`，metric 顯示 0）。

### 浮動靜態路由（Floating Static Route）

普通靜態路由 AD = 1，比任何動態協定都贏。如果我們想要「動態路由當主、靜態當備援」，就把靜態路由的 AD 調到**比該協定的 AD 大**，路由表裡看不到它（像浮在水面下），主路由消失時它才浮上來。

```
ip route <網段> <遮罩> <next-hop> <distance>
```

這個最後的 `distance` 是 **AD**，不是 metric（help 裡寫 `distance metric` 容易誤會）。

## 指令與輸出

R1 有 OSPF 學到的主路徑，並設了一條經由 ISP A 的備援浮動靜態路由（AD 111，比 OSPF 的 110 大 1）：

```
R1(config)# ip route 10.0.2.0 255.255.255.0 203.0.113.1 111
R1(config)# do show ip route
...
O        10.0.2.0/24 [110/2] via 10.0.0.2, 00:01:10, GigabitEthernet0/2/0
```

靜態那條沒出現，因為 OSPF 的 AD（110）< 111。把主要鏈路 `shutdown` 之後：

```
R1# show ip route 10.0.2.0
Routing entry for 10.0.2.0/24
  Known via "static", distance 111, metric 0
  Routing Descriptor Blocks:
  * 203.0.113.1
      Route metric is 0, traffic share count is 1
```

驗證路徑用 traceroute（Windows 是 `tracert`）：

```
R1# traceroute 10.0.2.1
```

每一個 Layer 3 hop 會回報一次，可以看出流量是否改走備援路徑。

> 浮動靜態路由還沒生效時不在路由表裡，要確認有沒有設，用 `show running-config | include ip route` 查。

## 考試會怎麼考

1. **AD 背誦題**：「EIGRP 與 OSPF 同時學到同一網段，哪條進路由表？」EIGRP（90 < 110）。
2. **最長前綴 vs AD**：不同前綴長度的路由，一律最長前綴，不管 AD。這題型專門陷害背 AD 的人。
3. **浮動靜態的 AD 要「大於」主路由的 AD**：用 OSPF 當主的話，靜態 AD 至少 111。設 `ip route ... 90` 還是會把 OSPF 路由擠掉。
4. **AD 與 metric 比的是不同階段**：不同協定 → 比 AD；同協定 → 比 metric。metric 不能跨協定比（OSPF 30 vs EIGRP 33280 沒意義）。
5. **ECMP 條件**：同協定、同目的地、同 metric。metric 不同不會分攤。

## Exam Keywords

| English term | 中文 | One-line definition (exam wording) |
|---|---|---|
| administrative distance (AD) | 管理距離 | A value that rates the trustworthiness of a route source; lower is preferred. |
| metric | 度量值 | A value a routing protocol uses to choose the best route among routes learned by that same protocol. |
| longest prefix match | 最長前綴匹配 | The router uses the most specific route that matches the destination address. |
| floating static route | 浮動靜態路由 | A static route with an AD higher than the primary route so it is used only as a backup. |
| ECMP | 等價多路徑 | Equal Cost MultiPath: routes with the same destination and metric are installed together and traffic is load-balanced. |
| gateway of last resort | 最後手段閘道 | The next hop of the default route 0.0.0.0/0. |

## 記憶口訣

- 選路三輪：**「長、信、小」**：先**長**前綴，再比**信**賴度（AD），最後比 metric **小**。
- AD 排行（小到大）：**0-1-20-90-110-115-120**，依序是直連、靜態、eBGP、EIGRP、OSPF、IS-IS、RIP。可以唸成「零一、二十、九十，一百一、一一五、一二零」。

## Check-in

**Q1.** Router R1 learns the exact same prefix `172.16.0.0/16` from both RIP (metric `2`) and OSPF (metric `50`). Which route is installed in the routing table, and why?
- A. RIP, because metric `2` is lower than metric `50`
- B. OSPF, because OSPF's Administrative Distance (`110`) is lower than RIP's (`120`)
- C. Both routes are installed via ECMP
- D. Neither route is installed until a static route is configured

**Q2.** A router's routing table contains `O 10.1.0.0/16` (AD 110) and `R 10.1.1.0/24` (AD 120). Which route does the router select for a packet destined to `10.1.1.9`?
- A. `O 10.1.0.0/16`, because OSPF has a lower AD than RIP
- B. `R 10.1.1.0/24`, because `/24` is a more specific longest prefix match than `/16`
- C. The router load-balances between both routes
- D. The router drops the packet due to conflicting protocols

**Q3.** The primary route to `192.168.50.0/24` is learned via internal **EIGRP** (AD `90`). What is the lowest Administrative Distance you can assign to a floating static backup route so it does not replace EIGRP during normal operation?
- A. `1`
- B. `89`
- C. `90`
- D. `91`

<!-- AI-ONLY -->
**Q1 答案：B。**
中文大意：R1 同時從 RIP（metric 2）與 OSPF（metric 50）學到同一個 `172.16.0.0/16`，哪條進路由表？為何？
解析：不同路由協定學到完全相同前綴時，**先比 AD、不跨協定比 metric**；OSPF AD `110` < RIP AD `120`，所以 OSPF 進路由表。

**Q2 答案：B。**
中文大意：路由表有 OSPF 的 `10.1.0.0/16` 與 RIP 的 `10.1.1.0/24`，目的 IP `10.1.1.9` 會走哪條？
解析：**最長前綴比對（Longest Prefix Match）永遠最優先**！`/24` 比 `/16` 更具體，因此走 RIP 的 `10.1.1.0/24`，完全不比 AD。

**Q3 答案：D。**
中文大意：主路由來自內部 EIGRP（AD 90），浮動靜態備援路由最小可設哪個 AD？
解析：浮動靜態路由的 AD 必須**嚴格大於**主路由的 AD（`> 90`），因此最小為 **`91`**。

**答錯引導：** Q2 若選 A，複習選路口訣「長、信、小」——第一輪永遠先比最長前綴！
<!-- /AI-ONLY -->

## 來源

- Cisco Support — What Is Administrative Distance?（Cisco 預設 AD 表：Connected 0、Static 1、eBGP 20、EIGRP 90、OSPF 110、IS-IS 115、RIP 120、External EIGRP 170、iBGP 200）：https://www.cisco.com/c/en/us/support/docs/ip/border-gateway-protocol-bgp/15986-admin-distance.html
- Cisco Support — Route Selection in Cisco Routers（Longest Prefix Match → AD → Metric）：https://www.cisco.com/c/en/us/support/docs/ip/enhanced-interior-gateway-routing-protocol-eigrp/8651-21.html
- Cisco CCNA 200-301 v1.1 Exam Topics（Exam 3.1, 3.2, 3.3）：https://learningnetwork.cisco.com/s/ccna-exam-topics
