---
id: ch14-boss
title: 最終 Boss 戰：Hex 的全城停電計畫
xp: 250
stages: 5
pass: 全部 5 關通過
---

```
╔═ 第 14 章 · 最終 Boss ═╗
   Hex 的全城停電計畫
╚════════════════════════╝
```

## 劇情

Hex 這次不碰單一設備，而是在深夜同時動了封包城總部（HQ）與分部（Branch）的十幾個地方：VLAN 清單被刪、native VLAN 被改、OSPF timer 被調、DHCP 轉送被拿掉、NAT 被改反、ACL 被塞後門、交換器埠被接上流氓設備，連 controller 回傳的資料都被弄壞。Rooty 把整座城的故障單放到你桌上：「五關，由下往上修。**先 Layer 2，再 IP 與路由，再服務，再安全，最後自動化**。每一關都是前面章節的總複習，這是畢業考，不是新知識。」Switchy 吞了口水：「叮……我帶著十三把鑰匙。」

**題目、選項與 CLI 輸出為英文（模擬考試）；你的解說可以用中文或英文。**

## 總拓樸與 IP 計畫（已以 `python3 -I` 驗算）

```
                                  [ISP]  G0/1 ── [EXT-WEB 198.51.100.100]
                                    │ G0/0 .2
                            203.0.113.0/30
                                    │ G0/2 .1
 [PC-S: Sales]─Fa0/1┐             ┌─[R1  HQ edge]─G0/1 .1 ═ 10.0.12.0/30 ═ .2 G0/0─[R2  Branch]─G0/1─[BR-LAN 10.60.0.0/26]
 [PC-E: Eng  ]─Fa0/2┤  SW2        │G0/0 (trunk, subinterfaces)                      R2 G0/1 = 10.60.0.1
 [SRV: VLAN30]─Fa0/3┘  │Fa0/23-24 │
                       ╠═ Po1 ═ [SW1 root] ─Gi0/1─┘
```

| 網段 | 用途 | 位址規劃 | Mask | 可用主機 |
|---|---|---|---|---|
| `10.50.0.0/25` | VLAN 10 Sales（需 100 台） | gateway `10.50.0.1`（R1 `G0/0.10`） | `255.255.255.128` | 126 |
| `10.50.0.128/26` | VLAN 20 Eng（需 50 台） | gateway `10.50.0.129`（`G0/0.20`） | `255.255.255.192` | 62 |
| `10.50.0.192/27` | VLAN 30 Servers（需 25 台） | gateway `10.50.0.193`（`G0/0.30`） | `255.255.255.224` | 30 |
| `10.50.0.224/28` | VLAN 99 Mgmt（需 10 台）、native VLAN | gateway `10.50.0.225`（`G0/0.99`）；SW1 SVI `.226`、SW2 SVI `.227` | `255.255.255.240` | 14 |
| `10.50.0.240/28` | 保留（未使用） | – | `255.255.255.240` | 14 |
| `10.60.0.0/26` | Branch LAN（需 60 台） | R2 `G0/1` = `10.60.0.1` | `255.255.255.192` | 62 |
| `10.0.12.0/30` | R1–R2 link | R1 `.1`、R2 `.2` | `255.255.255.252` | 2 |
| `203.0.113.0/30` | R1–ISP link | R1 `.1`、ISP `.2` | `255.255.255.252` | 2 |

---

## 關卡 1：Layer 2 Blackout（ch01、ch02、ch05、ch06）

**故事：** 總部的 Servers 和管理網路同時失聯，SW1 的 log 一直刷紅字，Rooty：「Layer 2 不穩，上面一切都是空談。」

Four symptoms were reported on the HQ network. Study the exhibits.

```text
SW1# show interfaces trunk
Port        Mode         Encapsulation  Status        Native vlan
Gi0/1       on           802.1q         trunking      99

Port        Vlans allowed on trunk
Gi0/1       10,20,99

Port        Vlans allowed and active in management domain
Gi0/1       10,20,99

Port        Vlans in spanning tree forwarding state and not pruned
Gi0/1       10,20,99

*Mar  1 00:10:04.211: %CDP-4-NATIVE_VLAN_MISMATCH: Native VLAN mismatch discovered on GigabitEthernet0/1 (99), with R1 GigabitEthernet0/0 (1).
```

```text
R1# show running-config | section GigabitEthernet0/0.99
interface GigabitEthernet0/0.99
 encapsulation dot1Q 99
 ip address 10.50.0.225 255.255.255.240
```

