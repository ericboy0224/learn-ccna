---
id: ch08-quiz
chapter: ch08
pass_score: 80
xp: 25
---

# 第 8 章測驗：備援與 IPv6 新城（CCNA 200-301 題型）

共 15 題，涵蓋 CCNA 200-301 v1.1 Exam Topics **1.5、1.8、1.9、3.3、3.5**（FHRP/HSRP/VRRP/GLBP、TCP/UDP 與 Port、IPv6 定址／縮寫／EUI-64／NDP／SLAAC／DAD 與靜態路由）。全英文題幹與選項，答對 80%（12/15）以上即通過。

---

### Q1 [hsrp-failover] [難度 2]
When an Active HSRP router fails and the Standby router assumes the Active role, what action does the new Active router take so Layer 2 switches forward frames to the correct port?
- A. Sends an ARP Request for every host on the subnet
- B. Broadcasts a gratuitous ARP frame using the virtual MAC address as its source
- C. Forces all hosts to flush their ARP caches via ICMP Redirect
- D. Changes the virtual IP address to match its physical interface IP

<!-- AI-ONLY -->
**答案：B。**
中文大意：原 HSRP Active 故障由 Standby 接手後，新 Active 會做什麼動作讓 Layer 2 交換器把訊框轉送到正確埠口？
解析：新 Active 會以虛擬 MAC 為來源發送廣播 **gratuitous ARP**（目的 MAC `ffff.ffff.ffff`），讓交換器更新 MAC 位址表；主機端 ARP 表（VIP → 虛擬 MAC）不需要改變。
<!-- /AI-ONLY -->

---

### Q2 [fhrp-compare] [難度 2]
Which two statements accurately compare HSRP, VRRP, and GLBP? (Choose two.)
- A. VRRP is an IETF open standard that uses multicast address `224.0.0.18` and elects Master/Backup routers with preemption enabled by default
- B. HSRPv2 uses multicast address `224.0.0.2` and virtual MAC format `0000.0c07.acXX`
- C. GLBP is Cisco proprietary, uses multicast address `224.0.0.102`, and supports active-active load balancing within a single subnet using an AVG and up to four AVFs
- D. HSRPv1 and HSRPv2 are backward compatible and can form a Standby pair in the same group

<!-- AI-ONLY -->
**答案：A、C。**
中文大意：關於 HSRP、VRRP 與 GLBP 的比較，哪兩項正確？（複選兩項）
解析：VRRP 為 IETF 開放標準、`224.0.0.18`、Master/Backup、預設啟用搶佔（A 對）；GLBP 為 Cisco 專有、`224.0.0.102`、單子網內以 AVG＋最多 4 個 AVF 分流（C 對）。B 把 HSRPv1 與 v2 寫反；D 錯，v1 與 v2 不相容。
<!-- /AI-ONLY -->

---

### Q3 [show-standby] [難度 3]
Refer to the following `show standby brief` output on Router R1 and Router R2:
```
R1# show standby brief
Interface   Grp  Pri P State   Active          Standby         Virtual IP
Gi0/0       10   150 P Active  local           10.10.1.252     10.10.1.254

R2# show standby brief
Interface   Grp  Pri P State   Active          Standby         Virtual IP
Gi0/0       10   100   Standby 10.10.1.253     local           10.10.1.254
```
If both routers run **HSRPv2**, what is the virtual MAC address for group 10, and what happens if R1 fails and later recovers?
- A. `0000.0c07.ac0a`; R1 remains Standby upon recovery
- B. `0000.0c9f.f00a`; R1 reclaims the Active role upon recovery because `P` (preempt) is enabled on R1
- C. `0000.5e00.010a`; R2 blocks R1 from becoming Active because R2 lacks `P`
- D. `0000.0c9f.f010`; both routers become Active

<!-- AI-ONLY -->
**答案：B。**
中文大意：R1 與 R2 跑 HSRPv2 group 10（R1 有 `P` 標記、Pri 150），虛擬 MAC 為何？R1 故障復原後會怎樣？
解析：HSRPv2 虛擬 MAC 為 `0000.0c9f.fXXX`，十進位 10 = 十六進位 `00a` → **`0000.0c9f.f00a`**；R1 啟用了 `preempt`（`P`）且 priority 150 > 100，復原後會自動搶回 Active（R2 不需要設 `preempt`）。
<!-- /AI-ONLY -->

