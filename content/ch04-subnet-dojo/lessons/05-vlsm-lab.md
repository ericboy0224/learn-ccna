---
id: ch04-l05
title: 實戰：VLSM 規劃並設定兩台路由器
days: [15]
videos: [Rn_E1Qv8--I]
exam: [1.6, 3.1]
xp: 10
---

# 實戰：VLSM 規劃並設定兩台路由器

## 故事鉤子

叮！理論講完，輪到動手了！封包城兩棟大樓要連線，地政局只給了一個 `192.168.5.0/24`。路由老大 Rooty 丟來一張表格：「規劃好，每台 router 設定上去，ping 通才算數。」小交已經在旁邊抱著計算機緊張地發抖。

## 比喻

這就像幫兩棟大樓的樓層分配門牌：先把最大的樓層（住戶最多）拿走一整段連續號碼，再發給小樓層，最後留給兩棟大樓之間的連通走廊（點對點）一個最小的區塊。

（比喻在此為止：真實路由器不會「認住戶」，它只比對目的 IP 落在哪個網路。）

## 正式說明

### 1. 題目

把 `192.168.5.0/24` 規劃給下面的拓樸。規則：PC 用該子網的**第一個可用位址**，router 用**最後一個可用位址**。主機數是指「這個子網需要的位址數」，已含 router 介面；本題照數字直接套（例如 LAN3 要 14 個，`/28` 剛好 14 個可用位址，沒有成長空間；實務上會多留，但考試照題目數字算）。

```
 LAN1 (45 台)                                    LAN3 (14 台)
 [PC1]──[SW1]──Gi0/0                       Gi0/0──[SW3]──[PC3]
                  [ R1 ]──Gi0/2 ═══ Gi0/2──[ R2 ]
 [PC2]──[SW2]──Gi0/1                       Gi0/1──[SW4]──[PC4]
 LAN2 (64 台)                                    LAN4 (9 台)
                    點對點 R1-R2
```

（介面名稱依機型而異；本課兩台 router 都用 `Gi0/0`、`Gi0/1`、`Gi0/2`。）

### 2. 規劃（大到小，已驗算）

| 順序 | 網路 | 需求 | Prefix | Mask | 網路位址 | 廣播位址 | PC（第一個可用） | Router（最後可用） |
|---|---|---|---|---|---|---|---|---|
| 1 | LAN2 | 64 | /25 | 255.255.255.128 | 192.168.5.0 | 192.168.5.127 | 192.168.5.1 | 192.168.5.126 |
| 2 | LAN1 | 45 | /26 | 255.255.255.192 | 192.168.5.128 | 192.168.5.191 | 192.168.5.129 | 192.168.5.190 |
| 3 | LAN3 | 14 | /28 | 255.255.255.240 | 192.168.5.192 | 192.168.5.207 | 192.168.5.193 | 192.168.5.206 |
| 4 | LAN4 | 9 | /28 | 255.255.255.240 | 192.168.5.208 | 192.168.5.223 | 192.168.5.209 | 192.168.5.222 |
| 5 | R1-R2 | 2 | /30 | 255.255.255.252 | 192.168.5.224 | 192.168.5.227 | R1: .225 | R2: .226 |

注意 LAN4 只要 9 台，但 `/29`（6 台）不夠，所以也用 `/28`。

### 3. 設定 R1

```
Router> enable
Router# configure terminal
Router(config)# hostname R1
R1(config)# interface GigabitEthernet0/1
R1(config-if)# ip address 192.168.5.126 255.255.255.128
R1(config-if)# no shutdown
R1(config-if)# exit
R1(config)# interface GigabitEthernet0/0
R1(config-if)# ip address 192.168.5.190 255.255.255.192
R1(config-if)# no shutdown
R1(config-if)# exit
R1(config)# interface GigabitEthernet0/2
R1(config-if)# ip address 192.168.5.225 255.255.255.252
R1(config-if)# no shutdown
R1(config-if)# exit
```

重點：CLI 要輸入**點分十進位 mask**，不能打 `/25`。

R2 對應設定：`Gi0/0` = `192.168.5.206 255.255.255.240`，`Gi0/1` = `192.168.5.222 255.255.255.240`，`Gi0/2` = `192.168.5.226 255.255.255.252`。

### 4. 驗證

```
R1# show ip interface brief
Interface              IP-Address      OK? Method Status                Protocol
GigabitEthernet0/0     192.168.5.190   YES manual up                    up
GigabitEthernet0/1     192.168.5.126   YES manual up                    up
GigabitEthernet0/2     192.168.5.225   YES manual up                    up
```

`show ip interface Gi0/0` 會顯示更多第 3 層資訊，例如 `Internet address is 192.168.5.190/26`，可以快速確認 IP 與 prefix 是否符合規劃。

### 5. 讓 LAN 互通：靜態路由

每台 router 只知道自己直接連接的三個網路，需要靜態路由（static route）指向另一邊的 LAN。