```text
SW1# show etherchannel summary
Flags:  D - down        P - bundled in port-channel
        I - stand-alone s - suspended
        S - Layer2      U - in use

Group  Port-channel  Protocol    Ports
------+-------------+-----------+----------------------------------------------
1      Po1(SD)         LACP      Fa0/23(I)   Fa0/24(I)

SW1# show running-config interface FastEthernet0/23
 channel-group 1 mode active
SW2# show running-config interface FastEthernet0/23
 channel-group 1 mode desirable
```

```text
SW1# show spanning-tree vlan 10
VLAN0010
  Spanning tree enabled protocol rstp
  Root ID    Priority    4106
             Address     0019.0600.0002
             Cost        19
             Port        23 (FastEthernet0/23)
  Bridge ID  Priority    32778  (priority 32768 sys-id-ext 10)
             Address     0019.0600.0001

Interface           Role Sts Cost      Prio.Nbr Type
------------------- ---- --- --------- -------- --------------------------------
Fa0/23              Root FWD 19        128.23   P2p
Fa0/24              Altn BLK 19        128.24   P2p
Gi0/1               Desg FWD 4         128.25   P2p
```

**1-1.** Why can the servers in VLAN 30 not reach their gateway `10.50.0.193`? Write the exact command(s) that fix it **without** removing the existing allowed VLANs.

**1-2.** Identify the cause of the CDP native VLAN mismatch message and state the fix on **R1**.

**1-3.** Explain why `Po1` is `SD` and why the output shows `Fa0/23(I)` and `Fa0/24(I)`. Which side must change, and to what?

**1-4.** SW2 is the STP root bridge for VLAN 10, but the design requires SW1 as root. Why is `Fa0/24` blocking in the current output (name the role), and what configuration on SW1 (and what must change on SW2) makes SW1 the root for VLANs 10, 20, 30 and 99?

**驗收條件**
- 1-1：指出 VLAN 30 不在 allowed list；用 `add`（`switchport trunk allowed vlan add 30`）而非覆蓋整份清單。
- 1-2：R1 子介面 `.99` 缺少 `native` 關鍵字；修正為 `encapsulation dot1Q 99 native`。
- 1-3：兩端 EtherChannel 協定不一致（`active` = LACP、`desirable` = PAgP）；SW2 改為 `active`（或 `passive`）。
- 1-4：把 SW1 的 priority 降到比 SW2 低（例如 `4096`），並移除或調高 SW2 的 priority；指出 `Fa0/24` 是 Alternate（Altn）port，因為兩條實體線在 EtherChannel 沒成立時被 STP 視為兩條獨立迴圈鏈路。

**提示**
- L1：先看 `show interfaces trunk` 的 allowed 與 active 兩欄，少了哪個 VLAN？
- L2：一個 trunk 兩端的 native VLAN 必須一致；EtherChannel 兩端必須使用同一種協定家族（LACP 對 LACP）。
- L3：加 VLAN 要用 `add`；`spanning-tree vlan <list> priority` 的值必須是 4096 的倍數；`active` 與 `passive` 可以組成 LACP，`on` 不能與 LACP 組成。

<!-- AI-ONLY -->
**標準答案**

1-1. `show interfaces trunk` 的 allowed 與 forwarding 欄都沒有 30，所以 VLAN 30 的 tag 在 SW1 Gi0/1 被擋。修正：
```
SW1(config)# interface GigabitEthernet0/1
SW1(config-if)# switchport trunk allowed vlan add 30
```
陷阱：沒有 `add` 的 `switchport trunk allowed vlan 30` 會把 10、20、99 全部踢掉。若 VLAN 30 沒有建立（`show vlan brief` 沒有），還要先 `vlan 30`；SW2 的 Po1 也要允許 30。

1-2. SW1 trunk 的 native 是 99，R1 實體介面 `G0/0` 的 untagged 流量屬於 VLAN 1，因為 `.99` 子介面少了 `native`。修正：
```
R1(config)# interface GigabitEthernet0/0.99
R1(config-subif)# encapsulation dot1Q 99 native
```
（native VLAN 的 frame 不加 tag，兩端必須同一個 VLAN。）

1-3. SW1 `active`（LACP）、SW2 `desirable`（PAgP），協定不相容，無法協商成 bundle。`(I)` = stand-alone，`SD` = Layer 2 且 down。修正 SW2 兩個 Fa0/23–24：
```
SW2(config)# interface range FastEthernet0/23 - 24
SW2(config-if-range)# channel-group 1 mode active
```
`passive` 也可。`on` 對 LACP 不行。修好後 `Po1(SU)`，`Fa0/23(P) Fa0/24(P)`。

