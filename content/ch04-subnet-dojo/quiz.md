---
id: ch04-quiz
title: 子網道場 章節測驗
xp: 50
pass: 80%
---

# 子網道場 · 結業考

> 考官：Dot 博士。本測驗共 15 題，題目與選項為英文（模擬真實考試）。標示 "Choose two" 的題目需全部選對才算對。計算題請自行演算，不要猜。
> 通過標準：80% 以上（15 題中答對 12 題）。

---

### Q1 [class-cidr] [難度 1]
Which IPv4 class and default prefix length does the address 172.20.5.1 belong to?

A. Class A, /8
B. Class B, /16
C. Class C, /24
D. Class B, /24

<!-- AI-ONLY -->
答案：B
解析：Class B 的第一個 octet 範圍是 128–191，預設 prefix 為 /16；172 落在此範圍。A 是 0–127；C 是 192–223；D 錯在 Class B 沒有 /24 的預設值。
中文大意：172.20.5.1 屬於哪個 class 與預設 prefix length？
<!-- /AI-ONLY -->

### Q2 [mask-convert] [難度 1]
Which subnet mask corresponds to a /27 prefix length?

A. 255.255.255.192
B. 255.255.255.224
C. 255.255.255.240
D. 255.255.254.0

<!-- AI-ONLY -->
答案：B
解析：/27 的最後一個 octet 有 3 個 1：11100000 = 224。A 是 /26，C 是 /28，D 是 /23（已用 Python 驗算）。
中文大意：/27 對應哪個 subnet mask？
<!-- /AI-ONLY -->

### Q3 [host-count] [難度 1]
How many IPv4 addresses in a /26 network can be assigned to hosts?

A. 64
B. 62
C. 30
D. 126

<!-- AI-ONLY -->
答案：B
解析：/26 有 6 個主機位元，2^6 = 64 個位址，扣掉 network address 與 broadcast address 後可用 62 個。A 是總位址數（忘了減 2）；C 是 /27；D 是 /25。
中文大意：/26 網路有幾個可指派給主機的位址？
<!-- /AI-ONLY -->

### Q4 [point-to-point] [難度 2]
Which two statements about a /31 subnet on a point-to-point link between two routers are true? (Choose two.)

A. The subnet contains only two addresses.
B. Both addresses can be assigned to the routers.
C. The subnet provides two usable host addresses after the network and broadcast addresses are subtracted.
D. Cisco routers do not allow a /31 mask on any interface.
E. A /31 requires one router to use a /30 mask.

<!-- AI-ONLY -->
答案：A、B
解析：/31 只有 1 個主機位元，共 2 個位址。公式 2^1 − 2 = 0，但點對點連線不需要 network 與 broadcast address，所以兩個位址都可指派給兩台 router（C 錯：扣掉後是 0，而不是 2）。Cisco IOS 允許在點對點介面上設定 /31（RFC 3021），所以 D 錯；E 無此要求（兩端都用 /31）。提醒：若題目只問「兩台設備的連線用哪個 prefix」而沒提 RFC 3021，傳統答案是 /30。
中文大意：關於兩台 router 之間 /31 的敘述，哪兩個正確？
<!-- /AI-ONLY -->

### Q5 [block-size] [難度 2]
What is the network address of the subnet that contains host 192.168.1.130/28?

A. 192.168.1.128
B. 192.168.1.112
C. 192.168.1.120
D. 192.168.1.144

<!-- AI-ONLY -->
答案：A
解析：/28 的 mask 最後 octet = 240，block size = 256 − 240 = 16。130 往下對齊 16 的倍數：16 × 8 = 128，所以網路位址 192.168.1.128，廣播位址 192.168.1.143（已驗算）。D 是下一個子網的網路位址。
中文大意：192.168.1.130/28 所在子網的網路位址？
<!-- /AI-ONLY -->

### Q6 [broadcast-cross-octet] [難度 2]
What is the broadcast address of the subnet that contains host 172.16.45.200/20?

A. 172.16.45.255
B. 172.16.47.255
C. 172.16.32.255
D. 172.16.63.255

<!-- AI-ONLY -->
答案：B
解析：/20 → mask 255.255.240.0，有趣的 octet 是第 3 個，block size = 256 − 240 = 16。45 落在 32–47，網路位址 172.16.32.0，廣播位址 172.16.47.255（有趣 octet 之後的 octet 全部填 255）。A、C 只在最後 octet 填 255；D（172.16.63.255）是 172.16.48.0/20 的廣播位址，不是本子網的。
中文大意：172.16.45.200/20 所在子網的廣播位址？
<!-- /AI-ONLY -->

