---
id: ch05-quiz
title: VLAN 住宅區 章節測驗
chapter: ch05-vlan-district
questions: 15
pass: 80%
xp: 50
---

# 第 5 章測驗：VLAN 住宅區（Dr. Dot 主考）

> Dr. Dot：「題目與選項一律英文，這是考場的規矩。解析才是中文。標示 Choose two 的題目要兩個都對才算對。」
> 通過標準：80% 以上（15 題中答對 12 題）。第 15 題是 DTP 背景題，DTP／VTP 不在 CCNA 200-301 v1.1 考綱明列範圍，其餘題目才是考試重心。

---

### Q1 [vlan-basics] [難度 1]
On a new Cisco switch, you enter `switchport access vlan 50` on interface Fa0/5. VLAN 50 has never been created. What happens?

A. The command is rejected with an error message.
B. The switch creates VLAN 50 automatically and assigns Fa0/5 to it.
C. Fa0/5 is disabled until VLAN 50 is created.
D. Fa0/5 stays in VLAN 1 and VLAN 50 is not created.

<!-- AI-ONLY -->
答案：B
中文大意：對一個不存在的 VLAN 指派 access 埠，會發生什麼事？
解析：Catalyst 交換器會自動建立 VLAN 50（預設名稱 VLAN0050）並把 Fa0/5 放進去，常見提示為 `% Access VLAN does not exist. Creating vlan 50`（確切訊息以實機為準）。A、C、D 都不是 IOS 行為。相反的情況要記住：建立 SVI 時不會自動建立 VLAN。
<!-- /AI-ONLY -->

### Q2 [show-vlan] [難度 1]
An engineer creates VLANs 10, 20, and 30 on a new Cisco Catalyst switch and assigns no ports to them. How many VLANs are listed by `show vlan brief`?

A. 3
B. 4
C. 8
D. 1005

<!-- AI-ONLY -->
答案：C
中文大意：新交換器建立 VLAN 10、20、30 後，`show vlan brief` 列出幾個 VLAN？
解析：預設就存在的 VLAN 有 1 與 1002–1005（fddi-default、token-ring-default、fddinet-default、trnet-default），共 5 個，再加上新建的 3 個，共 8 個。A 忽略預設 VLAN；B 只加了 VLAN 1；D 是 normal range 的上限，不是顯示數量。
<!-- /AI-ONLY -->

### Q3 [broadcast-domain] [難度 2]
Refer to the exhibit. SW1 has these access-port assignments. R1 connects to SW1 through two access ports.

```
VLAN 10:  PC1, PC2, R1 Gi0/0
VLAN 20:  PC3, PC4, PC5, R1 Gi0/1
```

PC3 sends a broadcast frame (destination MAC FFFF.FFFF.FFFF). Besides the switch, how many other devices receive the frame?

A. 8
B. 6
C. 3
D. 4

<!-- AI-ONLY -->
答案：C
中文大意：PC3 送出廣播，除了交換器之外還有幾台設備（介面）會收到？
解析：交換器只把廣播洪水式（flood）轉發給「同一個 VLAN」的其他埠：VLAN 20 的 PC4、PC5、R1 Gi0/1，共 3 個；路由器不會把 Layer 2 廣播轉發出去。VLAN 10 的設備收不到。D 多算了 PC3 自己；A、B 把兩個 VLAN 都算進去。
<!-- /AI-ONLY -->

### Q4 [dot1q] [難度 2]
Which field of the IEEE 802.1Q tag identifies the VLAN to which a frame belongs, and how long is the field?

A. VID, 12 bits
B. TPID, 16 bits
C. PCP, 3 bits
D. DEI, 1 bit

<!-- AI-ONLY -->
答案：A
中文大意：802.1Q tag 的哪個欄位標示 VLAN，長度多少？
解析：VID（VLAN ID）12 bits，可用範圍 1–4094（0 與 4095 保留）。TPID 固定為 0x8100，只用來標示「這是 802.1Q frame」；PCP 是 CoS 優先權；DEI 標記壅塞時可丟棄的 frame。整個 tag 共 4 bytes，插在 Source MAC 與 Type/Length 之間。
<!-- /AI-ONLY -->

### Q5 [native-vlan] [難度 2]
Which command causes frames in VLAN 44 to be sent without an 802.1Q tag out of trunk interface Fa0/7?

