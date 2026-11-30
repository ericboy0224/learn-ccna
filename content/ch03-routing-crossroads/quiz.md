# 第 3 章 · 路由十字路口測驗

> Dot 博士：「本測驗共 15 題。單選題選一個最佳答案；標明 "Choose two." 的題目必須全對才算對。通過標準 12 題（80%）。計時不重要，正確才重要。」

---

### Q1 [connected-local] [難度 1]
The IP address that is configured on a router interface appears in the routing table as which type of route?

A. Connected
B. Static
C. Local
D. Default

<!-- AI-ONLY -->
答案：C
解析：設定 IP 並 `no shutdown` 後會自動產生兩條路由：C（Connected，指向整個網路）與 L（Local，指向介面自己的那一個 IP，/32）。介面「自己的 IP」對應的是 Local。A 是整個網路；B 要手動設；D 是 0.0.0.0/0。
中文大意：路由器介面上設定的 IP 位址，在 routing table 裡會以哪一種路由出現？
<!-- /AI-ONLY -->

---

### Q2 [connected-local] [難度 1]
Examine the routing table of R1.

```
R1# show ip route
...
Gateway of last resort is not set

      172.16.5.0/24 is variably subnetted, 2 subnets, 2 masks
C        172.16.5.0/24 is directly connected, GigabitEthernet0/2
L        172.16.5.25/32 is directly connected, GigabitEthernet0/2
      192.168.12.0/24 is variably subnetted, 2 subnets, 2 masks
C        192.168.12.0/24 is directly connected, GigabitEthernet0/0
L        192.168.12.1/32 is directly connected, GigabitEthernet0/0
```

R1 receives a packet with the destination IP address 172.16.5.25. What does R1 do with the packet?

A. It forwards the packet out of GigabitEthernet0/2.
B. It receives the packet for itself.
C. It drops the packet.
D. It floods the packet out of all interfaces.

<!-- AI-ONLY -->
答案：B
解析：172.16.5.25 同時符合 172.16.5.0/24（C）與 172.16.5.25/32（L），/32 前綴最長，選 L 路由 → router 自己接收（de-encapsulate 後處理內容）。A 是被更短前綴的 C 路由帶偏；C 只在「完全沒有符合路由」時才會發生；D router 永遠不 flood。
中文大意：R1 收到目的地是 172.16.5.25 的封包，會怎麼處理？
<!-- /AI-ONLY -->

---

### Q3 [router-vs-switch] [難度 1]
Which two statements about the behavior of routers and switches are true? (Choose two.)

A. A switch floods a frame whose destination MAC address is not in the MAC address table.
B. A router floods a packet when no route matches the destination IP address.
C. A router drops a packet when no route matches the destination IP address.
D. A switch uses the longest prefix match to choose an output port.
E. A router looks for an exact match of the destination MAC address in its routing table.

<!-- AI-ONLY -->
答案：A、C
解析：switch 對 unknown unicast 會 flood（A 對）；router 沒有符合的路由就 drop，永遠不 flood（C 對、B 錯）。longest prefix match 是 router 用 IP 路由表時的規則，switch 比對的是 MAC 的「完全相同」（D 錯）；router 的 routing table 存的是網路前綴，不是 MAC（E 錯）。
中文大意：關於 router 與 switch 行為，哪兩個敘述正確？（選兩個）
<!-- /AI-ONLY -->

---

### Q4 [connected-local] [難度 1]
Which two types of routes are automatically added to the routing table when an IP address is configured on an interface and the interface is enabled? (Choose two.)

A. Connected
B. Static
C. Local
D. Default
E. OSPF

<!-- AI-ONLY -->
答案：A、C
解析：介面設好 IP 且 `no shutdown`（介面 up/up）後，自動出現 C 與 L。Static、Default 必須手動設；OSPF 要啟用路由協定才有。若介面是 shutdown，兩條都不會出現。
中文大意：在介面上設好 IP 並啟用後，哪兩種路由會自動加入 routing table？（選兩個）
<!-- /AI-ONLY -->

---

### Q5 [longest-prefix-match] [難度 2]
Examine the routing table of R1.

