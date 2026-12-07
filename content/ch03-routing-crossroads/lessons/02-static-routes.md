---
id: ch03-l02
title: 靜態路由：手動幫 router 指路
days: [11]
videos: [YCv4-_sMvYE, XHxOtIav2k8]
exam: [3.1, 3.3, 3.3.b, 3.3.c]
xp: 10
---

## 故事鉤子

封包城的 R1 已經認得自己的三條街（C 與 L 路由），可是 PC1 想寄信給遠方 PC4 時，R1 一臉茫然：「192.168.4.0？沒聽過，丟掉。」Rooty 把一張紙遞給你：「去，把路指給它。」小交 Switchy 搓搓手：「叮！輪到你手寫路線指南了。」

## 比喻

叮！Connected 路由像「我家附近的巷子」，不用人教也知道。**Static route** 像你親手在地圖上寫：「想去 4 號區？請先走到 R3 那個路口，後面他會接手。」你只負責告訴下一站，不必畫完全程，因為每個路口的指路員（router）會各自指下一步。

> 比喻在此為止：真實的 router 不是「走到路口」，而是把 packet 重新封裝後交給 next hop；而且要走「去程」也要寫「回程」，這點地圖比喻看不出來。

## 正式說明

**Static route（靜態路由）**：管理員手動設定的路由，用來到達**不是直接連接**的遠端網路（remote network）。

### 1. 終端主機怎麼出門？Default gateway

PC 只能直接把封包送給**同網段**的主機；要去別的網段，就丟給 **default gateway**（預設閘道，gateway 是 router 的舊稱）。它本質上就是一條 **0.0.0.0/0** 路由（後面 default route 會細講）。

### 2. 雙向可達（two-way reachability）

要讓 PC1 與 PC4 能通，**路徑上每台 router 都要有去程與回程路由**：

- 去 PC4 的網路 `192.168.4.0/24`
- 回 PC1 的網路 `192.168.1.0/24`

只有去程沒有回程，PC4 的回覆到 R4 時 R4 會 drop，ping 就失敗。

Router **不需要**知道路徑上每一個網段（R1 不需要認識 `192.168.34.0/24`），只需要知道「到 X 網路，把封包交給下一跳」，後面的事由下一跳負責。

### 3. 規劃路由（走 R1 → R3 → R4 這條路）

拓樸（每台 router 的最後一個 octet 等於它的編號，R3 的介面都是 .3）：

```
           192.168.12.0/24          192.168.24.0/24
        ┌────────── R2 ───────────┐
   g0/1 │ g0/0              g0/1  │ g0/0
PC1─g0/2─R1                        R4─g0/2─PC4
 .10     │ g0/0              g0/1  │ g0/1    .10
192.168.1.0/24                          192.168.4.0/24
        └────────── R3 ───────────┘
           192.168.13.0/24          192.168.34.0/24
```

這課走 `PC1 ─ R1 ─ R3 ─ R4 ─ PC4`；上方經 R2 的路徑是備用路線，這課不用。

| Router | 目的網路 | Next hop | 說明 |
|---|---|---|---|
| R1 | 192.168.4.0/24 | 192.168.13.3 | R3 的 g0/0 |
| R3 | 192.168.1.0/24 | 192.168.13.1 | R1 的 g0/0 |
| R3 | 192.168.4.0/24 | 192.168.34.4 | R4 的 g0/1 |
| R4 | 192.168.1.0/24 | 192.168.34.3 | R3 的 g0/1 |

**Next hop 一定要選「自己直連網段上」的鄰居 IP**。R1 認得 192.168.13.0/24（C 路由），所以能拿 192.168.13.3 當下一跳。

### 4. 指令格式

```
ip route <目的網路> <子網路遮罩> <next-hop IP 與/或 exit-interface>
```

> 注意：Cisco 這個指令要寫**遮罩 255.255.255.0**，不能寫 `/24`。

三種寫法：

| 寫法 | 範例 | 俗稱 | 特性 |
|---|---|---|---|
| 只寫 next-hop IP | `ip route 192.168.4.0 255.255.255.0 192.168.13.3` | recursive static route | router 要「遞迴查表」：先用 next-hop 在表裡找出介面。**最常用** |
| 只寫 exit-interface | `ip route 192.168.1.0 255.255.255.0 g0/0` | directly attached static route | 表中顯示 `is directly connected`；乙太網路上靠 proxy ARP（超出 CCNA 範圍），盡量少用 |
| 兩個都寫 | `ip route 192.168.4.0 255.255.255.0 g0/1 192.168.24.4` | fully specified static route | 介面與下一跳都明確 |