A. `switchport trunk allowed vlan 44`
B. `switchport trunk native vlan 44`
C. `encapsulation dot1q 44`
D. `switchport access vlan 44`

<!-- AI-ONLY -->
答案：B
中文大意：哪個指令讓 VLAN 44 的 frame 在 trunk 上以 untagged 送出？
解析：native VLAN 的 frame 在 dot1q trunk 上不加 tag，所以要把 VLAN 44 設為該 trunk 的 native VLAN。A 只決定允許哪些 VLAN 通過；C 是路由器子介面的指令；D 是 access 埠的指令，不是 trunk。
<!-- /AI-ONLY -->

### Q6 [trunk-allowed] [難度 2]
A trunk interface currently allows VLANs 10 and 30. An engineer enters this command on the interface:

```
SW1(config-if)# switchport trunk allowed vlan 20
```

Which VLANs does the trunk allow after the command?

A. 10, 20, and 30
B. 1 through 4094
C. 10 and 30 only
D. 20 only

<!-- AI-ONLY -->
答案：D
中文大意：原本允許 10、30，下 `allowed vlan 20`（沒有 `add`）後會允許哪些 VLAN？
解析：沒有 `add` 的指令是「取代」整份清單，所以只剩 VLAN 20。要保留原本的 VLAN 必須用 `switchport trunk allowed vlan add 20`。A 是用了 `add` 的結果；B 是 `all`（預設值）的結果；C 是指令沒生效。
<!-- /AI-ONLY -->

### Q7 [show-trunk] [難度 3]
Refer to the exhibit. Hosts in VLAN 30 behind SW1 cannot reach the router through SW2.

```
SW2# show interfaces trunk
Port        Mode             Encapsulation  Status        Native vlan
Gi0/1       on               802.1q         trunking      1001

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
D. VLAN 30 is pruned; configure `switchport trunk allowed vlan all`.

<!-- AI-ONLY -->
答案：B
中文大意：VLAN 30 在 SW2 的 trunk 上被允許，但 VLAN 30 的主機仍不通，原因與修法？
解析：「allowed on trunk」有 30，但「allowed and active」沒有 30，代表 SW2 本機沒有建立 VLAN 30（SW2 沒有 VLAN 30 的 access 埠，所以也沒被自動建立）。補 `vlan 30` 即可。A 錯：native VLAN 1001 只要兩端一致就沒問題，且不是 VLAN 30 不通的原因；C 錯：Mode on 是手動 trunk，正常；D 錯：允許清單本來就有 30，問題在 active。
<!-- /AI-ONLY -->

### Q8 [native-mismatch] [難度 3]
Refer to the exhibit. Users report that traffic in some VLANs behaves strangely across the SW1-SW2 link, although both switches show the trunk as up. This message appears on SW1:

```
SW1# show interfaces trunk
Port        Mode             Encapsulation  Status        Native vlan
Gi0/1       on               802.1q         trunking      1

SW2# show interfaces trunk
Port        Mode             Encapsulation  Status        Native vlan
Gi0/1       on               802.1q         trunking      99