### Q7 [cli-config-error] [難度 2]
An engineer enters the following commands and receives the output shown.

```
R1(config)# interface GigabitEthernet0/0
R1(config-if)# ip address 192.168.5.128 255.255.255.192
Bad mask /26 for address 192.168.5.128
```

What is the reason for the error message?

A. 255.255.255.192 is not a valid subnet mask.
B. 192.168.5.128 is the network address of the 192.168.5.128/26 subnet and cannot be assigned to an interface.
C. 192.168.5.128 is the broadcast address of its subnet.
D. The interface must be enabled with no shutdown first.

<!-- AI-ONLY -->
答案：B
解析：192.168.5.128/26 的範圍是 .128–.191，.128 是網路位址（主機位元全 0），不能指派給介面。A 錯：255.255.255.192 是合法 mask（/26）。C 錯：廣播位址是 .191。D 錯：no shutdown 與位址是否合法無關。（`Bad mask /26 for address ...` 的確切格式依 IOS 版本略有差異，以實機為準；考試重點是看出該位址是網路位址。）
中文大意：在介面設定 192.168.5.128 255.255.255.192 出現 Bad mask，原因是？
<!-- /AI-ONLY -->

### Q8 [subnet-requirement] [難度 2]
A company is assigned 172.30.0.0/16. It needs at least 100 subnets with at least 500 usable hosts per subnet. Which prefix length meets the requirement?

A. /22
B. /23
C. /24
D. /25

<!-- AI-ONLY -->
答案：B
解析：100 個子網要借 7 bit（2^7 = 128 ≥ 100；2^6 = 64 不夠），/16 + 7 = /23。主機位元剩 9，2^9 − 2 = 510 ≥ 500，符合。A（/22）只能切 64 個子網；C（/24）只有 254 台主機；D 主機更少。
中文大意：172.30.0.0/16 需要至少 100 個子網、每個至少 500 台主機，該用哪個 prefix？
<!-- /AI-ONLY -->

### Q9 [subnet-count] [難度 2]
The 172.30.0.0/16 network is divided into subnets that each support 1000 hosts. How many subnets can be created?

A. 16
B. 32
C. 64
D. 128

<!-- AI-ONLY -->
答案：C
解析：1000 台主機需要 10 個主機位元（2^10 − 2 = 1022 ≥ 1000；2^9 − 2 = 510 不夠）。/16 有 16 個主機位元，借 16 − 10 = 6 bit，2^6 = 64 個子網（每個 /22）。
中文大意：把 172.30.0.0/16 切成每個支援 1000 台主機的子網，能切幾個？
<!-- /AI-ONLY -->

### Q10 [vlsm] [難度 2]
An engineer plans VLSM for 192.168.1.0/24. The networks need 110 hosts, 45 hosts, 29 hosts, 8 hosts, and one point-to-point link. Which allocation correctly assigns the two largest networks?

A. 110 hosts: 192.168.1.0/25; 45 hosts: 192.168.1.128/26
B. 45 hosts: 192.168.1.0/26; 110 hosts: 192.168.1.64/25
C. 110 hosts: 192.168.1.0/26; 45 hosts: 192.168.1.64/26
D. 110 hosts: 192.168.1.0/25; 45 hosts: 192.168.1.127/26

<!-- AI-ONLY -->
答案：A
解析：VLSM 從最大的開始，放在位址空間起點：110 台 → /25（126 台可用）→ 192.168.1.0/25，廣播 .127；下一個網路位址 = .127 + 1 = 192.168.1.128，45 台 → /26（62 台可用）。B 錯：/25 的網路位址必須是 128 的倍數，.64 不是（且與 .0/26 後的空間不對齊）。C 錯：/26 只有 62 台，容納不了 110 台。D 錯：.127 是前一個子網的廣播位址，不能當網路位址。
中文大意：以 VLSM 為 192.168.1.0/24 分配最大的兩個網路，哪個分配正確？
<!-- /AI-ONLY -->

### Q11 [host-requirement] [難度 2]
A LAN requires 8 hosts. What is the smallest prefix length (longest mask) that provides enough usable addresses?

A. /27
B. /28
C. /29
D. /30