> 小提醒：只指定 exit-interface 時，即使目的網路根本不在本機直連，routing table 也會顯示 `is directly connected`。這不代表它是 C 路由，代碼仍是 **S**。

### 4.5 CLI 小技巧：用 `?` 看每個欄位要填什麼

在 global config mode 輸入 `ip route ?`，IOS 會逐欄提示：先是 destination prefix（網路位址），再來是 mask，接著可以填 forwarding router's address（next-hop）或 exit interface，最後還有一個可選的 distance metric（就是 AD，下一課會講）。看到 `<cr>` 代表指令到此可以直接按 Enter。

另一個省事的寫法：在介面設定模式下，可以加 `do` 直接執行 privileged EXEC 指令，例如 `do show ip route`，不必先 `end`。

### 5. Host route（主機路由）

目的是**單一台主機**：遮罩用 255.255.255.255（/32）。

```
ip route 192.168.4.10 255.255.255.255 192.168.13.3
```

因為 /32 最長，它會**勝過**同時符合的 /24 網路路由（最長前綴比對）。

### 6. Default route（預設路由）

目的 `0.0.0.0 0.0.0.0`，見下一課細講。

## 指令與輸出

### R1、R3、R4 各自設定

```
R1(config)# ip route 192.168.4.0 255.255.255.0 192.168.13.3

R3(config)# ip route 192.168.1.0 255.255.255.0 192.168.13.1
R3(config)# ip route 192.168.4.0 255.255.255.0 192.168.34.4

R4(config)# ip route 192.168.1.0 255.255.255.0 192.168.34.3
```

### 看 R1 的路由表（Codes 圖例省略）

```
R1# show ip route
...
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
S     192.168.4.0/24 [1/0] via 192.168.13.3
```

最後一行拆解：

```
S     192.168.4.0/24   [1/0]            via 192.168.13.3
│     │                │ │               └ next hop
│     └ 目的網路/前綴   │ └ metric = 0
└ 代碼 S = static       └ administrative distance = 1
```

方括號 `[AD/metric]`：**static 路由的 AD 固定預設為 1**，metric 為 0。下一課會講 AD 的意義。

### 驗證：從 PC1 ping PC4

```
PC1$ ping -c 5 192.168.4.10
PING 192.168.4.10 (192.168.4.10) 56(84) bytes of data.
64 bytes from 192.168.4.10: icmp_seq=1 ttl=61 time=1.02 ms
...
--- 192.168.4.10 ping statistics ---
5 packets transmitted, 5 received, 0% packet loss, time 4006ms
```

TTL 61 是因為 Linux 預設 64，經過 R1、R3、R4 三台 router 各減 1（64-3=61）。**ping 成功就證明雙向可達。**

### exit-interface 與 fully specified 的顯示（R2 示範）

```
R2(config)# ip route 192.168.1.0 255.255.255.0 g0/0
R2(config)# ip route 192.168.4.0 255.255.255.0 g0/1 192.168.24.4

R2# show ip route static
...
S     192.168.1.0/24 is directly connected, GigabitEthernet0/0
S     192.168.4.0/24 [1/0] via 192.168.24.4, GigabitEthernet0/1
```

## 考試會怎麼考

1. **指令語法**：`ip route 10.0.0.0 255.0.0.0 192.168.1.2` 才對。用 `/24` 寫法、或遮罩寫成 255.255.255.255 的選項是陷阱。
2. **看 routing table 反推指令**：`S ... is directly connected, g0/1` 一定是只指定 exit-interface 的 static route，不是 C 路由（C 路由的代碼是 C，且不能把「網路位址」設在介面上）。
3. **雙向可達**：題目給拓樸，要你補每台 router 要設的路由，去程與回程都要，且 next hop 必須是**直連鄰居**的 IP。
4. **數 static 路由**：要讓某台 router 認識全部網路，需要設「所有**非直連**網路」的條數。（例：R3 直連 2 個網段，全拓樸共 6 個網段，要補 4 條。）
5. **[1/0]** 看到先反應：AD = 1、metric = 0，是 static。