```
R1# show ip route static
...
      10.0.0.0/8 is variably subnetted, 3 subnets, 3 masks
S        10.0.0.0/8 [1/0] via 192.168.12.2
S        10.1.0.0/16 [1/0] via 192.168.13.3
S        10.1.1.0/24 [1/0] via 192.168.14.4
```

R1 receives a packet destined for 10.1.1.9. How many routes match the destination, and which route is used?

A. Two routes match; 10.1.0.0/16 is used.
B. Three routes match; 10.0.0.0/8 is used.
C. Three routes match; 10.1.1.0/24 is used.
D. One route matches; 10.1.1.0/24 is used.

<!-- AI-ONLY -->
答案：C
解析：10.1.1.9 落在 /8、/16、/24 三條路由的範圍內（共 3 條符合），前綴最長（最具體）的是 10.1.1.0/24，所以選它，下一跳 192.168.14.4。這裡 AD 與 metric 完全不用比，因為前綴不同時永遠先看前綴長度。已用腳本驗算。
中文大意：R1 收到目的地 10.1.1.9 的封包，有幾條路由符合？用哪一條？
<!-- /AI-ONLY -->

---

### Q6 [default-route] [難度 1]
Which command configures a default route on a Cisco router?

A. `ip route 0.0.0.0/0 10.1.1.1`
B. `ip route 0.0.0.0 255.255.255.255 10.1.1.1`
C. `ip route 0.0.0.0 0.0.0.0 10.1.1.1`
D. `ip route 255.255.255.255 0.0.0.0 10.1.1.1`

<!-- AI-ONLY -->
答案：C
解析：`ip route` 必須用點分十進位 subnet mask，不能寫 `/0`（A 錯）；default route 的網路與遮罩都是 0.0.0.0（/0，所有位元都不固定）。B 的遮罩 255.255.255.255 是 /32 host route；D 的順序與值都不對。
中文大意：哪個指令在 Cisco router 上設定預設路由？
<!-- /AI-ONLY -->

---

### Q7 [recursive-lookup] [難度 2]
Examine the routing table of R1.

```
R1# show ip route
...
Gateway of last resort is 198.51.100.2 to network 0.0.0.0

S*    0.0.0.0/0 [1/0] via 198.51.100.2
S     10.0.0.0/8 [1/0] via 192.168.12.2
      192.168.12.0/24 is variably subnetted, 2 subnets, 2 masks
C        192.168.12.0/24 is directly connected, GigabitEthernet0/0
L        192.168.12.1/32 is directly connected, GigabitEthernet0/0
      198.51.100.0/24 is variably subnetted, 2 subnets, 2 masks
C        198.51.100.0/24 is directly connected, GigabitEthernet0/3
L        198.51.100.1/32 is directly connected, GigabitEthernet0/3
```

Which interface does R1 use to forward a packet destined for 8.8.8.8?

A. GigabitEthernet0/0
B. GigabitEthernet0/1
C. GigabitEthernet0/2
D. GigabitEthernet0/3

<!-- AI-ONLY -->
答案：D
解析：8.8.8.8 只符合 0.0.0.0/0。這條路由只寫了 next hop 198.51.100.2，R1 再用它查表：198.51.100.2 落在 198.51.100.0/24 的 C 路由，該路由出口是 Gi0/3（遞迴查表 recursive lookup）。Gi0/0 是通往 10.0.0.0/8 的路徑，與 8.8.8.8 無關。
中文大意：R1 轉送目的地 8.8.8.8 的封包時，會用哪個介面？
<!-- /AI-ONLY -->

---

### Q8 [static-route-syntax] [難度 2]
Examine the following entry in the routing table of R1.

```
S     172.30.0.0/16 is directly connected, GigabitEthernet0/1
```

Which command configured this route?

A. `ip address 172.30.0.0 255.255.0.0` under interface GigabitEthernet0/1
B. `ip route 172.30.0.0 255.255.0.0 GigabitEthernet0/1`
C. `ip route 172.30.0.0 255.255.0.0 172.30.0.1`
D. `ip route 172.30.0.0 255.255.0.0 GigabitEthernet0/1 255.255.255.255`