```
R2(config)# ip route 192.168.5.128 255.255.255.192 192.168.5.225
R2(config)# ip route 192.168.5.0 255.255.255.128 192.168.5.225

R1(config)# ip route 192.168.5.192 255.255.255.240 192.168.5.226
R1(config)# ip route 192.168.5.208 255.255.255.240 192.168.5.226
```

**路由指令裡的 mask 必須與目的網路的 prefix 一致**：LAN1 是 `/26` 就寫 `255.255.255.192`，LAN2 是 `/25` 就寫 `255.255.255.128`。最後一個參數是 next hop（下一跳），也就是對面 router 的介面 IP。

R1 驗證路由表：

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
       + - replicated route, % - next hop override

Gateway of last resort is not set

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

最後在 PC1 `ping 192.168.5.209`（PC4）：第一次可能因為 ARP 還沒完成而掉一兩個封包（回顧 ch02／ch03），之後就會通。前提：PC 的 IP、mask、default gateway 都照規劃設好。

## 考試會怎麼考

1. 給 VLSM 規劃表，要你填「某個介面的 IP 與 mask」。
2. `show ip interface brief` 判讀：介面 up/up，IP 是否落在規劃的子網內。
3. 「router 的 IP 設在該子網最後一個可用位址」與「PC 的 default gateway」要一致。
4. 陷阱：PC 的 mask 沒改成規劃的 mask（例如仍用 classful 預設的 `255.255.255.0`），會讓 PC 對「同不同子網」的判斷錯誤。
5. 陷阱：靜態路由的 mask 寫成來源網路的 mask，或寫成 `/24`。

## Exam Keywords

| English term | 中文 | One-line definition |
|---|---|---|
| show ip interface brief | 介面位址摘要 | Command that lists each interface, its IP address, and its Status/Protocol (up/up). |
| static route | 靜態路由 | A route that an administrator enters manually with ip route. |
| next hop | 下一跳 | The IP address of the next router toward the destination network. |
| connected route (C) / local route (L) | 直連路由／本機路由 | C = the subnet of an up/up interface; L = the /32 route for the interface's own address. |
| variably subnetted | 可變長度子網路 | Routing-table heading shown when one classful network appears with more than one mask. |

## 記憶口訣

「**PC 取頭、Router 取尾**」：這只是這個實驗的規則（第一個可用位址給 PC，最後一個給 router），實務上通常是 gateway 用第一個或最後一個，要看公司規範。

## Check-in

**Q1.** LAN1 is planned as 192.168.5.128/26. Which command assigns the last usable address to the R1 GigabitEthernet0/0 interface?
A. ip address 192.168.5.190 255.255.255.192　B. ip address 192.168.5.191 255.255.255.192　C. ip address 192.168.5.190 255.255.255.128　D. ip address 192.168.5.129 255.255.255.192

**Q2.** PC4 is in 192.168.5.208/28 and uses the first usable address. R2 uses the last usable address in that subnet. What default gateway must be configured on PC4?
A. 192.168.5.208　B. 192.168.5.209　C. 192.168.5.222　D. 192.168.5.223

**Q3.** What does the command `ip route 192.168.5.128 255.255.255.192 192.168.5.225` configure?
A. A route to network 192.168.5.128/26 whose next hop is 192.168.5.225　B. A route to host 192.168.5.225 via 192.168.5.128　C. A default route via 192.168.5.225　D. A route to 192.168.5.128/26 with administrative distance 225

<!-- AI-ONLY -->
**Q1** 答案：A。中文大意：LAN1 為 192.168.5.128/26，R1 Gi0/0 用最後一個可用位址，指令是？`.128/26` 廣播位址 `.191`，最後可用 `.190`，mask 為 255.255.255.192。B 是廣播位址；C 的 mask 錯（/25）；D 是第一個可用位址。

**Q2** 答案：C。中文大意：PC4 取第一個可用位址，gateway 是 R2 的哪個 IP？`192.168.5.208/28` 的可用範圍 `.209–.222`，廣播 `.223`。PC4 = `.209`，R2（最後一個可用）= `.222`，gateway = `.222`。A 是網路位址、B 是 PC4 自己、D 是廣播位址。

**Q3** 答案：A。中文大意：這條 static route 的意義？格式 `ip route <目的網路> <目的網路 mask> <next hop>`：目的網路 `192.168.5.128`、mask `255.255.255.192`（/26）、next hop `192.168.5.225`（`192.168.5.224/30` 的第一個可用位址）。D 錯：AD 要寫在 next hop 之後，且預設 static 為 1。
<!-- /AI-ONLY -->


## 來源

- 規劃表所有位址以 `python3 -I` + `ipaddress` 驗算；`show ip route` 標題 `is variably subnetted, 8 subnets, 5 masks` 的計數（8 條 C／L／S 路由、5 種 mask：/25、/26、/28、/30、/32）已核對。
- `ip address` 與 `ip route` 語法、C／L 路由行為：ch03 與 Cisco IOS IP Routing 文件 — https://www.cisco.com/en/US/docs/ios-xml/ios/ipaddr_ipv4/configuration/15-1s/config-ipv4-addr.html
