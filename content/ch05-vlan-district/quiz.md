---
id: ch05-quiz
chapter: ch05-vlan-district
questions: 15
pass: 80%
xp: 50
---

# 第 5 章測驗：VLAN 住宅區（Dr. Dot 主考）

> Dr. Dot：「題目與選項一律英文，這是考場的規矩。解析才是中文。選兩個的題目會明寫 Choose two。」

### Q1 [vlan-basics] [1]
On a new Cisco switch, you enter `switchport access vlan 50` on interface Fa0/5. VLAN 50 has never been created. What happens?

A. The command is rejected with an error message.
B. The switch creates VLAN 50 automatically and assigns Fa0/5 to it.
C. Fa0/5 is disabled until VLAN 50 is created.
D. Fa0/5 stays in VLAN 1 and VLAN 50 is not created.

<!-- AI-ONLY -->
答案：B
中文大意：對一個不存在的 VLAN 指派 access 埠，會發生什麼事？
解析：交換器會顯示 `% Access VLAN does not exist. Creating vlan 50` 並自動建立 VLAN 50（預設名稱 VLAN0050），埠進入該 VLAN。A、C、D 都不是 IOS 行為。注意相反情況：建立 SVI 時不會自動建立 VLAN。
<!-- /AI-ONLY -->

### Q2 [show-vlan] [1]
You create VLANs 10, 20, and 30 on a new Cisco switch and assign no ports to them. How many VLANs are displayed by `show vlan brief`?

A. 3
B. 4
C. 8
D. 10

<!-- AI-ONLY -->
答案：C
中文大意：新交換器上建立 VLAN 10、20、30 後，`show vlan brief` 會列出幾個 VLAN？
解析：預設就存在且不可刪除的 VLAN 有 1 與 1002–1005（共 5 個），再加上新建的 3 個 = 8 個。A 忘了預設 VLAN；B、D 無依據。
<!-- /AI-ONLY -->

### Q3 [broadcast-domain] [2]
Refer to the exhibit. SW1 has the following access-port assignments, and R1 connects to SW1 through access ports.

```
VLAN 10:  PC1, PC2, R1 Gi0/0
VLAN 20:  PC3, PC4, PC5, R1 Gi0/1
```

PC3 sends a broadcast frame (destination MAC FFFF.FFFF.FFFF). Besides the switch, how many other devices receive the frame?

A. 3
B. 4
C. 6
D. 8

<!-- AI-ONLY -->
答案：A
中文大意：PC3 送出廣播，除了交換器之外還有幾台設備會收到？
解析：交換器只把廣播洪水式轉發到「同一個 VLAN」的其他埠：VLAN 20 的 PC4、PC5、R1 Gi0/1 = 3 台；路由器收到後不會轉發。VLAN 10 的設備收不到。B 把 PC3 自己算進去（或多算 R1 Gi0/0）；C、D 是把兩個 VLAN 都算進去。
<!-- /AI-ONLY -->

### Q4 [dot1q] [2]
Which field of the 802.1Q tag identifies the VLAN to which a frame belongs, and how long is it?

A. TPID, 16 bits
B. PCP, 3 bits
C. VID, 12 bits
D. DEI, 1 bit

<!-- AI-ONLY -->
答案：C
中文大意：802.1Q tag 哪個欄位標示 VLAN，長度為何？
解析：VID（VLAN ID）12 bits，可用範圍 1–4094（0 與 4095 保留）。TPID 固定為 0x8100，用來標示這是 802.1Q frame；PCP 用於 CoS 優先權；DEI 標記壅塞時可丟棄的 frame。整個 tag 共 4 bytes。
<!-- /AI-ONLY -->

### Q5 [native-vlan] [2]
Which command causes frames in VLAN 44 to be sent without an 802.1Q tag out of trunk interface Fa0/7?

A. `switchport trunk allowed vlan 44`
B. `switchport trunk native vlan 44`
C. `encapsulation dot1q 44`
D. `switchport access vlan 44`