1-4. 因 EtherChannel 沒成立，兩條線是獨立鏈路，形成 SW1–SW2 之間的迴圈；SW1 不是 root，所以 Fa0/23 是 root port（兩條 cost 相同的鏈路，比較上游 SW2 的 port ID，較低者勝）而 Forwarding，Fa0/24 是 **Alternate**（Altn BLK，備援 root port）。修正：
```
SW1(config)# spanning-tree vlan 10,20,30,99 priority 4096
SW2(config)# spanning-tree vlan 10,20,30,99 priority 28672
```
（SW2 也可 `no spanning-tree vlan 10,20,30,99 priority` 回預設 32768；兩者都需確認為 `rapid-pvst`。）驗證：`show spanning-tree vlan 10` 在 SW1 顯示 "This bridge is the root"。

評分：4 小題全對才過；只對 2–3 小題，指出缺少哪一題，列入 `weak_topics`（ch05 trunk、ch06 EtherChannel／STP）。
<!-- /AI-ONLY -->

---

## 關卡 2：Addressing & Routing（ch03、ch04、ch07、ch08）

**故事：** Layer 2 穩了，但分部和總部互不相通。Rooty：「先確認 IP 計畫沒重疊，再看路由協定怎麼被動手腳。」

**2-1.** HQ was given `10.50.0.0/24`. Using VLSM, allocate subnets for these requirements, largest first, without overlap, starting from `10.50.0.0`: Sales 100 hosts, Eng 50 hosts, Servers 25 hosts, Mgmt 10 hosts. For each give prefix length, mask, and usable host range.

**2-2.** R1 and R2 never become OSPF neighbors. Study the exhibits and identify the cause.

```text
R1# show ip ospf neighbor
R1#
R1# show ip ospf interface GigabitEthernet0/1 | include Timer
  Timer intervals configured, Hello 10, Dead 40, Wait 40, Retransmit 5

R2# show ip ospf interface GigabitEthernet0/0 | include Timer
  Timer intervals configured, Hello 5, Dead 20, Wait 20, Retransmit 5
```

After you fix it, R1 still has no route to the Branch LAN. Why?

```text
R2# show running-config | section router ospf
router ospf 1
 router-id 2.2.2.2
 passive-interface GigabitEthernet0/1
 network 10.0.12.0 0.0.0.3 area 0
 network 10.60.1.0 0.0.0.63 area 0
```

**2-3.** Study R2's routing table.

```text
R2# show ip route
Gateway of last resort is 10.0.12.1 to network 0.0.0.0

O*E2  0.0.0.0/0 [110/1] via 10.0.12.1, 00:02:41, GigabitEthernet0/0
      10.0.0.0/8 is variably subnetted, 5 subnets, 4 masks
C        10.0.12.0/30 is directly connected, GigabitEthernet0/0
L        10.0.12.2/32 is directly connected, GigabitEthernet0/0
C        10.60.0.0/26 is directly connected, GigabitEthernet0/1
L        10.60.0.1/32 is directly connected, GigabitEthernet0/1
O        10.50.0.0/25 [110/2] via 10.0.12.1, 00:02:41, GigabitEthernet0/0

R2# show running-config | include ip route
ip route 0.0.0.0 0.0.0.0 10.0.12.1 120
```

(a) Which default route is in the routing table and why? (b) What happens to the default route if the OSPF default is withdrawn? (c) Which command on R1 originates the OSPF default route?

**2-4.** R1 `G0/1` has MAC `0C1A.2B3C.4D01` and the link uses prefix `2001:db8:12::/64` with EUI-64. Give (a) the global unicast address, (b) the link-local address, and (c) the solicited-node multicast address, each in shortest valid form.

**驗收條件**
- 2-1：四個子網完全正確（見 AI-ONLY 表），且不重疊、都在 `10.50.0.0/24` 內。
- 2-2：Hello／Dead 不一致；修正任一端使兩端相同（例如 R2 `ip ospf hello-interval 10`、`ip ospf dead-interval 40` 或用 `no ip ospf hello-interval`）；第二個錯誤是 network statement 打成 `10.60.1.0`（應為 `10.60.0.0 0.0.0.63`）。
- 2-3：說出 AD 比較（OSPF 110 < static 120）、withdraw 後 static 成為備援（floating static）、以及 `default-information originate`。
- 2-4：三個 IPv6 位址完全正確。

**提示**
- L1：OSPF 兩端 hello／dead 與 area、subnet 都必須吻合才能形成 neighbor。
- L2：network statement 的 wildcard 與網段起點要對準介面 IP；在 R2 `G0/1` 是 `10.60.0.1`。
- L3：EUI-64：把 MAC 中間插入 `FFFE`，並翻轉第一個 byte 的 bit 7（U/L bit）。