%CDP-4-NATIVE_VLAN_MISMATCH: Native VLAN mismatch discovered on GigabitEthernet0/1 (1), with SW2 GigabitEthernet0/1 (99).
```

Which statement describes the problem and the correct fix?

A. The native VLAN differs on the two ends; configure the same native VLAN on both trunk ports.
B. The trunk encapsulation differs on the two ends; configure `switchport trunk encapsulation dot1q` on SW2.
C. The allowed VLAN lists differ; configure `switchport trunk allowed vlan all` on SW2.
D. DTP negotiation failed; configure `switchport mode dynamic desirable` on both ports.

<!-- AI-ONLY -->
答案：A
中文大意：trunk 狀態 up，但跨交換器的流量怪怪的，CDP 報訊息，問題與修法？
解析：SW1 的 native VLAN 是 1，SW2 是 99，兩端不一致（CDP 的 log 也指出 mismatch）。native VLAN 的 frame 以 untagged 送出，對端會把 untagged frame 放進「自己的」native VLAN，造成 frame 進錯 VLAN；trunk 通常仍然是 up。修法是兩端設成同一個 native VLAN（例如兩端都 `switchport trunk native vlan 99`）。B：兩端輸出都是 802.1q；C：輸出沒有 allowed 清單不一致的證據；D：Mode 都是 on，與 DTP 無關。（log 訊息的確切格式以實機為準。）
<!-- /AI-ONLY -->

### Q9 [roas-native] [難度 2]
Which two configurations allow a router-on-a-stick router to handle untagged native VLAN 10 traffic? (Choose two. Each answer is a complete solution.)

A. Subinterface `g0/0.10` with `encapsulation dot1q 10 native`
B. Subinterface `g0/0.10` with `switchport trunk native vlan 10`
C. `encapsulation isl 10` on subinterface `g0/0.10`
D. `switchport mode trunk` on physical interface `g0/0`
E. The IP address for VLAN 10 configured directly on physical interface `g0/0`, with no `encapsulation` command

<!-- AI-ONLY -->
答案：A、E
中文大意：（選兩個）router-on-a-stick 上，路由器要處理 native VLAN 10 的 untagged 流量，哪兩種做法正確？
解析：路由器處理 native VLAN 有兩種方法：子介面加 `encapsulation dot1q 10 native`，或把 IP 直接設在實體介面（不用 `encapsulation`）。B、D 是交換器的指令，路由器介面沒有；C 是 ISL，與 native VLAN 無關。兩種方法都需要交換器 trunk 的 native VLAN 也設成 10。
<!-- /AI-ONLY -->

### Q10 [roas-config] [難度 3]
Refer to the exhibit. VLAN 20 hosts use 10.0.0.126 as their default gateway but cannot ping it. The switch trunk allows VLAN 20.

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
解析：`encapsulation dot1Q` 後面的數字才是子介面處理的 VLAN ID；子介面編號 `.20` 只是名稱（建議與 VLAN ID 一致，但不強制）。這裡 `.20` 卻設成 `dot1Q 30`，帶 VLAN 20 tag 的 frame 沒有子介面處理。A 錯：實體介面不需要 IP；B 錯：沒有這種規定；D 錯：`native` 只在要處理 untagged 流量時才用。
<!-- /AI-ONLY -->

### Q11 [svi] [難度 2]
An engineer creates an SVI for VLAN 225 on a Layer 3 switch, assigns an IP address, and enters `no shutdown`. The interface stays down/down. Which two conditions could cause this? (Choose two.)

A. The command `switchport mode trunk` was not entered on the SVI.
B. VLAN 225 does not exist on the switch.
C. The command `switchport access vlan 225` was not entered on the SVI.
D. No access port in VLAN 225 is up, and no up trunk carries VLAN 225.

<!-- AI-ONLY -->
答案：B、D
中文大意：（選兩個）VLAN 225 的 SVI 一直是 down/down，可能原因？
解析：SVI 要 up/up，VLAN 必須存在於交換器；VLAN 內至少要有一個 up 的 access 埠或承載該 VLAN 且 up 的 trunk（autostate）；VLAN 本身不能被 shutdown；SVI 也不能是 administratively down。A、C 是實體交換埠的指令，SVI 不是交換埠，不需要也不能這樣設。
<!-- /AI-ONLY -->

### Q12 [layer3-switch] [難度 3]
A network engineer configures SVIs for VLANs 10, 20, and 30 on a multilayer switch. Each SVI is up/up, and each host uses its SVI address as its default gateway. Hosts in different VLANs cannot communicate, and `show ip route` on the switch shows no routes. Which command is missing?

A. `no switchport` on each SVI
B. `switchport mode trunk` on the uplink
C. `ip default-gateway` in global configuration mode
D. `ip routing` in global configuration mode

<!-- AI-ONLY -->
答案：D
中文大意：L3 交換器三個 SVI 都 up/up，但 VLAN 之間不通、路由表是空的，缺什麼？
解析：multilayer switch 需要全域指令 `ip routing` 才會建立路由表並做 Layer 3 轉送。A：`no switchport` 是把「實體埠」改成 routed port 用的，SVI 不需要；B 與 SVI 路由無關；C 是 Layer 2 交換器管理用的 gateway，不會讓交換器路由。
<!-- /AI-ONLY -->

### Q13 [cdp] [難度 3]
Refer to the exhibit.

```
R1# show cdp neighbors
Capability Codes: R - Router, T - Trans Bridge, B - Source Route Bridge
                  S - Switch, H - Host, I - IGMP, r - Repeater, P - Phone,
                  D - Remote, C - CVTA, M - Two-port Mac Relay

