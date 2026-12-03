---
id: ch08-boss
chapter: ch08
boss_name: 雙協定大斷線：備援與 IPv6 新城總體檢
xp: 50
badge: 雙協定新城建築師
---

# 第 8 章 Boss 戰：備援與 IPv6 新城總體檢

```
╔═ 第 8 章 BOSS 戰 · 雙協定大斷線 ═╗
   四關連續情境：HSRP 衝突 + TCP/UDP 抓包判讀 + IPv6 EUI-64/NDP + 浮動靜態路由
```

## 劇情開場

叮！IPv6 新城剛剪綵，總控台立刻響起四連發警報：IPv4 備援閘道兩台都自稱 Active、抓包軟體滿屏 SYN 與 UDP 埠號、新搬進來的 IPv6 主機拿不到 SLAAC 位址、連跨城備援路由都寫不進路由器！

Rooty 雙手插袋看著你：「這一章橫跨 FHRP、傳輸層和整個 IPv6。四關連考，答對至少 5/6 題，你才有資格掛上『雙協定新城建築師』的徽章。」

> **規則**：全英文題目與選項（模擬真實 CCNA 考試），共 4 關（總計 6 小題）。答對至少 5/6 題即通關，獲得徽章「**雙協定新城建築師**」與 +50 XP！

---

## Stage 1：雙頭 Active 危機（HSRP 排錯）

商業區剛部署完 HSRP，兩台路由器的 `show standby brief` 竟然都顯示自己是 Active。你在 R1 與 R2 查到以下設定：

```
! R1
interface GigabitEthernet0/0
 ip address 10.10.1.253 255.255.255.0
 standby version 2
 standby 15 ip 10.10.1.254
 standby 15 priority 200
 standby 15 preempt

! R2
interface GigabitEthernet0/0
 ip address 10.10.1.252 255.255.255.0
 standby 15 ip 10.10.1.254
 standby 15 priority 100
```

**Stage 1 — Q1.** Why are both R1 and R2 claiming the Active role for `10.10.1.254`, and what virtual MAC will R1 use once fixed under HSRPv2 group 15?
- A. R2 is missing `standby 15 preempt`; virtual MAC `0000.0c07.ac0f`
- B. R1 runs HSRPv2 (`224.0.0.102`) while R2 defaults to HSRPv1 (`224.0.0.2`), so they cannot negotiate; once R2 adds `standby version 2`, the virtual MAC is `0000.0c9f.f00f`
- C. Group 15 is invalid for HSRPv2; virtual MAC `0000.5e00.010f`
- D. R1 and R2 have different physical IP addresses; virtual MAC `0007.b400.0f01`

<!-- AI-ONLY -->
**Stage 1 Q1 答案：B。**
中文大意：為何 R1 與 R2 雙雙自稱 Active 並回報重複位址？修好後 HSRPv2 group 15 的虛擬 MAC 為何？
解析：R1 下了 `standby version 2`（用 `224.0.0.102`），R2 沒下所以留在預設 HSRPv1（用 `224.0.0.2`），兩者版本不相容無法協商。R2 補上 `standby version 2` 後，group 15（十六進位 `00f`）的 HSRPv2 虛擬 MAC 為 **`0000.0c9f.f00f`**。
<!-- /AI-ONLY -->

---

## Stage 2：Wireshark 封包鑑識（TCP / UDP）

你在核心交換器鏡像擷取到四行連線摘要：

```
1  10.10.1.10:55012  -> 198.51.100.53:53   UDP  Standard query A portal.city.local
2  10.10.1.10:55013  -> 198.51.100.80:443  TCP  [SYN] Seq=500 Len=0
3  198.51.100.80:443 -> 10.10.1.10:55013   TCP  [SYN, ACK] Seq=900 Ack=??? Len=0
4  10.10.1.253:51400 -> 10.10.1.100:514    UDP  Syslog message
```