<!-- AI-ONLY -->
**標準答案**

2-1. 由大到小切（已 `python3 -I` 驗算，無重疊）：

| 需求 | Prefix | Mask | 網段 | 可用範圍 | Broadcast |
|---|---|---|---|---|---|
| Sales 100 | /25 | 255.255.255.128 | 10.50.0.0 | .1–.126 | 10.50.0.127 |
| Eng 50 | /26 | 255.255.255.192 | 10.50.0.128 | .129–.190 | 10.50.0.191 |
| Servers 25 | /27 | 255.255.255.224 | 10.50.0.192 | .193–.222 | 10.50.0.223 |
| Mgmt 10 | /28 | 255.255.255.240 | 10.50.0.224 | .225–.238 | 10.50.0.239 |

剩餘 `10.50.0.240/28`。常見錯誤：用 /26 給 Sales（62 < 100）。

2-2. R1 的 Hello 10／Dead 40，R2 的 Hello 5／Dead 20；timer 不一致不會形成 neighbor（`show ip ospf neighbor` 空白）。修正（二選一）：R2 G0/0 `ip ospf hello-interval 10` + `ip ospf dead-interval 40`，或 `no ip ospf hello-interval`／`no ip ospf dead-interval` 回預設（broadcast 預設 10／40）。第二個錯誤：R2 的 `network 10.60.1.0 0.0.0.63 area 0` 沒包含 `G0/1`（10.60.0.1），所以分部 LAN 沒被通告；應為 `network 10.60.0.0 0.0.0.63 area 0`。`G0/1` 已 `passive-interface`，仍會被通告，這是正確作法（不向 LAN 送 hello）。驗證：R1 `show ip route ospf` 出現 `O 10.60.0.0/26 [110/2] via 10.0.12.2`。

2-3. (a) 表中是 OSPF `O*E2 ... [110/1]`：AD 110 < static 120，所以 OSPF 勝。(b) OSPF 預設路由消失，AD 120 的 static default 被安裝，這就是 floating static（AD 必須大於主協定 110，否則會搶先）。(c) R1：`router ospf 1` → `default-information originate`（R1 本身需要有預設路由，例如 `ip route 0.0.0.0 0.0.0.0 203.0.113.2`）。外部 Type 2 的 metric 預設 1（`default-information originate` 預設值）。

2-4. 第一個 byte `0C` = `0000 1100`，翻轉 bit 7（U/L）→ `0000 1110` = `0E`。EUI-64 = `0E1A:2BFF:FE3C:4D01`。
- (a) `2001:db8:12::e1a:2bff:fe3c:4d01`（考試與 IOS 顯示的最短形式；RFC 5952 的建議寫法不用 `::` 縮單一個 0 欄位，即 `2001:db8:12:0:e1a:2bff:fe3c:4d01`，兩者都接受）
- (b) `fe80::e1a:2bff:fe3c:4d01`
- (c) `ff02::1:ff3c:4d01`（`ff02::1:ff` + 位址最後 24 bits `3c:4d01`）

評分：2-1、2-2 必對；2-3、2-4 錯一題可用 L1 補救後通過。
<!-- /AI-ONLY -->

---

## 關卡 3：Services Under Siege（ch10）

**故事：** 分部同事拿到 `169.254.x.x`，所有人無法上網，時鐘也亂了。Rooty：「服務壞掉最容易被忽略，先從 DHCP 與 NAT 下手。」

```text
BR-PC> ipconfig
   IPv4 Address........: 169.254.77.18
   Subnet Mask.........: 255.255.0.0

R1# show running-config | section dhcp
ip dhcp excluded-address 10.60.0.1 10.60.0.5
ip dhcp pool BRANCH
 network 10.60.0.0 255.255.255.192
 default-router 10.60.0.1

R2# show running-config interface GigabitEthernet0/1
interface GigabitEthernet0/1
 ip address 10.60.0.1 255.255.255.192
 no shutdown
```

**3-1.** Explain why BR-PC self-assigned `169.254.77.18` and give the single configuration fix on R2. What is the maximum number of addresses R1 can lease from the `BRANCH` pool?

