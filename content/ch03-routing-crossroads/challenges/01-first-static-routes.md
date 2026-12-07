---
id: ch03-c01
type: cli-sim
xp: 30
videos: [XHxOtIav2k8]
topics: [static-route, next-hop, two-way-reachability, show-ip-route, connected-local-route]
---

## 任務

**Rooty：** 「十字路口的三個路燈（R1、R2、R3）剛裝好，全是出廠狀態。東邊的 PC1 想寄信給西邊的 PC2，現在連一台路燈都不知道對方在哪。你，把整條路指通。」

English task: *Configure the hostname, interface IP addresses and `no shutdown` on R1, R2 and R3, then configure static routes so that PC1 and PC2 have two-way reachability.*

你要做的事（To do）：

1. **Configure** hostname、interface IP address、`no shutdown`（可加 `description`）on all three routers.
2. **Assign** IP address 與 default gateway to PC1、PC2（在模擬中口頭告訴我即可）。
3. **Configure** static routes so PC1 and PC2 can reach each other in **both directions**（雙向互通）。
4. R2 的兩條 static route 請刻意用**不同寫法**練習：to `192.168.1.0/24` use a *fully specified* static route（exit interface + next hop），to `192.168.3.0/24` use a *next-hop only* static route。

> 交換器 SW1、SW2 用預設即可，不必設定。

## 拓樸

```
[PC1]──[SW1]──g0/1 [R1] g0/0 ───────── g0/0 [R2] g0/1 ───────── g0/0 [R3] g0/1──[SW2]──[PC2]
.10          .254         .1    192.168.12.0/24    .2     .2    192.168.13.0/24    .3       .254       .10
192.168.1.0/24                                                                         192.168.3.0/24
```

| 設備 | 介面 | IP / 遮罩 | 備註 |
|---|---|---|---|
| PC1 | NIC | 192.168.1.10 / 255.255.255.0 | gateway 192.168.1.254 |
| R1 | g0/1 | 192.168.1.254 / 24 | 接 SW1 |
| R1 | g0/0 | 192.168.12.1 / 24 | 接 R2 |
| R2 | g0/0 | 192.168.12.2 / 24 | 接 R1 |
| R2 | g0/1 | 192.168.13.2 / 24 | 接 R3 |
| R3 | g0/0 | 192.168.13.3 / 24 | 接 R2 |
| R3 | g0/1 | 192.168.3.254 / 24 | 接 SW2 |
| PC2 | NIC | 192.168.3.10 / 255.255.255.0 | gateway 192.168.3.254 |

初始狀態：三台 router 都是 `Router>`，所有介面 shutdown、沒有 IP、沒有 static route。

## 驗收條件

全部以指令輸出驗收，不接受口頭宣稱（verify with command output only）：

1. `show ip interface brief` on all three routers shows the configured interfaces `up / up`.
2. `R1# show ip route` shows two C and two L routes, plus `S 192.168.3.0/24 [1/0] via 192.168.12.2`。
3. `R2# show ip route` 有 `S 192.168.1.0/24 [1/0] via 192.168.12.1, GigabitEthernet0/0`（fully specified）與 `S 192.168.3.0/24 [1/0] via 192.168.13.3`（next hop only）。
4. `R3# show ip route` 有 `S 192.168.1.0/24 [1/0] via 192.168.13.2`。
5. `PC1> ping 192.168.3.10` succeeds（第一次可能因為 ARP 掉 1–2 個，之後必須全通）；the reverse `PC2> ping 192.168.1.10` also succeeds.
6. Explain: why does R1 **not** need a route to `192.168.13.0/24`?（R1 為什麼不需要知道 `192.168.13.0/24`？）

## 提示

**L1（方向）：** 先問自己「R2 兩邊都不連 PC 的網路，它需要認得哪些網段？」每台 router 都要有「去」與「回」。

**L2（具體）：** 指令格式是 `ip route <網路> <遮罩> <next-hop>`，遮罩要寫 `255.255.255.0`。Next hop 必須是**直連網段上鄰居的 IP**。`show ip route` 看 `S` 開頭的行；ping 失敗時回頭用 `show ip interface brief` 檢查是否 up/up。

**L3（近乎答案）：** R1 要設一條「去 192.168.3.0/24，下一跳是 R2 的 g0/0 IP」；R3 要設一條「去 192.168.1.0/24，下一跳是 R2 的 g0/1 IP」；R2 兩條，一條要用 `g0/0` 加 R1 的 IP。最後一條請自己組出來。

## AI-ONLY

### 參考設定