<!-- AI-ONLY -->
答案：B
中文大意：哪個指令讓 VLAN 44 的 frame 在 trunk 上以 untagged 送出？
解析：native VLAN 的 frame 在 dot1q trunk 上不加 tag，所以要把 VLAN 44 設成 native VLAN。A 只決定允許哪些 VLAN；C 是路由器子介面的指令；D 是把埠設成 access，不是 trunk。
<!-- /AI-ONLY -->

### Q6 [trunk-allowed] [2]
A trunk interface currently allows VLANs 10 and 30. An engineer enters the following command on that interface:

```
SW1(config-if)# switchport trunk allowed vlan 20
```

Which VLANs are allowed on the trunk after the command?

A. 10, 20, and 30
B. 20 only
C. 1 through 4094
D. 10 and 30 only

<!-- AI-ONLY -->
答案：B
中文大意：原本允許 10、30，下 `allowed vlan 20`（沒有 add）之後會允許哪些 VLAN？
解析：沒有 `add` 的指令是「取代」整份清單，所以只剩 VLAN 20。要保留原本的 VLAN 要用 `switchport trunk allowed vlan add 20`。A 是 add 的結果；C 是 `all` 的結果；D 是指令沒生效。
<!-- /AI-ONLY -->

### Q7 [show-trunk] [3]
Refer to the exhibit. Hosts in VLAN 30 behind SW1 cannot reach the router through SW2.

```
SW2# show interfaces trunk
Port        Mode         Encapsulation  Status        Native vlan
Gi0/1       on           802.1q         trunking      1001

Port        Vlans allowed on trunk
Gi0/1       10,20,30

Port        Vlans allowed and active in management domain
Gi0/1       10,20

Port        Vlans in spanning tree forwarding state and not pruned
Gi0/1       10,20
```

What is the most likely cause, and what is the fix?

A. The native VLAN is wrong; configure `switchport trunk native vlan 1` on SW2.
B. VLAN 30 does not exist on SW2; create it with the `vlan 30` command.
C. The trunk is in the wrong mode; configure `switchport mode dynamic auto`.
D. VLAN 30 is in the pruned list; use `switchport trunk allowed vlan all`.

<!-- AI-ONLY -->
答案：B
中文大意：VLAN 30 在 SW2 的 trunk 上被允許，但 VLAN 30 的主機仍無法通過，原因與修法？
解析：「allowed on trunk」有 30，但「allowed and active」沒有 30，代表 SW2 本機沒有建立 VLAN 30（它沒有任何 VLAN 30 的 access 埠，所以也沒被自動建立）。補 `vlan 30` 即可。A 錯：native VLAN 不是根因；C 錯：Mode on 是手動 trunk，正常；D 錯：允許清單本來就有 30。
<!-- /AI-ONLY -->

### Q8 [roas-native] [2]
Which two configurations allow a router in a router-on-a-stick design to handle untagged native VLAN 10 traffic? (Choose two. Each answer is a complete solution.)

A. `interface g0/0.10` followed by `encapsulation dot1q 10 native`
B. `interface g0/0.10` followed by `switchport trunk native vlan 10`
C. Configure the IP address for VLAN 10 directly on physical interface g0/0 with no `encapsulation` command
D. `interface g0/0.10` followed by `encapsulation isl 10`
E. `interface g0/0` followed by `switchport mode trunk`

<!-- AI-ONLY -->
答案：A、C
中文大意：（選兩個）在 router-on-a-stick 上，路由器要處理 native VLAN 10 的 untagged 流量，哪兩種做法正確？
解析：路由器處理 native VLAN 有兩種方法：子介面加 `encapsulation dot1q 10 native`，或把 IP 直接設在實體介面（不需要 encapsulation 指令）。B、E 是交換器指令，路由器不能用；D 是 ISL，無關。兩種方法都需要交換器 trunk 的 native VLAN 也設成 10。
<!-- /AI-ONLY -->