```text
R1# show running-config | section nat|access-list 1|GigabitEthernet0/0.10|GigabitEthernet0/0.20|GigabitEthernet0/2
access-list 1 permit 10.50.0.0 0.0.0.255
ip nat inside source list 1 interface GigabitEthernet0/2 overload
interface GigabitEthernet0/0.10
 ip nat outside
interface GigabitEthernet0/0.20
 ip nat outside
interface GigabitEthernet0/2
 ip address 203.0.113.1 255.255.255.252
 ip nat inside

R1# show ip nat statistics
Total active translations: 0 (0 static, 0 dynamic; 0 extended)
Outside interfaces:
  GigabitEthernet0/0.10, GigabitEthernet0/0.20
Inside interfaces:
  GigabitEthernet0/2
Hits: 0  Misses: 0
```

**3-2.** HQ and Branch users cannot reach `198.51.100.100`. Identify **all three** NAT faults and write the corrected configuration (PAT using the outside interface address).

**3-3.** The R1 log shows `%LINEPROTO-5-UPDOWN`. (a) What is the severity level and name? (b) With `logging trap warnings`, is this message sent to the syslog server? (c) Which command verifies that R1 is synchronized to its NTP server?

**驗收條件**
- 3-1：DHCP Discover 是 broadcast，不會跨過 router；R2 `G0/1` 缺 `ip helper-address 10.0.12.1`；租約上限 57（62 個可用主機 − 5 個排除位址）。
- 3-2：找出 inside／outside 設反、ACL 1 沒包含 Branch `10.60.0.0/26`（且 Branch 要經過 `G0/1` 進入，該介面也需標 `ip nat inside`）、並給出正確 PAT 設定。
- 3-3：severity 5 `notifications`；不會送出（5 > 4）；`show ntp status`。

**提示**
- L1：`169.254.0.0/16` 是 APIPA（Automatic Private IP Addressing），代表 DHCP Discover 沒有回應。
- L2：NAT 的 inside 是「要被翻譯的來源端」；ACL 1 只有 HQ。
- L3：`logging trap <level>` 送出 0 到該 level 的所有訊息（數字越小越嚴重）。

<!-- AI-ONLY -->
**標準答案**

3-1. Discover 是 broadcast（目的 255.255.255.255），不會跨 router；R2 要把它轉成 unicast 送給 DHCP server（R1）：
```
R2(config)# interface GigabitEthernet0/1
R2(config-if)# ip helper-address 10.0.12.1
```
R1 以收到的 relay 位址（giaddr = 10.60.0.1）選擇 `BRANCH` pool。上限租約：`10.60.0.0/26` 可用 62，排除 `.1–.5` 共 5 個，62 − 5 = **57**。要確保 R1 有回程路由（OSPF 已有）。

3-2. 三個錯誤：
1. `G0/0.10`、`G0/0.20`（LAN 側）標 `ip nat outside`，而外網 `G0/2` 標 `ip nat inside`，兩者設反。
2. ACL 1 只有 `10.50.0.0 0.0.0.255`，沒有 Branch `10.60.0.0 0.0.0.63`（HQ 的 VLAN 30、99 在 `10.50.0.0/24` 內已涵蓋）。
3. Branch 流量從 `G0/1`（往 R2）進入 R1，`G0/1` 沒有 `ip nat inside`，即使 ACL 有包含也不會被翻譯。
```
R1(config)# access-list 1 permit 10.60.0.0 0.0.0.63
R1(config)# interface GigabitEthernet0/2
R1(config-if)# ip nat outside
R1(config-if)# interface GigabitEthernet0/0.10
R1(config-subif)# ip nat inside
R1(config-subif)# interface GigabitEthernet0/0.20
R1(config-subif)# ip nat inside
R1(config-subif)# interface GigabitEthernet0/0.30
R1(config-subif)# ip nat inside
R1(config-subif)# interface GigabitEthernet0/1
R1(config-if)# ip nat inside
```
（`ip nat inside source list 1 interface GigabitEthernet0/2 overload` 原本是對的。）驗證：`show ip nat translations` 出現 Inside global `203.0.113.1:<port>`。

3-3. (a) severity **5**，`notifications`。(b) **不會**：`logging trap warnings` = level 4，只送 0–4（emergencies、alerts、critical、errors、warnings）。(c) `show ntp status`（看 `Clock is synchronized`）；`show ntp associations` 看 server 前面的 `*`。

評分：3-1、3-2 必對；3-3 錯誤時補充 severity 口訣（Every Awesome Cisco Engineer Will Need Icecream Daily）再重答。
<!-- /AI-ONLY -->

---

## 關卡 4：Lock Down the City（ch09、ch10、ch11）

**故事：** Hex 在 Sales 的某個孔位接上流氓設備，還把 ACL 改成「全部放行」。Rooty：「現在把鎖一把把裝回去。」