<!-- AI-ONLY -->
答案：B
解析：/29 有 8 個位址但可用只有 6 個（扣 network 與 broadcast），不夠 8 台；/28 有 14 台可用，是最小夠用的 prefix。常見錯誤：「8 台」不等於「8 個位址」，要把 network 與 broadcast 算進去。/30 只有 2 台；/27 夠用但不是最小。
中文大意：一個 LAN 需要 8 台主機，最小（最長 mask）夠用的 prefix 是？
<!-- /AI-ONLY -->

### Q12 [same-subnet] [難度 3]
Host A has the address 172.16.31.250/20. Which address is in the same subnet as Host A?

A. 172.16.32.1
B. 172.16.15.255
C. 172.16.16.9
D. 172.16.48.1

<!-- AI-ONLY -->
答案：C
解析：/20 的有趣 octet 是第 3 個，block = 16。31 落在 16–31，所以 Host A 的子網是 172.16.16.0/20（範圍 172.16.16.0–172.16.31.255）。C（172.16.16.9）在範圍內。A（.32.x）是下一個子網；B（.15.255）是前一個子網；D（.48.x）更遠。（已驗算）
中文大意：Host A 是 172.16.31.250/20，哪個位址與它在同一個子網？
<!-- /AI-ONLY -->

### Q13 [troubleshoot-gateway] [難度 3]
A host has the following configuration. It can ping other hosts on its LAN but cannot reach any remote network.

```
C:\>ipconfig
   IPv4 Address. . . . . . . . . . . : 192.168.10.70
   Subnet Mask . . . . . . . . . . . : 255.255.255.192
   Default Gateway . . . . . . . . . : 192.168.10.62
```

The router interface on this LAN is configured as 192.168.10.126/26. What is the cause of the problem?

A. The subnet mask is invalid.
B. The default gateway is not in the same subnet as the host.
C. The host address is the broadcast address of its subnet.
D. The router interface is in the wrong subnet.

<!-- AI-ONLY -->
答案：B
解析：host 192.168.10.70/26 屬於 192.168.10.64/26（.64–.127）。gateway 192.168.10.62 屬於 192.168.10.0/26，不在同一個子網，host 無法把封包交給它；正確 gateway 是 router 在這個 LAN 的介面 192.168.10.126。A 錯：mask 合法。C 錯：.70 不是 .127。D 錯：router 的 .126 就在 .64/26 內。（已驗算）
中文大意：PC 的 gateway 設定與本機不在同一子網，導致無法連到遠端網路。
<!-- /AI-ONLY -->

### Q14 [routing-table] [難度 3]
Refer to the exhibit.

```
R1# show ip route
...
      192.168.5.0/24 is variably subnetted, 8 subnets, 5 masks
C        192.168.5.0/25 is directly connected, GigabitEthernet0/1
L        192.168.5.126/32 is directly connected, GigabitEthernet0/1
C        192.168.5.128/26 is directly connected, GigabitEthernet0/0
L        192.168.5.190/32 is directly connected, GigabitEthernet0/0
S        192.168.5.192/28 [1/0] via 192.168.5.226
S        192.168.5.208/28 [1/0] via 192.168.5.226
C        192.168.5.224/30 is directly connected, GigabitEthernet0/2
L        192.168.5.225/32 is directly connected, GigabitEthernet0/2
```

R1 receives a packet destined for 192.168.5.200. What does R1 do?

A. It forwards the packet out GigabitEthernet0/0.
B. It forwards the packet to the next hop 192.168.5.226.
C. It forwards the packet out GigabitEthernet0/1.
D. It drops the packet because no route matches.

<!-- AI-ONLY -->
答案：B
解析：192.168.5.192/28 涵蓋 .192–.207，包含 .200，所以符合 S 靜態路由，next hop 是 192.168.5.226。Gi0/0 連 .128/26（.128–.191），Gi0/1 連 .0/25（.0–.127），都不含 .200。D 錯：有符合的路由。（已驗算）
中文大意：R1 收到目的地 192.168.5.200 的封包，會怎麼處理？
<!-- /AI-ONLY -->

### Q15 [valid-masks] [難度 2]
Which two are valid IPv4 subnet masks? (Choose two.)

A. 255.255.255.224
B. 255.255.255.230
C. 255.255.252.0
D. 255.255.0.255
E. 255.240.255.0

<!-- AI-ONLY -->
答案：A、C
解析：合法 mask 的 1 必須從左邊連續排列。A = /27，C = /22。B 的 230 = 11100110，1 不連續；D 與 E 在 0 之後又出現 1。octet 合法值只有 0、128、192、224、240、248、252、254、255。（已驗算）
中文大意：哪兩個是合法的 subnet mask？
<!-- /AI-ONLY -->