```
! R1
hostname R1
interface g0/1
 description ## to SW1 ##
 ip address 192.168.1.254 255.255.255.0
 no shutdown
interface g0/0
 description ## to R2 ##
 ip address 192.168.12.1 255.255.255.0
 no shutdown
ip route 192.168.3.0 255.255.255.0 192.168.12.2

! R2
hostname R2
interface g0/0
 ip address 192.168.12.2 255.255.255.0
 no shutdown
interface g0/1
 ip address 192.168.13.2 255.255.255.0
 no shutdown
ip route 192.168.1.0 255.255.255.0 g0/0 192.168.12.1
ip route 192.168.3.0 255.255.255.0 192.168.13.3

! R3
hostname R3
interface g0/0
 ip address 192.168.13.3 255.255.255.0
 no shutdown
interface g0/1
 ip address 192.168.3.254 255.255.255.0
 no shutdown
ip route 192.168.1.0 255.255.255.0 192.168.13.2
```

### 預期輸出（模擬用）

R1（完成後）：

```
R1# show ip interface brief
Interface                  IP-Address      OK? Method Status                Protocol
GigabitEthernet0/0         192.168.12.1    YES manual up                    up
GigabitEthernet0/1         192.168.1.254   YES manual up                    up
GigabitEthernet0/2         unassigned      YES unset  administratively down down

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
C        192.168.1.0/24 is directly connected, GigabitEthernet0/1
L        192.168.1.254/32 is directly connected, GigabitEthernet0/1
S     192.168.3.0/24 [1/0] via 192.168.12.2
      192.168.12.0/24 is variably subnetted, 2 subnets, 2 masks
C        192.168.12.0/24 is directly connected, GigabitEthernet0/0
L        192.168.12.1/32 is directly connected, GigabitEthernet0/0
```

R2（完成後，路由部分）：

```
S     192.168.1.0/24 [1/0] via 192.168.12.1, GigabitEthernet0/0
S     192.168.3.0/24 [1/0] via 192.168.13.3
      192.168.12.0/24 is variably subnetted, 2 subnets, 2 masks
C        192.168.12.0/24 is directly connected, GigabitEthernet0/0
L        192.168.12.2/32 is directly connected, GigabitEthernet0/0
      192.168.13.0/24 is variably subnetted, 2 subnets, 2 masks
C        192.168.13.0/24 is directly connected, GigabitEthernet0/1
L        192.168.13.2/32 is directly connected, GigabitEthernet0/1
```

R3（完成後，路由部分）：

```
S     192.168.1.0/24 [1/0] via 192.168.13.2
      192.168.3.0/24 is variably subnetted, 2 subnets, 2 masks
C        192.168.3.0/24 is directly connected, GigabitEthernet0/1
L        192.168.3.254/32 is directly connected, GigabitEthernet0/1
      192.168.13.0/24 is variably subnetted, 2 subnets, 2 masks
C        192.168.13.0/24 is directly connected, GigabitEthernet0/0
L        192.168.13.3/32 is directly connected, GigabitEthernet0/0
```

PC1 ping（Windows 風格，TTL 128 - 3 台 router = 125）：

```
C:\> ping 192.168.3.10

Pinging 192.168.3.10 with 32 bytes of data:

Reply from 192.168.3.10: bytes=32 time=1ms TTL=125
Reply from 192.168.3.10: bytes=32 time=1ms TTL=125
Reply from 192.168.3.10: bytes=32 time=1ms TTL=125
Reply from 192.168.3.10: bytes=32 time=1ms TTL=125

Ping statistics for 192.168.3.10:
    Packets: Sent = 4, Received = 4, Lost = 0 (0% loss),
```

### 中間狀態與常見錯誤

| 玩家動作 | 模擬輸出 |
|---|---|
| 介面忘了 `no shutdown` | `show ip interface brief` 該介面為 `administratively down down`；C/L 路由不出現 |
| 對端還沒啟用 | 本端介面 `up / down`（line protocol down），此時 C/L 路由**不會**出現，直到對端也 up |
| 指令寫 `ip route 192.168.3.0/24 192.168.12.2` | `% Invalid input detected at '^' marker.`（caret 指向第一個無效字元） |
| 指令缺 next hop：`ip route 192.168.3.0 255.255.255.0` | `% Incomplete command.` |
| next hop 的網段本機尚未設定 IP | 指令可輸入，但 `show ip route` **不顯示**該 S 路由（next hop 不可達），設好介面後才出現 |
| R3 忘了設回程路由 | `PC1> ping 192.168.3.10` → `Request timed out.`（去程到得了，回覆被 R3 丟掉；R3 的 ICMP unreachable 是回給 PC2，不是 PC1） |
| 首次 ping | 第 1–2 個 `Request timed out.` 是 ARP 所致，之後成功；玩家若緊張，說明這是正常現象 |

### 第 6 題解答

R1 不需要 `192.168.13.0/24`：R1 只要知道「去 192.168.3.0/24 交給 R2」，後面由 R2 與 R3 處理；router 只需要知道下一跳，不需要認得路徑上的每個網段。（但 PC2 的回覆需要 R2、R3 有回程路由，那是另一回事。）

### 通關話術

答對給具體稱讚，例如「你讓 R2 去 .1.0 用 fully specified、去 .3.0 用 next hop，而且兩邊回程都補上了。還行。」並提醒玩家：只指定 exit-interface 在乙太網路上仰賴 proxy ARP，實務上用 next hop 或 fully specified 較穩。