**4-1.** Policy for HQ: Sales (`10.50.0.0/25`) may reach the Servers subnet (`10.50.0.192/27`) only with HTTPS (TCP 443) and ICMP echo; everything else from Sales to Servers must be denied; Sales may still reach all other destinations. Eng is unrestricted. Write the named extended ACL, and state on which interface and in which direction you apply it. Explain why that is the best placement.

The current (broken) ACL is:

```text
ip access-list extended SALES-IN
 permit ip any any
 permit tcp 10.50.0.0 0.0.0.127 10.50.0.192 0.0.0.31 eq 443
 deny ip 10.50.0.0 0.0.0.127 10.50.0.192 0.0.0.31
```

What is wrong with it?

**4-2.** Study the exhibit.

```text
SW2# show port-security interface FastEthernet0/1
Port Security              : Enabled
Port Status                : Secure-shutdown
Violation Mode             : Shutdown
Aging Time                 : 0 mins
Aging Type                 : Absolute
SecureStatic Address Aging : Disabled
Maximum MAC Addresses      : 1
Total MAC Addresses        : 1
Configured MAC Addresses   : 0
Sticky MAC Addresses       : 1
Last Source Address:Vlan   : 000C.29AA.BB01:10
Security Violation Count   : 1
```

(a) What happened and what is the interface state in `show interfaces status`? (b) Give the two steps to restore the port manually. (c) Name the two other violation modes. Which one drops violating frames silently, without a log message and without incrementing the violation counter?

**4-3.** A rogue DHCP server was connected to `Fa0/5` (VLAN 10) and handed out `192.168.66.x` addresses. (a) Which DHCP snooping configuration prevents this, and which ports must be trusted? (b) What does DAI (Dynamic ARP Inspection) use as its source of truth, and what happens to the legitimate Servers (static IPs) in VLAN 30 if DAI is enabled there without any extra configuration?

**4-4.** Configure SSH on SW1 only (no Telnet) with domain `packetcity.local`, user `admin`, 2048-bit key and SSH version 2. The first attempt fails:

```text
Switch(config)# crypto key generate rsa modulus 2048
% Please define a hostname other than Switch.
```

What is the full ordered list of steps?

**驗收條件**
- 4-1：ACL 順序正確（先 permit 443、ICMP echo，再 deny，最後 permit ip any any）；套在 R1 `G0/0.10` inbound（靠近來源）；指出舊 ACL 的 `permit ip any any` 在最前面使後面全失效（top-down，first match）。
- 4-2：err-disabled、`no shutdown` 前先 `shutdown`；另外兩種模式是 `protect`、`restrict`；`protect` 不記 log 也不加計數。
- 4-3：`ip dhcp snooping`、`ip dhcp snooping vlan 10`，信任上行與 DHCP server 側 port（`ip dhcp snooping trust`）；DAI 看 DHCP snooping binding table，靜態 IP 主機沒有 binding 會被丟棄，需要 ARP ACL 或 trust。
- 4-4：hostname → ip domain-name → crypto key → ip ssh version 2 → username → line vty。

**提示**
- L1：ACL 是由上而下比對、命中即停；ACL 通常放在越靠近來源越好（extended）。
- L2：violation mode 三種：shutdown（預設）、restrict、protect。
- L3：`transport input ssh` 與 `login local` 一起用；key 需要 hostname 與 domain-name。

<!-- AI-ONLY -->
**標準答案**

4-1.
```
R1(config)# ip access-list extended SALES-IN
R1(config-ext-nacl)# permit tcp 10.50.0.0 0.0.0.127 10.50.0.192 0.0.0.31 eq 443
R1(config-ext-nacl)# permit icmp 10.50.0.0 0.0.0.127 10.50.0.192 0.0.0.31 echo
R1(config-ext-nacl)# deny ip 10.50.0.0 0.0.0.127 10.50.0.192 0.0.0.31
R1(config-ext-nacl)# permit ip any any
R1(config-ext-nacl)# exit
R1(config)# interface GigabitEthernet0/0.10
R1(config-subif)# ip access-group SALES-IN in
```
Wildcard 驗算：/25 → `0.0.0.127`，/27 → `0.0.0.31`。Extended ACL 放在**靠近來源**（Sales 的子介面 inbound），讓不該通過的封包最早被丟棄、不浪費頻寬。錯誤：`permit ip any any` 在最上面，第一條就命中所有封包，之後的 deny 永遠不會執行（隱含的 deny 與 top-down）。

註：Sales 對 Servers 的 DHCP／DNS 等其他流量被 `deny ip` 擋下，若 DNS 在 Servers 子網，需另開 UDP 53，這是 design 時要注意的點，本題不要求。