**Stage 2 — Q2.** What value appears in the `Ack` field of packet #3, and which Layer 4 feature do packets #1, #2, and #4 ALL share?
- A. `Ack=500`; reliable retransmission
- B. `Ack=501`; Layer 4 port numbers (session multiplexing)
- C. `Ack=901`; flow control via Window Size
- D. `Ack=501`; three-way handshake

<!-- AI-ONLY -->
**Stage 2 Q2 答案：B。**
中文大意：第 3 個封包的 `Ack` 欄位值應為何？第 1、2、4 個封包（涵蓋 UDP 與 TCP）共同擁有哪項 Layer 4 特性？
解析：第 2 包為 `SYN, Seq=500`，SYN 消耗 1 個序號，依 forward acknowledgment 第 3 包回 **`Ack=501`**；TCP 與 UDP 共同擁有的是 **Layer 4 port numbers（會話多工 session multiplexing）**。
<!-- /AI-ONLY -->

---

## Stage 3：IPv6 位址與 NDP 失靈（EUI-64 + Solicited-Node + SLAAC）

新辦公區啟用 IPv6，R1 `G0/1`（MAC `0012.7f00.a1c2`）設定如下，卻發現 PC 全部無法透過 SLAAC 取得 IPv6 位址：

```
R1(config)# interface g0/1
R1(config-if)# ipv6 address 2001:db8:1:2::/64 eui-64
R1(config-if)# no shutdown
```

**Stage 3 — Q3.** What is the compressed IPv6 global unicast address generated on R1 `G0/1`, and what is its corresponding solicited-node multicast address?
- A. `2001:db8:1:2:212:7fff:fe00:a1c2` and `ff02::1:ff00:a1c2`
- B. `2001:db8:1:2:12:7fff:fe00:a1c2` and `ff02::1:ff00:a1c2`
- C. `2001:db8:1:2:212:7fff:fe00:a1c2` and `ff02::2:ff00:a1c2`
- D. `2001:db8:1:2:212:fffe:7f00:a1c2` and `ff02::1:ff7f:a1c2`

**Stage 3 — Q4.** Why are LAN PCs unable to autoconfigure an IPv6 address via SLAAC from R1 `G0/1`?
- A. R1 must configure `ipv6 enable` after `ipv6 address`
- B. `ipv6 unicast-routing` is not enabled globally on R1, so R1 does not send Router Advertisements (RAs) to `ff02::1`
- C. EUI-64 prevents Router Advertisements from containing a `/64` prefix
- D. PCs require an IPv6 broadcast packet to discover R1

<!-- AI-ONLY -->
**Stage 3 Q3 答案：A。**
中文大意：R1 `G0/1`（MAC `0012.7f00.a1c2`）用 `eui-64` 產生的縮寫位址與 solicited-node multicast 位址分別為何？
解析：MAC 切半夾 `fffe` 得 `0012:7fff:fe00:a1c2`，翻轉第 7 bit（`00` → `02`）並省前導零得 `212:7fff:fe00:a1c2`；solicited-node 取末 24 bit（`00:a1c2`）接在 `ff02::1:ff` 後 → **`ff02::1:ff00:a1c2`**。

**Stage 3 Q4 答案：B。**
中文大意：為何 LAN PC 無法透過 SLAAC 從 R1 `G0/1` 自動取得 IPv6 位址？
解析：R1 漏了全域指令 **`ipv6 unicast-routing`**，因此不會發送 RA（ICMPv6 type 134）到 `ff02::1`，主機學不到前綴與預設閘道。
<!-- /AI-ONLY -->

---

## Stage 4：跨城備援路由卡關（IPv6 靜態與浮動路由）

最後一關！R1 要連到遠端伺服器子網 `2001:db8:99::/64`：
- 主線：透過 Ethernet 介面 `G0/0` 連到 R3（`2001:db8:13::2`）。
- 備線：透過 Serial 介面 `S0/0/0` 連到 R2（R2 只有 link-local 位址 `fe80::2`），要求平常不進路由表，主線斷才接手。