Device ID        Local Intrfce     Holdtme    Capability  Platform  Port ID
SW1              Gig 0/0           156              S I   WS-C2960- Gig 0/3
R2               Gig 0/1           150            R B S I CISCO2911/K Gig 0/0
```

Which interface on SW1 is connected to R1, and which command displays the IP address of R2?

A. Gi0/0 on SW1; `show cdp neighbors`
B. Gi0/3 on SW1; `show cdp neighbors detail`
C. Gi0/0 on SW1; `show cdp traffic`
D. Gi0/3 on SW1; `show cdp interface`

<!-- AI-ONLY -->
答案：B
中文大意：SW1 的哪個介面接到 R1？哪個指令可以看到 R2 的 IP？
解析：Local Intrfce 是 R1 自己的介面（Gig 0/0），Port ID 是鄰居 SW1 的介面（Gig 0/3），所以接 R1 的是 SW1 的 Gi0/3。IP 位址與軟體版本只在 `show cdp neighbors detail`（或 `show cdp entry R2`）看得到；`show cdp neighbors` 不顯示 IP；`show cdp interface` 只顯示各介面的 CDP 狀態與計時器；`show cdp traffic` 只顯示收發的 CDP 封包計數。
<!-- /AI-ONLY -->

### Q14 [cdp-lldp] [難度 2]
Which two statements about CDP and LLDP on Cisco IOS devices are true? (Choose two.)

A. CDP is enabled by default and LLDP is disabled by default.
B. `show cdp neighbors` displays the IP address and IOS version of each neighbor.
C. LLDP is a Cisco-proprietary protocol and can display the VTP domain of a neighbor.
D. CDP and LLDP messages are forwarded by switches to all devices in the same VLAN.
E. LLDP transmit and receive are controlled by separate interface commands, `lldp transmit` and `lldp receive`.

<!-- AI-ONLY -->
答案：A、E
中文大意：（選兩個）關於 Cisco IOS 上的 CDP 與 LLDP，哪兩項正確？
解析：Cisco 設備上 CDP 預設啟用、LLDP 預設關閉（要用 `lldp run` 開啟）；LLDP 在介面層級用 `lldp transmit` 與 `lldp receive` 分別控制收送，CDP 則是一個 `cdp enable`。B 錯：IP 與版本要 `detail`；C 錯：LLDP 是 IEEE 802.1AB 業界標準，VTP 資訊是 CDP 才有；D 錯：兩者都是只與直接相連鄰居交換、不轉發。補充：預設計時器 CDP 60 秒／hold 180 秒，LLDP 30 秒／hold 120 秒。
<!-- /AI-ONLY -->

### Q15 [dtp-background] [難度 2]
（Background question: DTP is not listed in the CCNA 200-301 v1.1 exam topics, but it explains unexpected trunk results.）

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
C. The neighbor is an end host or a router, which does not negotiate DTP.
D. The neighbor interface is configured with `switchport mode trunk`.

<!-- AI-ONLY -->
答案：A、C
中文大意：（選兩個）SW1 設為 dynamic desirable，卻沒有形成 trunk，可能原因？（背景題）
解析：desirable 遇到對端 trunk、desirable、auto 都會形成 trunk，所以 B、D 不是原因。對端是 access（A），或對端是 PC／路由器這類不講 DTP 的設備（C），都不會形成 trunk，Operational Mode 為 static access。這也是為什麼 router-on-a-stick 的交換器端必須手動 `switchport mode trunk`。DTP 是 Cisco 私有協定，不在 v1.1 考綱明列範圍。
<!-- /AI-ONLY -->

---

## 評分與補考

- 12 題以上（80%）通過，獲得 50 XP。未通過：列出弱點 tag（例如 `native-mismatch`、`show-trunk`），回頭複習對應 lesson，再用換過數字或情境的題目重考。
- 多選題要全對才算對，但部分對時指出「你抓到了其中幾個」。

## 來源

- 題目事實均與本章 lesson 01–10 及其 `## 來源` 一致；考綱 2.1／2.2／2.3 的編號與 DTP／VTP 不在 v1.1 考綱：https://learningcontent.cisco.com/documents/200-301-CCNA-v1.0.pdf （經 WebSearch 摘要確認，頁面本身未能直接開啟）
- LLDP 預設 30 秒／hold 120 秒、CDP 60／180：Cisco Community 的指令說明輸出討論 https://community.cisco.com/t5/switching/lldp-time-to-live-ttl-timers/m-p/5250389 與 lesson 09／10 所列 Cisco 文件（皆為二手或搜尋摘要，以官方文件為準）。