---

### Q4 [tcp-vs-udp] [難度 1]
Which three features are provided by TCP but NOT by UDP? (Choose three.)
- A. Layer 4 port numbers
- B. Connection-oriented three-way handshake
- C. Flow control via Window Size
- D. Reliable delivery with acknowledgments and retransmissions
- E. Session multiplexing

<!-- AI-ONLY -->
**答案：B、C、D。**
中文大意：哪三項功能是 TCP 提供但 UDP 沒有的？（複選三項）
解析：TCP 獨有連線導向（三向交握）、流量控制（Window Size）、可靠重傳與排序；Port numbers（A）與 Session multiplexing（E）是 TCP 與 UDP **兩者共有**的。
<!-- /AI-ONLY -->

---

### Q5 [udp-ports] [難度 1]
Which list contains ONLY protocols that use **UDP** at Layer 4?
- A. SSH, Telnet, SMTP, HTTP
- B. DHCP, TFTP, SNMP, Syslog
- C. FTP, TFTP, DNS, HTTPS
- D. POP3, SNMP, Syslog, SSH

<!-- AI-ONLY -->
**答案：B。**
中文大意：哪一組協定「全部」在 Layer 4 使用 UDP？
解析：DHCP (67/68)、TFTP (69)、SNMP (161/162)、Syslog (514) 皆走 UDP（口訣 D-T-S-S）。A 全 TCP；C 的 FTP/HTTPS 是 TCP；D 的 POP3/SSH 是 TCP。
<!-- /AI-ONLY -->

---

### Q6 [port-ranges] [難度 1]
During a TCP connection setup, a client selects port `51234` and connects to a web server running HTTPS. What port category does `51234` belong to, and what is the destination port?
- A. Well-known port; TCP 80
- B. Registered port; TCP 443
- C. Ephemeral (dynamic) port; TCP 443
- D. Ephemeral (dynamic) port; UDP 443

<!-- AI-ONLY -->
**答案：C。**
中文大意：Client 選用 `51234` 連線至 HTTPS 網站，來源埠 `51234` 屬哪一類？目的埠為何？
解析：`49152–65535` 為 **Ephemeral（dynamic）ports**；HTTPS 伺服器使用 **TCP 443**。
<!-- /AI-ONLY -->

---

### Q7 [ipv6-abbrev] [難度 2]
According to RFC 5952, what is the canonical shortest representation of `2001:0db8:0000:0000:1234:0000:0000:00ab`?
- A. `2001:db8::1234::ab`
- B. `2001:db8:0:0:1234::ab`
- C. `2001:db8::1234:0:0:ab`
- D. `2001:db8::1234:0000:0000:ab`

<!-- AI-ONLY -->
**答案：C。**
中文大意：依 RFC 5952，`2001:0db8:0000:0000:1234:0000:0000:00ab` 的標準最短縮寫為何？
解析：兩段連續全 0 組等長（各 2 組），RFC 5952 規定壓縮**最左邊**那段為 `::`，其餘各組省去前導零 → `2001:db8::1234:0:0:ab`（A 用兩次 `::` 不合法；D 沒省前導零）。
<!-- /AI-ONLY -->

---

### Q8 [ipv6-prefix] [難度 3]
What is the IPv6 network prefix for the host address `2001:db8:acad:1fab:2c0:ff:fe12:3456/52`?
- A. `2001:db8:acad:1f00::/52`
- B. `2001:db8:acad:1000::/52`
- C. `2001:db8:acad::/52`
- D. `2001:db8:acad:1fa0::/52`

<!-- AI-ONLY -->
**答案：B。**
中文大意：`2001:db8:acad:1fab:2c0:ff:fe12:3456/52` 的網路前綴為何？
解析：`/52` = `52 ÷ 4 = 13` 個 hex 字元，保留前 13 位 `2001:0db8:acad:1`，其餘歸零 → **`2001:db8:acad:1000::/52`**。
<!-- /AI-ONLY -->

---