<!-- AI-ONLY -->
答案：B
解析：只指定 exit-interface 的 static route 在表中顯示為 `is directly connected`，但代碼仍是 S，不是 C。A 錯：C 路由的代碼是 C，且網路位址（172.30.0.0）不能設在介面上；C 只指定 next hop，會顯示 `via 172.30.0.1`；D 語法無效。
中文大意：routing table 這一行 static route 是用哪個指令設的？
<!-- /AI-ONLY -->

---

### Q9 [static-route-planning] [難度 2]
Examine the topology. Each link and each LAN uses a different /24 network. The LANs are attached to R1 and R4.

```
[LAN1]──R1──────R2──────R3──────R4──[LAN4]
```

Networks: LAN1, R1–R2, R2–R3, R3–R4, LAN4 (five in total). How many static routes must be configured on R2 for it to reach all destination networks?

A. 1
B. 2
C. 3
D. 5

<!-- AI-ONLY -->
答案：C
解析：R2 直連 R1–R2 與 R2–R3 兩個網路（有 C 路由），其餘 LAN1、R3–R4、LAN4 三個網路都不是直連，需要 3 條 static route。（要完整雙向可達，R1、R3、R4 也要各自補路由，但題目只問 R2。）已用腳本確認 5 − 2 = 3。
中文大意：R2 要認識全部目的網路，需要設幾條 static route？
<!-- /AI-ONLY -->

---

### Q10 [longest-prefix-match] [難度 3]
R1 has the following two routes installed:

```
S     192.168.4.0/24 [1/0] via 192.168.12.2
O     192.168.4.0/25 [110/2] via 192.168.13.3, 00:01:10, GigabitEthernet0/1
```

R1 receives a packet destined for 192.168.4.10. Which route does R1 use?

A. The static route, because its administrative distance is lower.
B. The OSPF route, because its prefix length is longer.
C. The static route, because its metric is lower.
D. Both routes, because the router load-balances.

<!-- AI-ONLY -->
答案：B
解析：選路順序是 longest prefix match → AD → metric。192.168.4.10 落在 192.168.4.0/25（0–127）內，兩條路由都符合，/25 比 /24 更具體，所以走 OSPF 的 /25；AD 只在前綴完全相同時才比。若目的地是 192.168.4.200（不在 /25 內）才會走 static /24。D 錯：負載平衡需要「前綴、AD、metric 都相同」。
中文大意：兩條路由前綴不同（static /24、OSPF /25），封包該走哪條？
<!-- /AI-ONLY -->

---

### Q11 [administrative-distance] [難度 2]
R1 learns the network 172.16.5.0/24 from three sources: RIP (metric 1), OSPF (cost 20) and EIGRP (internal, metric 3072). Which route is installed in the routing table?

A. The RIP route, because it has the lowest metric.
B. The OSPF route, because it has the lowest cost per hop.
C. The EIGRP route, because it has the lowest administrative distance.
D. All three routes, because they have the same prefix length.

<!-- AI-ONLY -->
答案：C
解析：前綴相同（都是 /24）→ 比 AD：EIGRP 90 < OSPF 110 < RIP 120，EIGRP 勝。metric 的單位在不同協定間沒有可比性，只在同一協定內部比。D 錯：只有 AD 與 metric 都相同才會多條並存。
中文大意：同一個網路由三種協定學到，哪一條進 routing table？
<!-- /AI-ONLY -->

---

### Q12 [default-route] [難度 2]
Which two statements about this routing table entry are true? (Choose two.)

```
S*    0.0.0.0/0 [1/0] via 203.0.113.2
```

A. The administrative distance is 1.
B. The metric is 1.
C. It is a connected route.
D. The asterisk indicates a candidate default route.
E. The router uses it before any more specific route.

<!-- AI-ONLY -->
答案：A、D
解析：`[AD/metric]` = `[1/0]`，AD = 1（static 預設值），metric = 0（B 錯）。代碼 S = static，不是 C（C 錯）；`*` 代表 candidate default（D 對）。default route 前綴最短（/0），只在沒有更具體路由符合時才使用（E 錯）。
中文大意：關於這條預設路由，哪兩個敘述正確？（選兩個）
<!-- /AI-ONLY -->