4-2. (a) Sales 埠 Fa0/1 出現第二個 MAC `000C.29AA.BB01`（違反 max 1，已有 sticky 一筆），violation mode shutdown → 進入 err-disabled，`show interfaces status` 顯示 `err-disabled`，Port Status `Secure-shutdown`。(b) 先移除違規設備，再在介面 `shutdown` → `no shutdown`。（或預先設 `errdisable recovery cause psecure-violation` 與 `errdisable recovery interval <sec>`。）(c) 其他兩種：`restrict`（丟棄違規封包、記 log、計數 +1）與 `protect`（只丟棄，不記 log、不計數）。`shutdown` 會進 err-disabled。

4-3. (a)
```
SW2(config)# ip dhcp snooping
SW2(config)# ip dhcp snooping vlan 10
SW2(config)# interface Port-channel1   ! uplink toward SW1 / R1, where the legitimate DHCP server lives
SW2(config-if)# ip dhcp snooping trust
```
信任的是通往合法 DHCP server 的 port（SW2 的上行 Po1，SW1 往 R1 的 Gi0/1 也要 trust）；使用者 port（含 Fa0/5）維持 untrusted，untrusted port 上的 DHCP Offer／Ack 會被丟棄。(b) DAI 用 **DHCP snooping binding table**（IP–MAC–VLAN–port）檢查 ARP；VLAN 30 的靜態 IP 主機沒有 binding，其 ARP 會被丟棄，必須加 `arp access-list` + `ip arp inspection filter ... vlan 30` 或把其 port 設 `ip arp inspection trust`。DAI 在 trunk／uplink 上也要 trust。

4-4.
```
Switch(config)# hostname SW1
SW1(config)# ip domain-name packetcity.local
SW1(config)# crypto key generate rsa modulus 2048
SW1(config)# ip ssh version 2
SW1(config)# username admin secret <password>
SW1(config)# line vty 0 15
SW1(config-line)# login local
SW1(config-line)# transport input ssh
```
還需 SVI IP 與 `ip default-gateway`（若遠端網段不同）。驗證：`show ip ssh`、從 PC `ssh -l admin <IP>`。

評分：4-1 必對；4-2、4-3、4-4 各至少對 2 小項。
<!-- /AI-ONLY -->

---

## 關卡 5：Automation Takeover & Final Gauntlet（ch08、ch12、ch13）

**故事：** 最後，Hex 想從 controller 偷走設備清單。Rooty：「看得懂資料、看得懂 API，再回答六個快問快答，你就能畢業了。」

A script calls the HQ controller and receives this reply:

```text
GET /api/v1/network-device HTTP/1.1
Host: controller.packetcity.example
X-Auth-Token: <token>

HTTP/1.1 200 OK
{
  "response": [
    {"hostname": "R1",  "managementIpAddress": "10.50.0.225", "reachabilityStatus": "Reachable",   "ports": ["G0/0","G0/1","G0/2"]},
    {"hostname": "SW2", "managementIpAddress": "10.50.0.227", "reachabilityStatus": "Unreachable", "ports": ["Fa0/1","Fa0/23"]}
  ],
  "version": "1.0"
}
```

**5-1.** (a) What are the JSON data types of `response`, `hostname`, and `ports`? (b) What is the value of `response[1].ports[1]`? (c) Which HTTP verb and CRUD operation does the request represent?

**5-2.** Name the HTTP verb for each CRUD operation: Create, Read, Update (replace), Delete. What does status code `401` mean, and what does `201` mean?

**5-3.** Classify each as Data, Control or Management plane: (a) OSPF building the routing table, (b) forwarding a packet out an interface, (c) SSH login to a switch, (d) an SNMP poll from a network management station, (e) an ACL permit or deny decision.

**Final Gauntlet.** Answer each question in one line.

1. What is the default HSRP priority, and what must be configured so that a recovered higher-priority router takes the active role back?
2. Which transport protocol and port does DNS use for a normal query? Which two ports does FTP use?
3. In a Cisco lightweight AP and WLC architecture, which protocol tunnels control and data between AP and WLC?
4. Which DSCP value is used for Expedited Forwarding (EF)?
5. Which Wi-Fi security protocol uses SAE instead of a pre-shared key handshake?
6. Which tool is agentless and uses YAML playbooks, and which uses HCL and a declarative state file?

**驗收條件**
- 5-1：`array`、`string`、`array`；`"Fa0/23"`；GET／Read。
- 5-2：POST、GET、PUT（或 PATCH 為部分更新）、DELETE；401 = unauthenticated／缺有效驗證，201 = Created。
- 5-3：(a) Control (b) Data (c) Management (d) Management (e) Data。
- Final Gauntlet：6 題至少答對 5 題。