**Stage 4 — Q5.** Why will `ipv6 route 2001:db8:99::/64 g0/0` fail to forward packets properly on Ethernet, and why does Cisco IOS reject `ipv6 route 2001:db8:99::/64 fe80::2 5`?
- A. Directly attached static routes do not work properly on Ethernet (multi-access) links in IPv6; a link-local next hop requires an exit interface (fully specified) because link-local addresses are only locally significant per link
- B. Ethernet interfaces do not support IPv6 static routes; `fe80::2` cannot be used as a next hop in IPv6
- C. Administrative Distance `5` is invalid for IPv6 routes
- D. IPv6 static routes can only use `::/0` as the destination prefix

**Stage 4 — Q6.** Which pair of commands on R1 correctly configures both the primary route and the floating backup route?
- A. `ipv6 route 2001:db8:99::/64 g0/0 2001:db8:13::2` and `ipv6 route 2001:db8:99::/64 s0/0/0 fe80::2 5`
- B. `ipv6 route 2001:db8:99::/64 g0/0 2001:db8:13::2 10` and `ipv6 route 2001:db8:99::/64 s0/0/0 fe80::2 5`
- C. `ipv6 route 2001:db8:99::/64 2001:db8:13::2` and `ipv6 route 2001:db8:99::/64 fe80::2 5`
- D. `ipv6 route 2001:db8:99::/64 g0/0` and `ipv6 route 2001:db8:99::/64 s0/0/0 fe80::2`

<!-- AI-ONLY -->
**Stage 4 Q5 答案：A。**
中文大意：為何 IPv6 的 directly attached 靜態路由在 Ethernet 上無法正常運作？且為何只寫 `fe80::2` 會被 IOS 拒絕？
解析：Ethernet 是多重存取網路，IPv6 直接連接寫法無法正確用 NDP 解析遠端目的 MAC；而 link-local 位址每條鏈路都可能重複，因此當 next hop 時**一定要寫出口介面**（fully specified）。

**Stage 4 Q6 答案：A。**
中文大意：R1 上哪一組指令正確設定主路由與浮動備援路由？
解析：主線預設 AD = 1（`ipv6 route 2001:db8:99::/64 g0/0 2001:db8:13::2`），備線指定介面＋link-local next hop＋AD 5（`ipv6 route 2001:db8:99::/64 s0/0/0 fe80::2 5`）。B 把主線 AD 設成 10 反而大於備線 5，會導致平常走備線！

### Boss 戰結算與第 9 章伏筆

- **通過條件**：答對 5/6 題以上。
  - **全對（6/6）**：+50 XP，獲得徽章「**雙協定新城建築師**」。Rooty 點頭：「備援不掉線、IPv6 算得比計算機還穩——還行。」
  - **5/6**：+50 XP，獲得徽章，並將錯題對應主題加入 `.player/progress.yaml` 的 `weak_topics`。
  - **4/6 以下**：Boss 未擊敗，回顧 `cheatsheet.md` 後再戰，並記錄弱點主題。
- **通關劇情（引導進入第 9 章）**：
  雙協定網路全面暢通的那一秒，監控室卻傳來新的抱怨：「路是全通了——問題是**太通了**！訪客區隨便都能連線去翻財會伺服器！」Rooty 拿起紅筆在城門口畫了一道線：「接下來是第 9 章——**ACL 關卡**。該請城門守衛上崗了。」
<!-- /AI-ONLY -->

## 來源

- Cisco IOS XE FHRP Configuration Guide — HSRP version 1/2（版本不相容、虛擬 MAC `0000.0c9f.fXXX`）：https://www.cisco.com/en/US/docs/ios-xml/ios/ipapp_fhrp/configuration/15-0s/fhp-hsrp.html
- RFC 9293（TCP forward acknowledgment、SYN 消耗序號）、RFC 768、IANA Port Registry
- RFC 4291、RFC 4861、RFC 4862（EUI-64、Solicited-Node、RA／SLAAC）
- Cisco IPv6 Static Routes：https://www.cisco.com/c/en/us/support/docs/ip/ip-version-6-ipv6/113361-ipv6-static-routes.html