### Q9 [roas-config] [3]
Refer to the exhibit. VLAN 20 hosts use 10.0.0.126 as their default gateway but cannot ping it. The trunk on the switch allows VLAN 20.

```
R1# show running-config | section interface
interface GigabitEthernet0/0
 no ip address
 no shutdown
!
interface GigabitEthernet0/0.20
 encapsulation dot1Q 30
 ip address 10.0.0.126 255.255.255.192
```

What is the cause?

A. The physical interface must have an IP address.
B. The subinterface number must be higher than the VLAN ID.
C. The subinterface is configured for VLAN 30 instead of VLAN 20.
D. The subinterface is missing the `native` keyword.

<!-- AI-ONLY -->
答案：C
中文大意：VLAN 20 的主機 ping 不到 gateway 10.0.0.126，原因為何？
解析：`encapsulation dot1Q` 後面的數字才是子介面處理的 VLAN ID；子介面編號 `.20` 只是名稱（不一定要相同，但建議一致）。這裡 `.20` 卻設成 `dot1Q 30`，所以帶 VLAN 20 tag 的 frame 沒有子介面處理。A 錯：實體介面不需要 IP；B 錯：沒有這種規定；D 錯：native 只在要處理 untagged 流量時才用。
<!-- /AI-ONLY -->

### Q10 [svi] [2]
An engineer creates an SVI for VLAN 225, assigns an IP address, and enters `no shutdown`. The interface remains down/down. Which two conditions could be the cause? (Choose two.)

A. VLAN 225 does not exist on the switch.
B. The command `switchport mode trunk` was not entered on the SVI.
C. No access port in VLAN 225 is up/up and no up/up trunk allows VLAN 225.
D. The command `switchport access vlan 225` was not entered on the SVI.

<!-- AI-ONLY -->
答案：A、C
中文大意：（選兩個）VLAN 225 的 SVI 一直是 down/down，可能原因？
解析：SVI 要 up/up，必須：VLAN 存在於交換器、VLAN 內至少有一個 up/up 的 access 埠或允許該 VLAN 的 up/up trunk、VLAN 沒被 shutdown、SVI 自己 no shutdown。B、D 是實體埠的指令，SVI 上不需要也不能這樣下。
<!-- /AI-ONLY -->

### Q11 [layer3-switch] [3]
A network engineer configures SVIs for VLANs 10, 20, and 30 on a Layer 3 switch. Each SVI is up/up and each host uses its SVI address as default gateway. Hosts in different VLANs still cannot communicate, and the routing table of the switch is empty. Which command is missing?

A. `no switchport` on each SVI
B. `ip routing` in global configuration mode
C. `switchport mode trunk` on the uplink
D. `ip default-gateway` in global configuration mode

<!-- AI-ONLY -->
答案：B
中文大意：L3 交換器三個 SVI 都 up/up，但 VLAN 之間不通，路由表是空的，缺什麼？
解析：Layer 3 交換器預設不建立路由表，需要全域指令 `ip routing` 才會路由。A 是把「實體埠」改成 routed port 的指令（SVI 不用）；C 與 inter-VLAN routing 的 SVI 無關；D 是 Layer 2 交換器自己用來管理的 gateway，不會讓交換器路由。
<!-- /AI-ONLY -->

### Q12 [dtp] [2]
Refer to the exhibit.

```
SW1# show interfaces gigabitEthernet 0/1 switchport
Name: Gi0/1
Switchport: Enabled
Administrative Mode: dynamic desirable
Operational Mode: static access
Negotiation of Trunking: On
```

Which two conditions could explain why SW1 did not form a trunk? (Choose two.)

A. The neighbor interface is configured with `switchport mode access`.
B. The neighbor interface is configured with `switchport mode dynamic auto`.
C. The connected device is an end host or a router, which does not negotiate DTP trunks.
D. The neighbor interface is configured with `switchport mode trunk`.