### Q9 [eui-64] [難度 3]
Router interface `G0/0` has MAC address `aabb.cc00.0100` and is configured with `ipv6 address 2001:db8:10:1::/64 eui-64`. What IPv6 global unicast address is generated on `G0/0`?
- A. `2001:db8:10:1:aabb:ccff:fe00:100`
- B. `2001:db8:10:1:a8bb:ccff:fe00:100`
- C. `2001:db8:10:1:acbb:ccff:fe00:100`
- D. `2001:db8:10:1:a8bb:0001:fffe:cc00`

<!-- AI-ONLY -->
**答案：B。**
中文大意：MAC `aabb.cc00.0100` 套用 `ipv6 address 2001:db8:10:1::/64 eui-64`，產生的 IPv6 位址為何？
解析：切半 `aabbcc | 000100` → 夾 `fffe` 得 `aabb:ccff:fe00:0100` → 翻轉第 7 bit（`aa` XOR `02` = `a8`：`1010 1010` → `1010 1000`）→ 省前導零得 **`2001:db8:10:1:a8bb:ccff:fe00:100`**。
<!-- /AI-ONLY -->

---

### Q10 [ipv6-ula] [難度 1]
Which IPv6 address type is `fd42:10ab:9c30:1::1/64`, and where can it be routed?
- A. Global unicast; routable across the public Internet
- B. Unique local (ULA); routable inside an organization's private network, but not on the public Internet
- C. Link-local; never forwarded by routers
- D. Multicast; delivered to all routers on the local link

<!-- AI-ONLY -->
**答案：B。**
中文大意：`fd42:10ab:9c30:1::1/64` 屬於哪種 IPv6 位址？可在何處路由？
解析：`fd` 開頭為 **Unique Local Address（ULA，`FC00::/7`，實務 `FD00::/8`）**，性質類似 RFC 1918 私有位址：企業內部可跨子網路由，但不允許上公網 Internet。
<!-- /AI-ONLY -->

---

### Q11 [ipv6-multicast] [難度 2]
Which IPv6 multicast address is used as the destination for **all IPv6 routers** on the local link, and which is used for **all OSPFv3 routers**?
- A. `ff02::1` and `ff02::5`
- B. `ff02::2` and `ff02::5`
- C. `ff02::2` and `ff02::a`
- D. `ff01::2` and `ff02::6`

<!-- AI-ONLY -->
**答案：B。**
中文大意：本地鏈路上「所有 IPv6 路由器」與「所有 OSPFv3 路由器」的群播位址分別為何？
解析：`ff02::2` = All Routers、`ff02::5` = All OSPFv3 Routers（`ff02::1` 是 All Nodes、`ff02::6` 是 OSPF DR/BDR、`ff02::a` 是 EIGRP）。
<!-- /AI-ONLY -->

---

### Q12 [ipv6-header] [難度 2]
Which two statements about the IPv6 base header are true? (Choose two.)
- A. Its length is variable between 20 and 60 bytes
- B. Its length is fixed at 40 bytes and it omits a header checksum
- C. The `Hop Limit` field replaces IPv4's `TTL` field
- D. Intermediate IPv6 routers fragment oversized packets on the fly

<!-- AI-ONLY -->
**答案：B、C。**
中文大意：關於 IPv6 基本標頭的敘述，哪兩項正確？（複選兩項）
解析：IPv6 基本標頭固定 40 bytes、移除 header checksum、路由器不分段（僅由來源端分段），且以 `Hop Limit` 對應 IPv4 `TTL`（RFC 8200）。
<!-- /AI-ONLY -->

---

### Q13 [ndp-dad] [難度 3]
Host A configures a new IPv6 address `2001:db8:1:2::5/64`. Before marking the address as preferred, Host A runs Duplicate Address Detection (DAD). What message, source address, and destination address does Host A send?
- A. Router Solicitation (RS) from `fe80::1` to `ff02::2`
- B. Neighbor Solicitation (NS) from `::` (unspecified) to solicited-node multicast `ff02::1:ff00:5`
- C. Neighbor Advertisement (NA) from `2001:db8:1:2::5` to `ff02::1`
- D. ARP Request broadcast to `ffff.ffff.ffff`