**提示**
- L1：JSON 陣列用 `[]`，物件用 `{}`；索引從 0 開始。
- L2：REST 的 CRUD 對應 HTTP verb；401 與 403 不一樣。
- L3：快問快答每題只要一個關鍵字。

<!-- AI-ONLY -->
**標準答案**

5-1. (a) `response` 是 array（元素為 object）、`hostname` 是 string、`ports` 是 array。(b) `response[1]` 是 SW2，其 `ports[1]` 為 `"Fa0/23"`。(c) `GET` = Read。（`X-Auth-Token` header 在 DNA Center／Catalyst Center 是常見做法。）

5-2. Create=POST、Read=GET、Update=PUT（替換）／PATCH（部分更新，考試以 PUT 為主）、Delete=DELETE。`401 Unauthorized` = 缺少或無效的驗證；`403 Forbidden` = 已驗證但無權限（不同）；`201 Created` = 資源建立成功。`404` = 找不到資源。

5-3. (a) Control；(b) Data；(c) Management；(d) Management（SNMP、SSH、NTP、Syslog 都屬 management plane）；(e) Data（ACL 在轉送路徑上判定放行或丟棄）。

Final Gauntlet：
1. HSRP 預設 priority **100**；**HSRP 預設不 preempt**，原 active 恢復後不會自動搶回，需設 `standby preempt`。
2. DNS 一般查詢用 **UDP 53**（大回應或 zone transfer 用 TCP 53）；FTP 控制連線 **TCP 21**、資料連線 **TCP 20**（主動模式）。
3. **CAPWAP**（控制 UDP 5246、資料 UDP 5247）。
4. **DSCP 46**（EF，二進位 101110）。
5. **WPA3**（Personal 用 SAE，Simultaneous Authentication of Equals）。
6. **Ansible**（agentless、YAML playbook、push，預設用 SSH）；**Terraform**（HCL、declarative、state file、管理基礎設施，著重 provisioning）。

評分：5-1、5-2、5-3 各對 2 小項以上，且 Gauntlet 至少 5/6，Boss 通關。
<!-- /AI-ONLY -->

---

## 通關獎勵

5 關全過：+250 XP、徽章「封包城守護者（Packet City Guardian）」。Rooty：「現在去打模擬考吧，這次你有資格用 82% 當目標。」

## 來源

- 對照各章 lesson 與 `cheatsheet.md`；IOS 輸出為教學用的合理示意（部分行節錄），**未在實機執行**。
- Cisco IOS／IOS XE 文件（OSPF、DHCP relay、NAT、Port Security、DHCP Snooping、DAI、SSH）：https://www.cisco.com/c/en/us/support/index.html （未能開啟，依既有知識）
- IETF RFC 8259（JSON）、RFC 9110（HTTP Semantics，401／403／201）：https://www.rfc-editor.org/rfc/rfc8259 、https://www.rfc-editor.org/rfc/rfc9110 （依既有知識與 ch13 查核結果）
- CAPWAP RFC 5415（控制 UDP 5246、資料 UDP 5247；本輪已搜尋確認）：https://www.rfc-editor.org/rfc/rfc5415
- RFC 5952（IPv6 文字表示法，`::` 不縮單一 0 欄位；本輪已搜尋確認）：https://www.rfc-editor.org/rfc/rfc5952
- Cisco Catalyst Port Security 設定指南（protect 不送 syslog／SNMP、不增加 violation counter；restrict 會；shutdown 為預設）：https://www.cisco.com/c/en/us/td/docs/switches/lan/catalyst2960l/software/15-2_7_e/configuration_guide/sec/b_1527e_security_2960l_cg/port_security.html （本輪搜尋確認）
- EtherChannel：PAgP 與 LACP 不互通（Cisco EtherChannel 設定指南，本輪搜尋確認）：https://www.cisco.com/c/en/us/td/docs/switches/lan/catalyst6500/ios/15-4SY/config_guide/sup6T/15_3_sy_swcg_6T/etherchannel.pdf
- OSPF `default-information originate` 預設產生 E2、metric 1（社群與教學文章對照，非 Cisco 官方頁）：https://study-ccna.com/ospf-default-information-originate/
- 其餘（DHCP relay、NAT、DHCP Snooping、DAI、SSH 的 IOS 輸出與錯誤訊息、HSRP、DSCP、SAE）依既有知識與各章查核結果，本輪未逐條在 Cisco 文件驗證。