<!-- AI-ONLY -->
答案：A、C
中文大意：（選兩個）SW1 是 dynamic desirable，卻沒有形成 trunk，可能原因？
解析：desirable 會對 trunk、desirable、auto 的對端形成 trunk，所以 B、D 會成功形成 trunk，不是原因。對端是 access（A），或對端是 PC／路由器這類不協商 DTP 的設備（C），都不會形成 trunk，Operational Mode 為 static access。這也是為什麼 router-on-a-stick 的交換器端必須手動 `switchport mode trunk`。
<!-- /AI-ONLY -->

### Q13 [vtp] [2]
Which two actions reset the VTP configuration revision number of a switch to 0? (Choose two. Each answer is a complete solution.)

A. Change the VTP domain name to a name that is not in use.
B. Configure `vtp mode server`.
C. Configure `vtp mode transparent`.
D. Enter the `vtp reset` command.
E. Add a new VLAN.

<!-- AI-ONLY -->
答案：A、C
中文大意：（選兩個）哪兩個動作可以把 VTP revision number 歸零？
解析：改成未使用的 domain 名稱，或改成 transparent 模式，revision 都會歸零；接入舊交換器前先這樣做，才不會用高 revision 蓋掉現網的 VLAN 資料庫。B 只是切回預設模式，不保證歸零；D 沒有這個指令；E 會讓 revision 加 1。
<!-- /AI-ONLY -->

### Q14 [cdp] [3]
Refer to the exhibit.

```
R1# show cdp neighbors
Capability Codes: R - Router, T - Trans Bridge, B - Source Route Bridge
                  S - Switch, H - Host, I - IGMP, r - Repeater

Device ID        Local Intrfce     Holdtme    Capability  Platform  Port ID
SW1              Gig 0/0           150              S I   WS-C2960  Gig 0/3
R2               Gig 0/1           170              R B   CISCO2911 Gig 0/0
```

Which interface on SW1 is connected to R1, and which command shows the IP address of R2?

A. Gi0/0 on SW1; `show cdp neighbors`
B. Gi0/3 on SW1; `show cdp neighbors detail`
C. Gi0/1 on R1; `show cdp interface`
D. Gi0/3 on SW1; `show cdp traffic`

<!-- AI-ONLY -->
答案：B
中文大意：SW1 的哪個介面接到 R1？哪個指令可以看到 R2 的 IP？
解析：Local Intrfce 是 R1 自己的介面（Gig 0/0），Port ID 是鄰居 SW1 的介面（Gig 0/3），所以答案是 SW1 的 Gi0/3。IP 位址與軟體版本只在 `show cdp neighbors detail`（或 `show cdp entry R2`）看得到；`show cdp neighbors` 不顯示 IP，`show cdp interface` 只顯示介面的 CDP 狀態與計時器，`show cdp traffic` 只顯示收發的封包數量。
<!-- /AI-ONLY -->

### Q15 [lldp] [2]
Which two statements about LLDP are true? (Choose two.)

A. LLDP is a Cisco-proprietary protocol.
B. LLDP advertisements are sent every 30 seconds by default.
C. On an interface, LLDP transmit and receive must be enabled separately.
D. LLDP can display the VTP domain of a neighbor.
E. LLDP is enabled by default on Cisco devices and uses a 180-second hold time.

<!-- AI-ONLY -->
答案：B、C
中文大意：（選兩個）關於 LLDP 哪兩項正確？
解析：LLDP 預設每 30 秒送一次、hold time 120 秒；介面層級要分別用 `lldp transmit` 與 `lldp receive`。A 錯：LLDP 是 IEEE 802.1AB 業界標準；D 錯：VTP 資訊只有 Cisco 私有的 CDP 能顯示；E 錯：Cisco 設備上 LLDP 通常預設關閉，180 秒是 CDP 的 hold time。
<!-- /AI-ONLY -->