## Exam Keywords

| English term | 中文 | 一句英文定義 |
|---|---|---|
| static route | 靜態路由 | A route manually configured by an administrator. |
| remote network | 遠端網路 | A network that is not directly connected to the router. |
| default gateway | 預設閘道 | The router an end host sends packets to when the destination is outside its local network. |
| two-way reachability | 雙向可達 | Both the forward and the return path have routes, so replies can come back. |
| next-hop | 下一跳 | The IP address of the next router in the path to the destination. |
| exit interface | 出口介面 | The local interface the router sends packets out of. |
| fully specified static route | 完整指定靜態路由 | A static route that specifies both the exit interface and the next-hop IP. |
| host route | 主機路由 | A route with a /32 mask that matches exactly one host. |

## 記憶口訣

**「S 靜態手寫，去回都要寫」**；**ip route 後面三件事：目的、遮罩、下一跳（Next hop 在直連網段）**。

## Check-in

**Q1.** Which command correctly configures a static route to the 172.20.0.0/16 network with next hop 10.1.1.2?

A. `ip route 172.20.0.0/16 10.1.1.2`　B. `ip route 172.20.0.0 255.255.0.0 10.1.1.2`　C. `ip route 10.1.1.2 172.20.0.0 255.255.0.0`　D. `ip route 172.20.0.0 0.0.255.255 10.1.1.2`

**Q2.** PC1 pings PC4 and the ping times out. A packet capture shows the ICMP echo request arrives at PC4, but no echo reply ever reaches PC1. What is the most likely cause?

A. A missing return route to 192.168.1.0/24 on a router in the path　B. The static route toward PC4 has the wrong next hop on R1　C. The interface on PC4 is administratively down　D. PC1 has the wrong default gateway

**Q3.** The routing table contains this entry: `S 10.5.0.0/16 is directly connected, GigabitEthernet0/1`. How was this route created?

A. `ip route 10.5.0.0 255.255.0.0 GigabitEthernet0/1`　B. `ip address 10.5.0.1 255.255.0.0` on GigabitEthernet0/1　C. `ip route 10.5.0.0 255.255.0.0 10.5.0.1`　D. `network 10.5.0.0` under a routing protocol

<!-- AI-ONLY -->
**Q1** 答案：B。中文大意：哪個指令能正確設定「到 172.20.0.0/16、下一跳 10.1.1.2」的 static route？必須用「網路位址 + 點分十進位 subnet mask + next hop」。A 用了 /16 寫法（`ip route` 不接受）；C 順序錯；D 是 wildcard mask，不是 subnet mask。

**Q2** 答案：A。中文大意：PC1 ping PC4 逾時，但抓封包發現 echo request 已到達 PC4、echo reply 沒回到 PC1，最可能原因？去程能到 PC4，代表去程路由都齊全；問題在回程：路徑上某台 router 缺少去 192.168.1.0/24 的路由，reply 被 drop。B、C 都會讓 request 到不了 PC4；D 一樣讓 request 出不去。引導：問玩家「request 到了 PC4，這說明去程還是回程有問題？」
（事實修正：原題寫「PC1 能 ping 到 PC4，但 PC4 ping 不到 PC1」，兩者互相矛盾，因為 ping 成功本身就需要 reply 回得來，已改寫為現在的情境。）

**Q3** 答案：A。中文大意：路由表出現 `S 10.5.0.0/16 is directly connected, GigabitEthernet0/1`，這條怎麼來的？只指定 exit interface 的 static route（directly attached static route）。代碼是 S 而不是 C；即使顯示 directly connected，也不是 connected 路由。B 會產生 C 與 L 路由；C 會顯示 `via 10.5.0.1`；D 的代碼不是 S。
<!-- /AI-ONLY -->

## 來源

- `ip route` 語法與 static route AD 預設值 1：Cisco IP Routing Configuration Guide — https://www.cisco.com/c/en/us/td/docs/routers/ios/config/17-x/ip-routing/b-ip-routing/m_iri-ip-prot-indep-0.html
- 考綱 3.3（Configure and verify IPv4 and IPv6 static routing：default route、network route、host route、floating static）：https://learningnetwork.cisco.com/s/ccna-exam-topics