---

### Q13 [life-of-a-packet] [難度 2]
PC1 (192.168.1.10) sends a packet to PC4 (192.168.4.10) through R1, R2 and R4. The MAC addresses are abbreviated.

```
PC1 (1111) ─ SW1 ─ (AAAA) R1 (BBBB) ─ (CCCC) R2 (DDDD) ─ (EEEE) R4 (FFFE) ─ SW4 ─ PC4 (4444)
```

What are the source MAC address and the destination IP address of the packet on the link between R2 and R4?

A. Source MAC DDDD; destination IP 192.168.4.10
B. Source MAC CCCC; destination IP 192.168.24.4
C. Source MAC DDDD; destination IP 192.168.24.4
D. Source MAC EEEE; destination IP 192.168.4.10

<!-- AI-ONLY -->
答案：A
解析：R2 重新封裝時，L2 source = 自己的出口介面 MAC（DDDD），L2 destination = 下一跳 R4 的 EEEE；L3 的 source/destination IP 全程不變，目的仍是 PC4 的 192.168.4.10。B、C 把 L3 目的當成下一跳 IP；D 把 EEEE（目的 MAC）當成 source。
中文大意：R2 到 R4 這段連線上，封包的 source MAC 與 destination IP 是什麼？
<!-- /AI-ONLY -->

---

### Q14 [arp] [難度 2]
PC1 has an empty ARP table and sends its first packet to a host in a remote network. Which two statements about the ARP process are true? (Choose two.)

A. PC1 sends an ARP request with the destination MAC address FFFF.FFFF.FFFF.
B. PC1 sends an ARP request that asks for the MAC address of the remote host.
C. The ARP reply is sent as a unicast frame.
D. SW1 replaces the source MAC address of the ARP request with its own.
E. The ARP request is sent as a unicast frame to the default gateway.

<!-- AI-ONLY -->
答案：A、C
解析：PC1 不知道 default gateway 的 MAC，所以送 broadcast ARP request（dst MAC FFFF.FFFF.FFFF），問的是 gateway（下一跳）的 MAC，不是遠端主機（B 錯、E 錯）；gateway 已從 request 學到 PC1 的 IP 與 MAC，reply 以 unicast 回覆（C 對）。switch 只學 source MAC 並轉送，不修改 frame（D 錯）。
中文大意：PC1 第一次要送封包到遠端網路，關於 ARP 流程哪兩個敘述正確？（選兩個）
<!-- /AI-ONLY -->

---

### Q15 [troubleshooting] [難度 3]
PC1 cannot ping PC2 in the 192.168.3.0/24 network. An engineer collects the following output from R3.

```
R3# show running-config | include ip route
ip route 192.168.1.0 255.255.255.0 192.168.13.2

R3# show ip route 192.168.1.0
% Network not in table

R3# show ip interface brief
Interface                  IP-Address      OK? Method Status                Protocol
GigabitEthernet0/0         192.168.31.3    YES manual up                    up
GigabitEthernet0/1         192.168.3.254   YES manual up                    up
```

R2 is the router connected to R3 and its IP address on that link is 192.168.13.2. What is the cause of the problem?

A. The static route uses a mask that is not valid.
B. The IP address on R3 GigabitEthernet0/0 is in a different network than the next hop 192.168.13.2.
C. R3 must have a default route to forward packets to R2.
D. GigabitEthernet0/1 on R3 is administratively down.

<!-- AI-ONLY -->
答案：B
解析：Static route 寫在 running-config，卻不在 routing table：因為 next hop 192.168.13.2 不在任何直連網段內（Gi0/0 是 192.168.31.3/24，不是 192.168.13.x），router 無法解析 next hop，路由無法安裝。修法：把 Gi0/0 改回 `192.168.13.3 255.255.255.0`（直接重打 IP 就會覆蓋舊值），static route 會自動出現。A 的遮罩 255.255.255.0 是合法的；C 不是必要條件；D 與輸出矛盾（Gi0/1 是 up/up）。
中文大意：PC1 ping 不到 PC2，從 R3 的輸出判斷根本原因為何？
<!-- /AI-ONLY -->