<!-- AI-ONLY -->
**答案：B。**
中文大意：主機 A 剛設好 `2001:db8:1:2::5/64` 執行 DAD 時，送出什麼訊息、來源與目的位址各為何？
解析：DAD（RFC 4862）會以未指定位址 **`::`** 當來源，送出 **Neighbor Solicitation（NS，ICMPv6 type 135）** 至自己的 solicited-node multicast（`ff02::1:ff` + 末 24 bit `00:0005` → `ff02::1:ff00:5`）。
<!-- /AI-ONLY -->

---

### Q14 [route-codes] [難度 2]
Refer to the following output. Which statement about the route marked `L` is correct?
```
R1# show ipv6 route
C   2001:DB8:1::/64 [0/0]
     via GigabitEthernet0/0, directly connected
L   2001:DB8:1::1/128 [0/0]
     via GigabitEthernet0/0, receive
```
- A. It is a static host route that an administrator configured manually
- B. It is a local route (/128) for the IPv6 address configured on the router's own interface, so traffic to it is received by the router itself
- C. It is a route learned from a neighbor through NDP
- D. It is a floating static route with an Administrative Distance of 128

<!-- AI-ONLY -->
**答案：B。**
中文大意：參考輸出，標示 `L` 的路由代表什麼？
解析：`L`（Local）是設定介面位址時 IOS 自動產生的 `/128` 本機 host route，`receive` 表示封包目的地就是路由器自己，由路由器接收處理。A 錯，不是手動設定（手動為 `S`）；C 錯，NDP 填的是 neighbor table 不是路由表；D 錯，`/128` 是前綴長度，不是 AD，且該路由不是靜態路由。
<!-- /AI-ONLY -->

---

### Q15 [floating-static] [難度 3]
An engineer wants to configure a floating IPv6 static backup route to `2001:db8:3::/64` via Serial interface `s0/0/0` using neighbor link-local address `fe80::2` with an Administrative Distance of `5`. Which command is valid and achieves this?
- A. `ipv6 route 2001:db8:3::/64 fe80::2 5`
- B. `ipv6 route 2001:db8:3::/64 s0/0/0 fe80::2 5`
- C. `ip route 2001:db8:3::/64 s0/0/0 fe80::2 5`
- D. `ipv6 route 2001:db8:3::/64 g0/0 5`

<!-- AI-ONLY -->
**答案：B。**
中文大意：要經由序列介面 `s0/0/0` 與 link-local 下一跳 `fe80::2` 建立 AD 為 5 的浮動 IPv6 靜態路由，哪個指令正確？
解析：使用 link-local 當 next hop 時**必須同時指定出口介面**（fully specified），否則 IOS 會報 `%Interface has to be specified for a link-local nexthop`（A 錯）；C 誤用 IPv4 指令；D 錯寫 Ethernet 直接連接且沒寫 next hop。
<!-- /AI-ONLY -->

## 來源

- Cisco IOS XE First Hop Redundancy Protocols Configuration Guide（HSRP v1/v2 multicast、虛擬 MAC、group 範圍與版本不相容）：https://www.cisco.com/en/US/docs/ios-xml/ios/ipapp_fhrp/configuration/15-0s/fhp-hsrp.html
- Cisco IOS GLBP Configuration Guide（`224.0.0.102`、AVG／AVF、`0007.b400.XXYY`）：https://www.cisco.com/en/US/docs/ios-xml/ios/ipapp/configuration/15-0m/Configuring_GLBP.html
- RFC 9568 VRRP Version 3（`224.0.0.18`、`0000.5e00.01XX`、預設搶佔）：https://datatracker.ietf.org/doc/html/rfc9568
- RFC 9293 TCP、RFC 768 UDP、IANA Service Name and Transport Protocol Port Number Registry
- RFC 4291、RFC 4193、RFC 5952、RFC 8200、RFC 4861、RFC 4862（IPv6 定址、ULA、縮寫、標頭、NDP、DAD）
- Cisco IPv6 Static Routes（link-local next hop 需指定介面）：https://www.cisco.com/c/en/us/support/docs/ip/ip-version-6-ipv6/113361-ipv6-static-routes.html
