---
id: ch14-exam-a
chapter: ch14
type: mock-exam-bank
bank: A
questions: 55
time_limit_min: 90
pass_score: 82
status: draft
domains:
  fundamentals: 11
  network-access: 11
  ip-connectivity: 14
  ip-services: 5
  security: 8
  automation: 6
---

# 第 14 章模擬考題庫 A（CCNA 200-301）

共 55 題。題幹、選項、CLI 輸出一律英文；解析與中文大意為繁體中文，位於 `AI-ONLY` 區塊。每題只有一個最佳答案，除非題目明寫 "Choose two."（選兩個，全對才算對）。

## 領域配比

題庫 A + 題庫 B 合併後（100+ 題）的目標權重：Fundamentals 20%、Network Access 20%、IP Connectivity 25%、IP Services 10%、Security 15%、Automation 10%。題庫 A 為 55 題：

| Domain | 題數 | 目標比例 |
|---|---|---|
| Fundamentals | 11 | 20% |
| Network Access | 11 | 20% |
| IP Connectivity | 14 | 25% |
| IP Services | 5 | 10% |
| Security | 8 | 15% |
| Automation | 6 | 10% |

## 題號對照

| Q 編號 | Domain | 涵蓋章節 |
|---|---|---|
| Q1–Q11 | Fundamentals | ch01、ch02、ch04、ch08、ch12 |
| Q12–Q22 | Network Access | ch05、ch06、ch12 |
| Q23–Q36 | IP Connectivity | ch03、ch07、ch08 |
| Q37–Q41 | IP Services | ch10 |
| Q42–Q49 | Security | ch09、ch11、ch12 |
| Q50–Q55 | Automation | ch13 |

統計：選兩個題 11 題（Q2、Q6、Q8、Q9、Q16、Q21、Q26、Q40、Q47、Q51、Q54）；CLI 輸出／設定／情境題 30 題以上（下限 12 題）。

---

## Domain 1：Fundamentals（Q1–Q11）

### Q1 [mac-table] [難度 2]
Refer to the exhibit.

```
SW1# show mac address-table dynamic
          Mac Address Table
-------------------------------------------
Vlan    Mac Address       Type        Ports
----    -----------       --------    -----
  10    0050.7966.6801    DYNAMIC     Gi0/1
  10    0050.7966.6802    DYNAMIC     Gi0/2
  10    0050.7966.6803    DYNAMIC     Gi0/3
  20    0050.7966.6804    DYNAMIC     Gi0/4

SW1# show interfaces trunk

Port        Mode         Encapsulation  Status        Native vlan
Gi0/24      on           802.1q         trunking      1

Port        Vlans allowed on trunk
Gi0/24      1-4094

Port        Vlans allowed and active in management domain
Gi0/24      1,10,20
```

Gi0/1, Gi0/2 and Gi0/3 are access ports in VLAN 10, Gi0/4 is an access port in VLAN 20, and Gi0/24 is the trunk shown above (all VLANs allowed). A frame in VLAN 10 arrives on Gi0/1 with source MAC 0050.7966.6801 and destination MAC 0050.7966.6899. Out of which interfaces does SW1 send the frame?

A. Gi0/2, Gi0/3 and Gi0/24 only
B. Gi0/2, Gi0/3, Gi0/4 and Gi0/24
C. Gi0/1, Gi0/2, Gi0/3 and Gi0/24
D. None; the frame is dropped because the destination MAC is not in the table

<!-- AI-ONLY -->
答案：A
中文大意：VLAN 10 的 frame 從 Gi0/1 進來，目的 MAC 不在 MAC table，SW1 會從哪些介面送出？
解析：
- A 正確：目的 MAC 不在表中是 unknown unicast，switch 會 flood，但只在同一個 VLAN（broadcast domain）內、且不回送入口介面。VLAN 10 的 Gi0/2、Gi0/3 與允許 VLAN 10 的 trunk Gi0/24 會收到。
- B 錯：Gi0/4 屬於 VLAN 20，不同 broadcast domain，不會被 flood。
- C 錯：不會從入口介面 Gi0/1 送回去。
- D 錯：「丟棄」是 router 對查不到路由的行為；switch 對 unknown unicast 是 flood。
<!-- /AI-ONLY -->

### Q2 [encapsulation] [難度 1]
Which two statements about data encapsulation are true? (Choose two.)

A. The Layer 3 PDU is called a segment.
B. The Layer 2 PDU is a frame, which has both a header and a trailer that contains the FCS.
C. The Layer 4 PDU of a UDP transmission is called a datagram.
D. The Layer 2 trailer is added before the Layer 3 header during encapsulation.
E. A router leaves the Layer 2 header of a forwarded packet unchanged and rewrites the IP addresses.

<!-- AI-ONLY -->
答案：B、C
中文大意：關於封裝（encapsulation），哪兩個敘述正確？
解析：
- A 錯：Layer 3 PDU 是 packet；segment 是 TCP 的 Layer 4 PDU。
- B 正確：frame 有 header 與 trailer（trailer 內為 FCS），只有 Layer 2 有 trailer。
- C 正確：UDP 的 Layer 4 PDU 叫 datagram（TCP 才叫 segment）。
- D 錯：封裝由上往下，Layer 2 header 與 trailer 最後才加，包住 Layer 3 packet。
- E 錯：剛好相反：IP 位址全程不變，Layer 2 MAC 每一跳都被 router 重寫。
<!-- /AI-ONLY -->

### Q3 [cabling] [難度 2]
Two buildings are 3 km apart. A 1 Gbps link is required, and the cable path crosses an area with heavy electromagnetic interference. Which cabling and standard should be used?

A. Category 6 UTP with 1000BASE-T
B. Multimode fiber with 1000BASE-LX
C. Single-mode fiber with 1000BASE-LX
D. Multimode fiber with 10GBASE-SR

<!-- AI-ONLY -->
答案：C
中文大意：兩棟大樓相距 3 km、需要 1 Gbps、環境有強電磁干擾，該用哪種線材與標準？
解析：
- A 錯：UTP 最長 100 m，且會受 EMI 影響。
- B 錯：1000BASE-LX 在 MMF 上最遠約 550 m，在 SMF 上約 5 km，3 km 必須用 SMF。
- C 正確：SMF 上 1000BASE-LX 可達 5 km，光纖不怕 EMI。
- D 錯：10GBASE-SR 是 MMF，最遠約 400 m，而且速度超出需求。
<!-- /AI-ONLY -->

### Q4 [duplex] [難度 2]
Refer to the exhibit.

```
SW2# show interfaces fastethernet 0/12
FastEthernet0/12 is up, line protocol is up (connected)
  Half-duplex, 100Mb/s, media type is 10/100BaseTX
  ...
     0 runts, 0 giants, 0 throttles
     0 input errors, 0 CRC, 0 frame, 0 overrun, 0 ignored
     8211 collisions, 0 interface resets
     1034 late collision, 0 deferred

SW2# show running-config interface fa0/12
interface FastEthernet0/12
 speed 100
 duplex half
```

Users on the link attached to Fa0/12 report very slow transfers. The attached router interface is configured for full duplex at 100 Mb/s. What should the administrator do to correct the problem?

A. Replace the cable with a crossover cable
B. Configure the same duplex setting on both ends, preferably both auto or both full
C. Configure `speed auto` on SW2 only and leave duplex half
D. Configure `no cdp enable` on Fa0/12

<!-- AI-ONLY -->
答案：B
中文大意：SW2 的 Fa0/12 設為 half duplex，對端 router 是 full duplex，傳輸很慢，該怎麼修？
解析：
- B 正確：這是典型 duplex mismatch（一端 full、一端 half），症狀是 collisions、late collision、慢。兩端要一致，最佳做法是兩端都 auto（或兩端都手動 full）。
- A 錯：switch 對 router 是異類設備，用 straight-through 即可，而且介面已經 up/up，不是線材型式問題。
- C 錯：只改 speed 不處理 duplex，mismatch 仍在。
- D 錯：CDP 與 duplex 無關。
<!-- /AI-ONLY -->

### Q5 [subnetting] [難度 2]
A host is configured with IP address 10.77.130.9/21. What is the broadcast address of the subnet on which this host resides?

A. 10.77.130.255
B. 10.77.131.255
C. 10.77.135.255
D. 10.77.136.0

<!-- AI-ONLY -->
答案：C
中文大意：主機 10.77.130.9/21，所在子網的 broadcast address 是什麼？
解析：/21 = 255.255.248.0，有趣的 octet 是第 3 個，block size = 256 − 248 = 8。130 落在 128–135，所以 network = 10.77.128.0，broadcast = 下一個 network（10.77.136.0）− 1 = 10.77.135.255。
- A、B 錯：只在第 3 個 octet 之後填 255 而沒有把整個 block 算進去（.130 與 .131 都不是 block 的結尾）。
- D 錯：10.77.136.0 是下一個子網的 network address。
<!-- /AI-ONLY -->

### Q6 [private-addressing] [難度 1]
Which two addresses are private IPv4 addresses as defined by RFC 1918? (Choose two.)

A. 10.255.0.1
B. 172.32.1.1
C. 169.254.1.1
D. 172.16.254.2
E. 192.169.1.1

<!-- AI-ONLY -->
答案：A、D
中文大意：哪兩個是 RFC 1918 定義的私有位址？
解析：
- A 正確：屬於 10.0.0.0/8。
- B 錯：172.16.0.0/12 只到 172.31.255.255，172.32.x.x 是公有位址。
- C 錯：169.254.0.0/16 是 APIPA（DHCP 失敗時自動指派），不在 RFC 1918。
- D 正確：屬於 172.16.0.0/12。
- E 錯：私有範圍是 192.168.0.0/16，192.169.x.x 是公有位址。
<!-- /AI-ONLY -->

### Q7 [ipv6-eui64] [難度 3]
An interface has MAC address 3C52.82A1.00F4 and is configured with the command `ipv6 address 2001:db8:acad:10::/64 eui-64`. Which IPv6 address does the interface use?

A. 2001:db8:acad:10:3c52:82ff:fea1:f4
B. 2001:db8:acad:10:3e52:82ff:fea1:f4
C. 2001:db8:acad:10:3e52:82a1:fffe:f4
D. 2001:db8:acad:10:3c52:82a1:fffe:f4

<!-- AI-ONLY -->
答案：B
中文大意：用 EUI-64 從 MAC 3C52.82A1.00F4 產生的 IPv6 位址是什麼？
解析：EUI-64 三步：切半（3C5282 | A100F4）、中間夾 FFFE、翻轉第一個 byte 的第 7 bit（0x3C XOR 0x02 = 0x3E）。得 3E52:82FF:FEA1:00F4，縮寫為 3e52:82ff:fea1:f4。
- A 錯：沒有翻轉第 7 bit（3c 應為 3e）。
- C、D 錯：FFFE 插錯位置（應在 MAC 的前 3 bytes 與後 3 bytes 之間）。
<!-- /AI-ONLY -->

### Q8 [ipv6-types] [難度 2]
Which two statements about IPv6 addressing are true? (Choose two.)

A. FE80::/10 link-local addresses are not forwarded by routers.
B. FF02::1 is the all-routers multicast address.
C. IPv6 uses a broadcast address to reach all nodes on a link.
D. FC00::/7 unique local addresses can be routed inside an organization but are not intended for the Internet.
E. 2000::/3 is reserved for link-local addresses.

<!-- AI-ONLY -->
答案：A、D
中文大意：關於 IPv6 位址，哪兩個敘述正確？
解析：
- A 正確：link-local 只在本鏈路有效，router 不轉送。
- B 錯：FF02::1 是 all nodes；all routers 是 FF02::2。
- C 錯：IPv6 沒有 broadcast，用 multicast（例如 FF02::1）取代。
- D 正確：ULA（FC00::/7，實務用 FD00::/8）內部可路由，不上公網。
- E 錯：2000::/3 是 global unicast；link-local 是 FE80::/10。
<!-- /AI-ONLY -->

### Q9 [tcp-udp-ports] [難度 1]
A firewall rule set must permit an administrator to use SSH to a router and must permit the router to send syslog messages and SNMP traps to a management server. Which two entries are correct? (Choose two.)

A. SSH: TCP port 22
B. Syslog: TCP port 161
C. SNMP trap: UDP port 69
D. Syslog: UDP port 514
E. SSH: UDP port 23

<!-- AI-ONLY -->
答案：A、D
中文大意：防火牆要放行 SSH、syslog、SNMP trap，哪兩條規則正確？
解析：
- A 正確：SSH = TCP 22。
- B 錯：syslog 是 UDP 514；161 是 SNMP Agent 的 UDP port。
- C 錯：UDP 69 是 TFTP；SNMP trap 送往 NMS 的 UDP 162。
- D 正確：Syslog = UDP 514。
- E 錯：SSH 用 TCP；Telnet 才是 TCP 23。
<!-- /AI-ONLY -->

### Q10 [cloud-models] [難度 2]
A company deploys its own application code and data on a cloud provider's platform. The provider manages the servers, operating system and runtime. The company does not manage any virtual machines. Which service model is this?

A. IaaS
B. PaaS
C. SaaS
D. Community cloud

<!-- AI-ONLY -->
答案：B
中文大意：公司只管自己的程式與資料，OS 與 runtime 由業者管理，這是哪種雲端服務模型？
解析：
- B 正確：PaaS 由客戶管理自己的 application 與 data，平台（OS、runtime）由業者負責，例如 Elastic Beanstalk、App Engine。
- A 錯：IaaS 客戶要管 OS 以上（例如 EC2 上自己裝 OS）。
- C 錯：SaaS 是直接使用軟體（Gmail、M365），不會自己部署程式碼。
- D 錯：Community cloud 是「部署模型」，不是服務模型。
<!-- /AI-ONLY -->

### Q11 [spine-leaf] [難度 2]
Which statement describes a correct spine-leaf data center design?

A. Every leaf switch connects to every spine switch, and leaf switches do not connect to each other.
B. Servers connect directly to the spine switches to reduce latency.
C. Spine switches are connected in a ring to provide redundancy.
D. Each leaf connects to only one spine, and STP blocks the redundant uplinks.

<!-- AI-ONLY -->
答案：A
中文大意：哪一個敘述符合 spine-leaf 的設計？
解析：
- A 正確：每台 leaf 連每台 spine、leaf 不連 leaf、spine 不連 spine，任兩台 leaf 之間的延遲一致，適合 east-west 流量。
- B 錯：伺服器只接 leaf。
- C 錯：spine 不連 spine。
- D 錯：leaf 要連所有 spine，才有一致延遲與多路徑，而不是只接一台。
<!-- /AI-ONLY -->

---

## Domain 2：Network Access（Q12–Q22）

### Q12 [vlan-basics] [難度 2]
A new switch has only default configuration. An administrator enters the following commands. VLAN 30 has not been created.

```
SW1(config)# interface fastethernet 0/5
SW1(config-if)# switchport mode access
SW1(config-if)# switchport access vlan 30
```

What is the result?

A. The command is rejected because VLAN 30 does not exist.
B. VLAN 30 is created automatically and Fa0/5 is assigned to it.
C. Fa0/5 stays in VLAN 1 until VLAN 30 is created manually.
D. Fa0/5 becomes a trunk port carrying VLAN 30.

<!-- AI-ONLY -->
答案：B
中文大意：把 Fa0/5 指派到不存在的 VLAN 30，結果如何？
解析：
- B 正確：`switchport access vlan N` 對不存在的 VLAN 會自動建立該 VLAN（注意：建立 SVI 不會自動建 VLAN）。
- A、C 錯：IOS 不會拒絕，也不會留在 VLAN 1。
- D 錯：已經 `switchport mode access`，不是 trunk。
<!-- /AI-ONLY -->

### Q13 [trunk-troubleshoot] [難度 2]
Refer to the exhibit. Hosts in VLAN 30 on SW2 cannot communicate with hosts in VLAN 30 on SW1. Hosts in VLANs 10 and 20 work normally.

```
SW1# show interfaces trunk

Port        Mode         Encapsulation  Status        Native vlan
Gi0/1       on           802.1q         trunking      1

Port        Vlans allowed on trunk
Gi0/1       10,20,30

Port        Vlans allowed and active in management domain
Gi0/1       10,20

Port        Vlans in spanning tree forwarding state and not pruned
Gi0/1       10,20
```

What is the cause?

A. The native VLAN does not match on the two switches.
B. VLAN 30 was manually removed from the trunk allowed VLAN list.
C. VLAN 30 does not exist on SW1.
D. The trunk is using ISL instead of 802.1Q.

<!-- AI-ONLY -->
答案：C
中文大意：看 show interfaces trunk，VLAN 30 不通，原因？
解析：
- C 正確：VLAN 30 在 `allowed` 清單中，但不在 `allowed and active`，代表 SW1 本機沒有建立 VLAN 30（要 `vlan 30` 建立）。
- A 錯：Native vlan 顯示 1，且題目只有 VLAN 30 異常；native 不一致的症狀不同。
- B 錯：VLAN 30 仍在 allowed 清單（10,20,30）裡，並沒有被移除。
- D 錯：Encapsulation 顯示 802.1q。
<!-- /AI-ONLY -->

### Q14 [router-on-a-stick] [難度 3]
Refer to the exhibit. Hosts in VLAN 10 cannot reach their default gateway 10.1.10.1. Hosts in VLAN 20 work correctly, and the switch port facing R1 is an 802.1Q trunk.

```
R1# show running-config | section interface
interface GigabitEthernet0/0
 no ip address
 duplex auto
 speed auto
interface GigabitEthernet0/0.10
 encapsulation dot1Q 100
 ip address 10.1.10.1 255.255.255.0
interface GigabitEthernet0/0.20
 encapsulation dot1Q 20
 ip address 10.1.20.1 255.255.255.0
```

Which change fixes the problem?

A. Enter `encapsulation dot1Q 10` on GigabitEthernet0/0.10.
B. Rename the subinterface to GigabitEthernet0/0.100.
C. Enter `ip routing` on R1.
D. Enter `switchport access vlan 10` on the switch port facing R1.

<!-- AI-ONLY -->
答案：A
中文大意：ROAS 中 VLAN 10 的子介面無法當 gateway，要怎麼修？
解析：
- A 正確：`encapsulation dot1Q` 後面接的是 VLAN ID，子介面 .10 誤寫成 VLAN 100，所以 VLAN 10 的 tagged frame 沒有對應的子介面。
- B 錯：子介面編號只是名稱，與 VLAN ID 無關（雖然慣例相同）。
- C 錯：Router 預設就會路由 IPv4，且 VLAN 20 已正常。
- D 錯：連 router 的是 trunk，改成 access 會讓 VLAN 20 也壞掉。
<!-- /AI-ONLY -->

### Q15 [cdp] [難度 2]
Refer to the exhibit.

```
SW1# show cdp neighbors
Capability Codes: R - Router, T - Trans Bridge, B - Source Route Bridge
                  S - Switch, H - Host, I - IGMP, r - Repeater, P - Phone

Device ID    Local Intrfce   Holdtme   Capability   Platform     Port ID
R1           Gig 0/1         147       R S I        ISR4331      Gig 0/0/1
SW2          Gig 0/2         162       S I          WS-C2960     Gig 0/24
```

Which statement is true?

A. SW1 Gi0/2 connects to Gi0/24 on SW2.
B. SW1 Gi0/24 connects to Gi0/2 on SW2.
C. The output shows the management IP address of SW2.
D. SW2 is a router because it appears in the CDP table.

<!-- AI-ONLY -->
答案：A
中文大意：從 show cdp neighbors 判斷連線關係。
解析：
- A 正確：Local Intrfce 是「我這邊」的介面（SW1 Gi0/2），Port ID 是「對方那邊」（SW2 Gi0/24）。
- B 錯：把 Local 與 Port ID 看反。
- C 錯：`show cdp neighbors` 不顯示 IP，要用 `show cdp neighbors detail`。
- D 錯：SW2 的 Capability 是 S（Switch）。
<!-- /AI-ONLY -->

### Q16 [cdp-lldp] [難度 2]
Which two statements about CDP and LLDP are true? (Choose two.)

A. LLDP is an IEEE standard (802.1AB), and CDP is Cisco proprietary.
B. CDP is disabled by default on Cisco IOS devices.
C. LLDP is disabled by default on Cisco IOS devices.
D. Both protocols are forwarded by switches to all devices in the network.
E. LLDP uses a default 60-second transmit timer and 180-second hold time.

<!-- AI-ONLY -->
答案：A、C
中文大意：關於 CDP 與 LLDP，哪兩個敘述正確？
解析：
- A 正確：LLDP = IEEE 802.1AB；CDP 是 Cisco 私有。
- B 錯：IOS 預設 CDP 開啟。
- C 正確：IOS 預設 LLDP 關閉，要 `lldp run`。
- D 錯：兩者都是 Layer 2、只認識直接相連的鄰居，不轉發。
- E 錯：60 s／180 s 是 CDP 的預設；LLDP 是 30 s／120 s。
<!-- /AI-ONLY -->

### Q17 [stp-output] [難度 3]
Refer to the exhibit.

```
SW3# show spanning-tree vlan 10

VLAN0010
  Spanning tree enabled protocol rstp
  Root ID    Priority    24586
             Address     0019.AAAA.0001
             Cost        19
             Port        1 (FastEthernet0/1)
             Hello Time   2 sec  Max Age 20 sec  Forward Delay 15 sec

  Bridge ID  Priority    32778  (priority 32768 sys-id-ext 10)
             Address     0019.CCCC.0003

Interface           Role Sts Cost      Prio.Nbr Type
------------------- ---- --- --------- -------- ------------
Fa0/1               Root FWD 19        128.1    P2p
Fa0/2               Altn BLK 19        128.2    P2p
```

Which statement is true?

A. SW3 is the root bridge for VLAN 10.
B. Fa0/2 is a designated port in the forwarding state.
C. SW3 reaches the root bridge through Fa0/1 with a root path cost of 19, and Fa0/2 is an alternate port.
D. The switch runs PVST+ (802.1D) because the Fa0/2 port is blocking.

<!-- AI-ONLY -->
答案：C
中文大意：判讀 SW3 的 show spanning-tree。
解析：
- C 正確：Root ID 與 Bridge ID 不同（root 的 priority 24586、MAC 0019.AAAA.0001），所以 SW3 不是 root；Fa0/1 是 root port，root path cost 19；Fa0/2 是 Altn（alternate），處於 discarding（顯示 BLK）。
- A 錯：Root ID ≠ Bridge ID。
- B 錯：Fa0/2 是 Altn BLK。
- D 錯：`protocol rstp` 代表 Rapid PVST+（PVST+ 會顯示 `protocol ieee`），Alternate 也是 RSTP 的角色名稱。
<!-- /AI-ONLY -->

### Q18 [stp-root-port] [難度 3]
Refer to the topology description. All switches run Rapid PVST+ with short-method default costs, and SW1 is the root bridge. Bridge priorities for the VLAN are: SW1 24586, SW2 28682, SW3 32778, SW4 32778.

- SW2 connects to SW1 over FastEthernet.
- SW3 connects to SW1 over GigabitEthernet.
- SW4 Gi0/1 connects to SW2 over GigabitEthernet.
- SW4 Fa0/2 connects to SW3 over FastEthernet.

Which port is the root port on SW4?

A. Gi0/1, because the path through SW2 has the lower neighbor Bridge ID after the root path costs tie
B. Fa0/2, because SW3 reports a lower root path cost to the root than SW2 does
C. Gi0/1, because gigabit ports are always preferred over FastEthernet ports
D. Fa0/2, because SW3 has the higher Bridge ID

<!-- AI-ONLY -->
答案：A
中文大意：計算 SW4 的 root port。
解析：Root path cost 在「收到 BPDU 的埠」加上去。經 SW2：SW2 到 root 為 19（FastEthernet），加上 SW4 Gi0/1 的 cost 4 = 23。經 SW3：SW3 到 root 為 4，加上 SW4 Fa0/2 的 cost 19 = 23。兩條相同，進入 tiebreaker：比「鄰居」的 Bridge ID，小的贏；SW2（28682）< SW3（32778），所以 Gi0/1 是 root port。
- B 錯：SW3 廣告的 cost 雖然較低（4 vs 19），但要再加上本機接收埠 cost，最後總和相同。
- C 錯：不是看介面速度，而是看總 cost。
- D 錯：Bridge ID 是小的贏，而且比的是對方 SW2 / SW3。
<!-- /AI-ONLY -->

### Q19 [stp-protection] [難度 2]
An access port connects to an end-user PC. The port must transition to forwarding immediately and must be placed in the err-disabled state if a switch is connected to it and BPDUs are received. Which configuration meets the requirement?

A. `spanning-tree portfast` and `spanning-tree bpduguard enable`
B. `spanning-tree portfast` and `spanning-tree guard root`
C. `spanning-tree guard loop` and `spanning-tree bpduguard enable`
D. `spanning-tree bpdufilter enable` only

<!-- AI-ONLY -->
答案：A
中文大意：接 PC 的 access port 要立即轉送，並在收到 BPDU 時 err-disabled。
解析：
- A 正確：PortFast 跳過 Listening／Learning；BPDU Guard 收到 BPDU 就 err-disabled。
- B 錯：Root Guard 只會讓 port 進 root-inconsistent，且可自動恢復，不會 err-disabled。
- C 錯：沒有 PortFast，不會立即轉送；Loop Guard 針對 BPDU 消失。
- D 錯：介面版 BPDU Filter 不送也不收 BPDU，等於關掉 STP，不會 err-disable。
<!-- /AI-ONLY -->

### Q20 [etherchannel] [難度 3]
Refer to the exhibit. An administrator bundles Gi0/1 and Gi0/2 between SW1 and SW2. The bundle does not form.

```
SW1(config-if-range)# channel-group 1 mode passive
SW2(config-if-range)# channel-group 1 mode passive

SW1# show etherchannel summary
Group  Port-channel  Protocol    Ports
------+-------------+-----------+----------------------
1      Po1(SD)       LACP        Gi0/1(I)  Gi0/2(I)
```

What is the cause?

A. Both ends are configured as LACP passive, so neither end initiates negotiation.
B. LACP is Cisco proprietary and cannot be used between two switches.
C. The port-channel number must be different on each switch.
D. The ports must be configured with `mode on` to run LACP.

<!-- AI-ONLY -->
答案：A
中文大意：兩端 channel-group mode 都是 passive，EtherChannel 沒有形成。
解析：
- A 正確：LACP 至少一端要 `active`；passive–passive 沒人發起協商，port-channel 為 SD（Layer 2、down），成員 I（stand-alone）。
- B 錯：LACP 是 IEEE 標準（802.3ad／802.1AX）；PAgP 才是 Cisco 專有。
- C 錯：channel-group 編號只在本機有意義，相同也可以。
- D 錯：`on` 是靜態、不跑協定，且只能與對端 `on` 配對。
<!-- /AI-ONLY -->

### Q21 [wireless-architecture] [難度 2]
Which two statements about lightweight access points and a wireless LAN controller (WLC) are true? (Choose two.)

A. In local mode, the lightweight AP connects to an access port, while the WLC connects to a trunk.
B. The CAPWAP control tunnel uses UDP port 5246.
C. The CAPWAP data tunnel uses UDP port 5246 and is always encrypted.
D. Lightweight APs are typically connected to trunk ports to carry all WLAN VLANs.
E. In local mode, an AP continues to forward client traffic locally if the WLC fails.

<!-- AI-ONLY -->
答案：A、B
中文大意：關於 lightweight AP 與 WLC，哪兩個敘述正確？
解析：
- A 正確：split-MAC 下，AP 把 client 流量用 CAPWAP 隧道送給 WLC，所以 AP 接 access port；WLC 要承載多個 VLAN，接 trunk。
- B 正確：CAPWAP control = UDP 5246（預設 DTLS 加密）。
- C 錯：data 是 UDP 5247，預設不加密（可選 DTLS）。
- D 錯：trunk 是 autonomous AP 的接法。
- E 錯：local mode 全部繞經 WLC；能在斷線時本地轉發的是 FlexConnect。
<!-- /AI-ONLY -->

### Q22 [wlc-gui] [難度 2]
A new WLAN named Guest is created on a WLC and is enabled. Clients associate successfully but are placed in the management VLAN instead of VLAN 30. Which setting should be changed on the WLAN?

A. Set the WLAN interface to a dynamic interface that is mapped to VLAN 30.
B. Change the security type to WPA2 with AES.
C. Change the AP mode to FlexConnect.
D. Configure a CPU ACL for VLAN 30.

<!-- AI-ONLY -->
答案：A
中文大意：Guest WLAN 的使用者落在 management VLAN，應該改什麼？
解析：
- A 正確：WLC 用 dynamic interface 將 WLAN 對應到 VLAN；WLAN 預設的 Interface 若留在 `management` 就會進管理 VLAN。
- B 錯：加密方式與使用者落在哪個 VLAN 無關。
- C 錯：AP 模式不決定 WLAN 與 VLAN 的對應。
- D 錯：CPU ACL 只管進出 WLC CPU 的管理流量，不影響使用者流量。
<!-- /AI-ONLY -->

---

## Domain 3：IP Connectivity（Q23–Q36）

### Q23 [longest-prefix] [難度 3]
Refer to the exhibit.

```
R1# show ip route
...
      10.0.0.0/8 is variably subnetted, 4 subnets, 4 masks
O        10.1.0.0/16 [110/20] via 192.0.2.1, 00:10:12, GigabitEthernet0/0
D        10.1.8.0/21 [90/3072] via 192.0.2.2, 00:09:40, GigabitEthernet0/0
R        10.1.12.0/24 [120/2] via 192.0.2.3, 00:00:12, GigabitEthernet0/0
S        10.1.13.96/27 [1/0] via 192.0.2.4
```

R1 receives a packet destined for 10.1.13.77. Which next hop does R1 use?

A. 192.0.2.1
B. 192.0.2.2
C. 192.0.2.3
D. 192.0.2.4

<!-- AI-ONLY -->
答案：B
中文大意：封包目的 10.1.13.77，R1 選哪個 next hop？
解析：先找「真的包含目的 IP」的路由，再選最長前綴。10.1.0.0/16 包含；10.1.8.0/21 涵蓋 10.1.8.0–10.1.15.255，包含；10.1.12.0/24 只涵蓋 10.1.12.x，不包含；10.1.13.96/27 涵蓋 .96–.127，不包含 .77。剩下 /16 與 /21，最長前綴 /21 勝出（EIGRP，192.0.2.2），完全不比 AD。
- A 錯：/16 較短。C、D 錯：這兩條根本不包含目的 IP（尤其 D 的 AD 最低是陷阱）。
<!-- /AI-ONLY -->

### Q24 [floating-static] [難度 2]
Refer to the exhibit.

```
R1# show ip route 10.9.0.0
Routing entry for 10.9.0.0/16
  Known via "eigrp 100", distance 90, metric 3072, type internal
  Routing Descriptor Blocks:
  * 192.168.1.2, from 192.168.1.2, via GigabitEthernet0/0
```

An administrator must add a static route to 10.9.0.0/16 via 192.168.2.2 on a backup link. The static route must be installed only if the EIGRP route is lost. Which command accomplishes this?

A. `ip route 10.9.0.0 255.255.0.0 192.168.2.2`
B. `ip route 10.9.0.0 255.255.0.0 192.168.2.2 90`
C. `ip route 10.9.0.0 255.255.0.0 192.168.2.2 110`
D. `ip route 10.9.0.0 255.255.0.0 192.168.2.2 255`

<!-- AI-ONLY -->
答案：C
中文大意：要做 EIGRP 路由的浮動靜態備援，該設多少 AD？
解析：
- C 正確：AD 必須「嚴格大於」主路由的 90，且小於 255；110 滿足。
- A 錯：靜態預設 AD = 1，會搶過 EIGRP（90）。
- B 錯：與 EIGRP 同為 90，並不是大於，不能保證備援角色。
- D 錯：AD 255 代表不可信，不會被安裝進路由表，永遠無法備援。
<!-- /AI-ONLY -->

### Q25 [static-route] [難度 2]
R1 connects to R2 over 192.168.12.0/30. R1 uses 192.168.12.1 and R2 uses 192.168.12.2. R2 has a LAN 172.20.8.0/22 behind it. Which command configures a static route on R1 to reach that LAN?

A. `ip route 172.20.8.0 255.255.252.0 192.168.12.2`
B. `ip route 172.20.8.0 255.255.255.252 192.168.12.2`
C. `ip route 172.20.8.0 255.255.252.0 192.168.12.1`
D. `ip route 172.20.8.0/22 192.168.12.2`

<!-- AI-ONLY -->
答案：A
中文大意：R1 要用 static route 到達 R2 後面的 172.20.8.0/22。
解析：
- A 正確：目的網路 + 目的網路的 mask（/22 = 255.255.252.0）+ next hop（R2 的 192.168.12.2）。
- B 錯：mask 寫成 /30（連線網段的 mask）。
- C 錯：next hop 填成 R1 自己的位址。
- D 錯：IOS 的 `ip route` 要用點分十進位 mask，不能寫 /22。
<!-- /AI-ONLY -->

### Q26 [routing-table] [難度 2]
Refer to the exhibit.

```
R1# show ip route
Gateway of last resort is 203.0.113.2 to network 0.0.0.0

S*    0.0.0.0/0 [1/0] via 203.0.113.2
      10.0.0.0/8 is variably subnetted, 3 subnets, 3 masks
C        10.1.1.0/24 is directly connected, GigabitEthernet0/1
L        10.1.1.1/32 is directly connected, GigabitEthernet0/1
S        10.2.0.0/16 [1/0] via 10.1.1.2
      203.0.113.0/24 is variably subnetted, 2 subnets, 2 masks
C        203.0.113.0/30 is directly connected, GigabitEthernet0/2
L        203.0.113.1/32 is directly connected, GigabitEthernet0/2
```

Which two statements are true? (Choose two.)

A. A packet destined for 10.2.5.5 is forwarded to 10.1.1.2.
B. A packet destined for 10.2.5.5 is forwarded to 203.0.113.2 because the default route has AD 1.
C. A packet destined for 10.1.1.1 is processed by R1 itself.
D. A packet destined for 172.16.0.1 is dropped because no specific route exists.
E. The `L` route means R1 forwards traffic for 10.1.1.1 out GigabitEthernet0/1.

<!-- AI-ONLY -->
答案：A、C
中文大意：判讀路由表，哪兩個敘述正確？
解析：
- A 正確：10.2.5.5 同時符合 /16 與 0.0.0.0/0，最長前綴 /16 勝出，下一跳 10.1.1.2。
- B 錯：前綴不同時 AD 不出場。
- C 正確：L（Local）是介面自己的 IP，永遠 /32，代表「給我自己的」，不轉送。
- D 錯：172.16.0.1 會落在預設路由 0.0.0.0/0，轉送到 203.0.113.2。
- E 錯：L 路由是 receive 給 router 自己，不是轉送。
<!-- /AI-ONLY -->

### Q27 [packet-flow] [難度 3]
PC1 (IP 192.168.1.10) sends a packet with an initial TTL of 128 to server 10.0.0.50. The path is PC1 – SW1 – R1 – R2 – server. R1 Gi0/1 faces PC1 (192.168.1.1), R1 Gi0/2 connects to R2 Gi0/0 (172.16.0.0/30), and R2 Gi0/1 faces the server. A capture is taken on the R1-R2 link. Which header values appear in the frame?

A. Source IP 192.168.1.10, destination IP 10.0.0.50, source MAC R1 Gi0/2, destination MAC R2 Gi0/0, TTL 127
B. Source IP 172.16.0.1, destination IP 172.16.0.2, source MAC R1 Gi0/2, destination MAC R2 Gi0/0, TTL 127
C. Source IP 192.168.1.10, destination IP 10.0.0.50, source MAC PC1, destination MAC R2 Gi0/0, TTL 128
D. Source IP 192.168.1.10, destination IP 10.0.0.50, source MAC R1 Gi0/2, destination MAC server, TTL 127

<!-- AI-ONLY -->
答案：A
中文大意：R1–R2 之間的 frame，IP、MAC、TTL 各是什麼？
解析：IP 全程不變（來源 PC1、目的 server）；MAC 每一跳重寫（來源 R1 出口介面、目的 R2 入口介面）；PC1 起始 TTL 128，經過 R1 後減 1 = 127。
- B 錯：router 轉送時不會改寫 IP 位址。
- C 錯：來源 MAC 仍是 PC1、TTL 沒減，等於 PC1 到 R1 那一段的內容。
- D 錯：目的 MAC 不會是遠端 server，只會是下一跳。
<!-- /AI-ONLY -->

### Q28 [ospf-cost] [難度 3]
All routers run OSPF with `auto-cost reference-bandwidth 10000` configured on every router. A packet from R1 to the LAN 172.16.30.0/24 leaves R1 through a 1 Gbps interface, leaves R2 through a 100 Mbps interface, and the LAN is attached to R3 through a 1 Gbps interface. No interface cost was configured manually. What is the OSPF metric on R1 for 172.16.30.0/24?

A. 3
B. 110
C. 120
D. 1200

<!-- AI-ONLY -->
答案：C
中文大意：參考頻寬改為 10000 Mbps 後，R1 到 172.16.30.0/24 的 OSPF cost。
解析：cost = 參考頻寬 ÷ 介面頻寬。1 Gbps：10000 / 1000 = 10；100 Mbps：10000 / 100 = 100；目的 LAN 的 1 Gbps 介面又算 10。OSPF 加總沿途出口介面（含最後連 LAN 的介面）：10 + 100 + 10 = 120。
- A 錯：這是預設參考頻寬 100 Mbps 時的結果（1+1+1）。
- B 錯：漏算最後 LAN 介面的 10。
- D 錯：沒有依據的數字。
<!-- /AI-ONLY -->

### Q29 [ospf-troubleshoot] [難度 2]
Refer to the exhibit.

```
R1# show ip ospf neighbor

Neighbor ID     Pri   State           Dead Time   Address         Interface
2.2.2.2           1   EXSTART/DR      00:00:33    10.0.0.2        GigabitEthernet0/0
```

The OSPF neighbor remains in this state for several minutes. Hello and dead timers and the area ID match on both routers. What is the most likely cause?

A. The IP MTU is different on the two interfaces.
B. The hello timers do not match.
C. The OSPF area IDs do not match.
D. The interface is configured as passive.

<!-- AI-ONLY -->
答案：A
中文大意：OSPF 鄰居卡在 EXSTART，最可能原因？
解析：
- A 正確：卡在 ExStart／Exchange 通常是兩端 IP MTU 不一致（統一 MTU，或用 `ip ospf mtu-ignore`）。
- B、C 錯：timer 或 area 不符，連鄰居關係都建不起來（不會進到 ExStart），而題目也說明兩者相符。
- D 錯：passive interface 不會發 Hello，鄰居不會出現。
<!-- /AI-ONLY -->

### Q30 [ospf-dr] [難度 3]
Four routers are connected to the same Ethernet segment. All routers boot at the same time. OSPF settings are:

- R1: router ID 1.1.1.1, interface priority 100
- R2: router ID 4.4.4.4, interface priority 1
- R3: router ID 3.3.3.3, interface priority 1
- R4: router ID 9.9.9.9, interface priority 0

Which routers become DR and BDR?

A. DR R4, BDR R2
B. DR R1, BDR R2
C. DR R1, BDR R4
D. DR R2, BDR R1

<!-- AI-ONLY -->
答案：B
中文大意：同時開機，誰是 DR、誰是 BDR？
解析：先比 priority（大者勝，0 永不參選），再比 router ID（大者勝）。R4 priority 0 不能參選；R1 priority 100 最高 → DR；剩下 R2（RID 4.4.4.4）與 R3（3.3.3.3）priority 相同，RID 較大的 R2 成為 BDR。
- A、C 錯：R4 priority 0，永不參選。
- D 錯：priority 100 的 R1 才是 DR，R2 的 RID 大只在 priority 相同時才有用。
<!-- /AI-ONLY -->

### Q31 [ospf-router-id] [難度 3]
Refer to the exhibit.

```
R1# show ip ospf | include Router ID
 Routing Process "ospf 1" with ID 10.10.10.10
R1# show ip interface brief | include Loopback|Gigabit
GigabitEthernet0/0   192.168.1.1   YES manual up    up
GigabitEthernet0/1   172.16.5.1    YES manual up    up
Loopback0            1.1.1.1       YES manual up    up
Loopback1            10.10.10.10   YES manual up    up

R1(config)# router ospf 1
R1(config-router)# router-id 3.3.3.3
```

No other commands are entered. What is the OSPF router ID of R1 immediately afterward?

A. 3.3.3.3
B. 10.10.10.10
C. 192.168.1.1
D. 1.1.1.1

<!-- AI-ONLY -->
答案：B
中文大意：已在運行的 OSPF 處理程序，新下 router-id 後 RID 是什麼？
解析：
- B 正確：目前的 RID 10.10.10.10 是來自「最高的 up Loopback」。在 process 已運行時，`router-id` 要等 `clear ip ospf process` 或重開機才生效，所以仍是 10.10.10.10。
- A 錯：要執行 `clear ip ospf process` 才會改成 3.3.3.3。
- C 錯：實體介面最高 IP 的優先權低於 loopback。
- D 錯：Loopback0 並不是最高的 loopback IP。
<!-- /AI-ONLY -->

### Q32 [ospf-timers] [難度 2]
Refer to the exhibit. R1 and R2 are directly connected on 10.0.0.0/30, both interfaces are in area 0, network type BROADCAST, and the `network` statements are correct. The routers do not form an adjacency.

```
R1# show ip ospf interface gigabitEthernet 0/0 | include Area|Timer|Network
  Internet Address 10.0.0.1/30, Area 0
  Process ID 1, Router ID 1.1.1.1, Network Type BROADCAST, Cost: 1
  Timer intervals configured, Hello 10, Dead 40, Wait 40, Retransmit 5

R2# show ip ospf interface gigabitEthernet 0/0 | include Area|Timer|Network
  Internet Address 10.0.0.2/30, Area 0
  Process ID 1, Router ID 2.2.2.2, Network Type BROADCAST, Cost: 1
  Timer intervals configured, Hello 5, Dead 20, Wait 20, Retransmit 5
```

What is the cause?

A. The OSPF process IDs are different.
B. The hello and dead timers do not match.
C. The network types are different.
D. Both routers have the same router ID.

<!-- AI-ONLY -->
答案：B
中文大意：兩台 OSPF 路由器沒有形成鄰居，原因？
解析：
- B 正確：R1 是 Hello 10／Dead 40，R2 是 Hello 5／Dead 20，timer 不一致就不會成為鄰居。
- A 錯：本題兩端 process ID 都是 1；而且 process ID 只在本機有效，不一致也沒關係。
- C 錯：兩端 network type 都是 BROADCAST。
- D 錯：RID 分別是 1.1.1.1 與 2.2.2.2。
<!-- /AI-ONLY -->

### Q33 [eigrp-feasible-successor] [難度 3]
Refer to the exhibit.

```
R1# show ip eigrp topology 10.4.4.0/24
P 10.4.4.0/24, 1 successors, FD is 3072
        via 10.1.1.2 (3072/2816), GigabitEthernet0/0
        via 10.1.2.2 (5120/2560), GigabitEthernet0/1
        via 10.1.3.2 (6144/3328), GigabitEthernet0/2
```

Each `via` line shows (FD/RD). Which neighbor is a feasible successor?

A. 10.1.1.2 only
B. 10.1.2.2 only
C. 10.1.3.2 only
D. Both 10.1.2.2 and 10.1.3.2

<!-- AI-ONLY -->
答案：B
中文大意：EIGRP topology table 中，誰是 feasible successor？
解析：Successor 是 FD 最小者（10.1.1.2，FD 3072）。Feasibility Condition：備援路徑的 RD（Reported Distance）必須「小於」successor 的 FD。10.1.2.2：RD 2560 < 3072 → 符合；10.1.3.2：RD 3328 > 3072 → 不符合。
- A 錯：10.1.1.2 是 successor，不是 feasible successor。
- C、D 錯：FD 大不影響資格，重點是 RD；10.1.3.2 的 RD 3328 不小於 3072。variance 也救不了不符合條件的路徑。
<!-- /AI-ONLY -->

### Q34 [eigrp-metric] [難度 3]
An EIGRP route crosses a path whose slowest link is 10 Mbps. The sum of the interface delays along the path is 110 microseconds. K values are default. Using the classic composite metric formula `256 × (10^7 / minimum bandwidth in kbps + sum of delay in microseconds / 10)`, what is the EIGRP metric?

A. 1011
B. 28416
C. 258816
D. 284160

<!-- AI-ONLY -->
答案：C
中文大意：最慢頻寬 10 Mbps、總 delay 110 µs，EIGRP metric 是多少？
解析：10 Mbps = 10000 kbps；10^7 / 10000 = 1000；110 / 10 = 11；(1000 + 11) × 256 = 258816。
- A 錯：忘了乘 256。
- B 錯：用了 100 Mbps（頻寬項 100）的算法：(100 + 11) × 256 = 28416。
- D 錯：delay 沒有除以 10：(1000 + 110) × 256 = 284160。
<!-- /AI-ONLY -->

### Q35 [hsrp] [難度 3]
Refer to the exhibit.

```
R2# show standby brief
                     P indicates configured to preempt.
                     |
Interface   Grp  Pri P State    Active          Standby         Virtual IP
Gi0/0       10   150   Standby   10.1.1.2        local           10.1.1.254
```

R2 has priority 150 and R1 (10.1.1.2) has the default priority. R1 is the Active router. Why is R2 not the Active router?

A. HSRP priority must be 255 to become Active.
B. Preempt is not configured on R2 (there is no P in the output).
C. HSRP elects the router with the lowest interface IP address first.
D. R2 must run VRRP instead of HSRP to take over.

<!-- AI-ONLY -->
答案：B
中文大意：R2 priority 較高，為什麼不是 Active？
解析：
- B 正確：HSRP 預設不搶佔（preempt 關閉）。R1 先上線成為 Active，R2 即使 priority 較高，也要設定 `standby 10 preempt`（輸出的 P 欄位會顯示）才會取代。
- A 錯：priority 範圍 0–255，只要較高就能勝出，不必是 255。
- C 錯：priority 相同時才比 IP，且是 IP 較「高」者勝。
- D 錯：VRRP 預設啟用 preempt，但這是不同協定，題目並沒有要求更換協定。
<!-- /AI-ONLY -->

### Q36 [ipv6-static-route] [難度 3]
R1 is connected to R2 through GigabitEthernet0/0. R2's link-local address on that link is FE80::2. R1 needs a static route to 2001:db8:50::/64 behind R2, and `ipv6 unicast-routing` is already enabled. Which command is correct?

A. `ipv6 route 2001:db8:50::/64 FE80::2`
B. `ipv6 route 2001:db8:50::/64 GigabitEthernet0/0`
C. `ipv6 route 2001:db8:50::/64 GigabitEthernet0/0 FE80::2`
D. `ip route 2001:db8:50::/64 FE80::2`

<!-- AI-ONLY -->
答案：C
中文大意：用 link-local 位址當 next hop 時，IPv6 static route 怎麼下？
解析：
- C 正確：link-local next hop 因為各介面都可能有相同的 FE80 位址，必須同時指定出口介面（fully specified）。
- A 錯：link-local next hop 沒有指定介面，IOS 不接受。
- B 錯：只寫出口介面（directly attached）在 Ethernet 上需靠對端對每個目的位址做 proxy ND，並不可靠，也不是 link-local next hop 的寫法。
- D 錯：IPv6 用 `ipv6 route`，不是 `ip route`。
<!-- /AI-ONLY -->

---

## Domain 4：IP Services（Q37–Q41）

### Q37 [nat-pat] [難度 2]
Refer to the exhibit.

```
R1# show ip nat translations
Pro Inside global        Inside local         Outside local        Outside global
tcp 203.0.113.1:1025     192.168.10.11:51000  198.51.100.53:80     198.51.100.53:80
tcp 203.0.113.1:1026     192.168.10.12:51000  198.51.100.53:80     198.51.100.53:80
```

Which statement is true?

A. The router performs static NAT because the translations are one-to-one.
B. The router performs PAT: both inside hosts share the inside global address 203.0.113.1 and are distinguished by port number.
C. 198.51.100.53 is the inside global address.
D. 192.168.10.11 and 192.168.10.12 are the inside global addresses.

<!-- AI-ONLY -->
答案：B
中文大意：判讀 show ip nat translations。
解析：
- B 正確：兩台內網主機共用同一個 inside global 203.0.113.1，用不同的 port（1025、1026）區分，這是 PAT（NAT overload）。
- A 錯：static NAT 是 1:1 位址對應，不會用同一個公有位址配多個內部位址。
- C 錯：198.51.100.53 是外部伺服器（outside）。
- D 錯：192.168.10.x 是 inside local（翻譯前的真實內部 IP）。
<!-- /AI-ONLY -->

### Q38 [nat-config] [難度 2]
Refer to the exhibit. Internal hosts cannot reach the Internet, and `show ip nat translations` is empty.

```
access-list 1 permit 192.168.10.0 0.0.0.255
ip nat inside source list 1 interface GigabitEthernet0/1 overload
!
interface GigabitEthernet0/0
 ip address 192.168.10.1 255.255.255.0
 ip nat inside
!
interface GigabitEthernet0/1
 ip address 203.0.113.1 255.255.255.252
```

What is the missing configuration?

A. `ip nat outside` on GigabitEthernet0/1
B. `ip nat pool` for the 203.0.113.0/30 network
C. `access-list 1 deny any`
D. `ip nat inside` on GigabitEthernet0/1

<!-- AI-ONLY -->
答案：A
中文大意：NAT 沒有產生任何翻譯，缺什麼設定？
解析：
- A 正確：NAT 必須同時標示 inside 與 outside 介面；Gi0/1 通往 Internet，缺少 `ip nat outside`。
- B 錯：這裡使用 `interface Gi0/1 overload`，不需要 pool。
- C 錯：ACL 結尾本來就有隱含 deny，且 deny 在 NAT ACL 中代表「不翻譯」，不是目的。
- D 錯：把對外介面設成 inside 反而更錯。
<!-- /AI-ONLY -->

### Q39 [dhcp-relay] [難度 2]
Clients in subnet 10.20.0.0/24 connect to R1 Gi0/1 (10.20.0.1). The DHCP server 10.99.0.10 is reachable through R1 Gi0/2. Clients do not receive IP addresses. Which configuration fixes the problem?

A. On Gi0/1: `ip helper-address 10.99.0.10`
B. On Gi0/2: `ip helper-address 10.99.0.10`
C. On Gi0/1: `ip helper-address 10.20.0.1`
D. On Gi0/2: `ip helper-address 10.20.0.1`

<!-- AI-ONLY -->
答案：A
中文大意：DHCP server 在另一個網段，要怎麼設 relay？
解析：
- A 正確：DHCP Discover 是 broadcast，不會被 router 轉送；要在「面向 client」的介面（Gi0/1）設 `ip helper-address <DHCP server IP>`，讓 router 把它轉成 unicast 送給 server。
- B 錯：設在 server 方向的介面，client 的 broadcast 根本不會被轉換。
- C、D 錯：helper-address 要填 server 的 IP，不是 client 側的介面 IP。
<!-- /AI-ONLY -->

### Q40 [syslog] [難度 2]
The command `logging buffered 4` is configured on a router. Which two messages are stored in the logging buffer? (Choose two.)

A. `%LINK-3-UPDOWN: Interface GigabitEthernet0/1, changed state to down`
B. `%SYS-5-CONFIG_I: Configured from console by console`
C. `%OSPF-4-ERRRCV: Received invalid packet`
D. `%LINEPROTO-5-UPDOWN: Line protocol on Interface GigabitEthernet0/1, changed state to up`
E. `%SYS-6-LOGGINGHOST_STARTSTOP: Logging to host 10.0.0.9 port 514 started`

<!-- AI-ONLY -->
答案：A、C
中文大意：`logging buffered 4` 會記錄哪兩則訊息？
解析：Syslog level 數字越小越嚴重，設定某級會記錄「該級與更嚴重」（0–4）。訊息格式 `%FACILITY-SEVERITY-MNEMONIC`，第二欄就是 severity。
- A 正確（severity 3）、C 正確（severity 4）。
- B、D 錯：severity 5（Notification）。
- E 錯：severity 6（Informational）。
<!-- /AI-ONLY -->

### Q41 [qos-dscp] [難度 2]
An administrator must mark voice traffic as EF and interactive video as AF41. Which pair of decimal DSCP values should be used?

A. Voice 46, video 34
B. Voice 34, video 46
C. Voice 46, video 36
D. Voice 40, video 34

<!-- AI-ONLY -->
答案：A
中文大意：EF 與 AF41 的十進位 DSCP 值？
解析：EF = 46；AFxy = 8x + 2y，AF41 = 8×4 + 2×1 = 34。
- B 錯：把兩者對調。
- C 錯：36 是 AF42（drop precedence 2）。
- D 錯：40 是 CS5（= 8×5），不是 EF。
<!-- /AI-ONLY -->

---

## Domain 5：Security Fundamentals（Q42–Q49）

### Q42 [port-security] [難度 3]
Refer to the exhibit.

```
SW1# show port-security interface fastEthernet 0/3
Port Security              : Enabled
Port Status                : Secure-up
Violation Mode             : Restrict
Aging Time                 : 0 mins
Aging Type                 : Absolute
SecureStatic Address Aging : Disabled
Maximum MAC Addresses      : 1
Total MAC Addresses        : 1
Configured MAC Addresses   : 0
Sticky MAC Addresses       : 1
Last Source Address:Vlan   : 0050.7966.6806:10
Security Violation Count   : 17
```

Which statement is true?

A. The port is err-disabled and must be reset with `shutdown` and `no shutdown`.
B. Violating frames are dropped, the port remains up, and violations are logged and counted.
C. Violating frames are dropped, but the violations are not logged or counted.
D. The learned MAC address will be removed after the aging timer expires.

<!-- AI-ONLY -->
答案：B
中文大意：判讀 port-security 的 restrict 模式。
解析：
- B 正確：restrict 會丟棄違規 frame、介面維持 Secure-up，並產生 syslog、增加 violation counter（本例 17）。
- A 錯：err-disabled 是 shutdown 模式（預設）才會發生。
- C 錯：不記錄、不計數的是 protect 模式。
- D 錯：sticky MAC 不會老化。
<!-- /AI-ONLY -->

### Q43 [dhcp-snooping] [難度 2]
DHCP snooping is enabled on SW1 for VLAN 10 with `ip dhcp snooping` and `ip dhcp snooping vlan 10`. The legitimate DHCP server is attached to SW1 Gi0/1, and no other snooping commands were entered. Clients in VLAN 10 do not receive addresses. What is the cause?

A. The interface connected to the DHCP server is untrusted, so its DHCP Offer messages are dropped.
B. The clients must be configured with static addresses.
C. DAI is not enabled.
D. DHCP snooping requires `ip helper-address` on the client interfaces.

<!-- AI-ONLY -->
答案：A
中文大意：啟用 DHCP snooping 後，client 拿不到 IP，原因？
解析：
- A 正確：snooping 預設所有介面都是 untrusted，會丟棄來自 untrusted 介面的 OFFER／ACK／NAK；需在連 DHCP server（或上行）的介面設 `ip dhcp snooping trust`。
- B 錯：與靜態位址無關。
- C 錯：DAI 是另一個功能，與 client 能否取得位址無關。
- D 錯：helper-address 是 relay 設定，與 snooping 無關。
<!-- /AI-ONLY -->

### Q44 [dai] [難度 3]
Dynamic ARP Inspection is enabled on VLAN 10. A server with static IP 10.10.10.5 is connected to an untrusted port and cannot communicate. The server does not use DHCP. The administrator does not want to trust the port. What should be configured?

A. An ARP access list that permits the server's IP and MAC, applied with `ip arp inspection filter ... vlan 10`
B. `ip dhcp snooping limit rate 15` on the port
C. `ip arp inspection validate src-mac` on the switch
D. `spanning-tree portfast` on the port

<!-- AI-ONLY -->
答案：A
中文大意：靜態 IP 的伺服器被 DAI 擋住，且不想信任該埠，怎麼辦？
解析：
- A 正確：DAI 依賴 DHCP snooping binding table；靜態 IP 主機不在表中，因此需建立 `arp access-list` 並用 `ip arp inspection filter <name> vlan 10` 套用。
- B 錯：限速只是防止 DoS，不會讓 ARP 通過。
- C 錯：validate 只增加額外檢查，不會放行。
- D 錯：PortFast 與 ARP 檢查無關。
<!-- /AI-ONLY -->

### Q45 [acl-wildcard] [難度 3]
An administrator configures `access-list 12 permit 10.10.5.0 0.0.3.255` and applies it. Which source address is matched by this entry?

A. 10.10.8.1
B. 10.10.4.200
C. 10.10.3.255
D. 10.10.9.0

<!-- AI-ONLY -->
答案：B
中文大意：`10.10.5.0 0.0.3.255` 會比對到哪個來源位址？
解析：Wildcard 0.0.3.255 代表第 3 個 octet 的最後兩個 bit 與第 4 個 octet 全部忽略。10.10.5.0 的第 3 個 octet 5 = 00000101，忽略最後兩個 bit 後等同 4–7，所以實際涵蓋 10.10.4.0 – 10.10.7.255（不是從 5.0 開始）。
- B 正確：10.10.4.200 在範圍內。
- A、C、D 錯：8.x、3.x、9.x 都在範圍之外。
<!-- /AI-ONLY -->

### Q46 [acl-troubleshoot] [難度 3]
Refer to the exhibit. The ACL is applied inbound on the interface facing the 172.16.1.0/24 LAN. The goal is to block host 172.16.1.50 from reaching the web server 10.5.5.10 on HTTP while permitting everything else. Host 172.16.1.50 can still browse the server.

```
R1# show access-lists
Extended IP access list WEB-ONLY
    10 permit ip 172.16.1.0 0.0.0.255 any (412 matches)
    20 deny tcp host 172.16.1.50 host 10.5.5.10 eq www
```

Which change fixes the problem?

A. Enter `5 deny tcp host 172.16.1.50 host 10.5.5.10 eq www` in the ACL, then remove sequence 20.
B. Add `30 permit ip any any` at the end of the ACL.
C. Change the ACL direction from in to out.
D. Replace sequence 20 with `deny ip any any`.

<!-- AI-ONLY -->
答案：A
中文大意：ACL 的 deny 一直沒有命中（0 matches），要怎麼修？
解析：ACL 由上而下、命中就停。序號 10 已經 permit 整個 172.16.1.0/24，172.16.1.50 在第 10 行就被放行，第 20 行永遠不會被比對。把更具體的 deny 放到比 10 更前面（例如序號 5）才有效。
- B 錯：結尾再加 permit 不影響順序問題。
- C 錯：方向與順序問題無關，且 extended ACL 應靠近來源。
- D 錯：`deny ip any any` 會擋掉所有流量，不符合目標。
<!-- /AI-ONLY -->

### Q47 [aaa] [難度 2]
Which two statements about RADIUS and TACACS+ are true? (Choose two.)

A. TACACS+ uses TCP port 49.
B. RADIUS encrypts the entire packet body.
C. RADIUS uses UDP ports 1812 for authentication and 1813 for accounting.
D. TACACS+ combines authentication and authorization into one process.
E. RADIUS separates all three AAA functions and supports per-command authorization.

<!-- AI-ONLY -->
答案：A、C
中文大意：RADIUS 與 TACACS+ 比較，哪兩個正確？
解析：
- A 正確：TACACS+ = TCP 49。
- B 錯：RADIUS 只加密密碼；TACACS+ 加密整個封包本文。
- C 正確：RADIUS 為 UDP 1812／1813。
- D 錯：把兩者顛倒了：TACACS+ 完全分離三個 A；RADIUS 合併 Authentication 與 Authorization。
- E 錯：逐條指令授權是 TACACS+ 的特色。
<!-- /AI-ONLY -->

### Q48 [mfa] [難度 1]
Which combination of authentication methods is an example of multifactor authentication?

A. A password and a PIN
B. A fingerprint and a face scan
C. A smart card and a PIN
D. A password and a security question

<!-- AI-ONLY -->
答案：C
中文大意：哪一組是 MFA？
解析：MFA 要跨至少兩類因素：Know（密碼／PIN）、Have（門禁卡／手機）、Are（指紋／人臉）。
- C 正確：smart card（Have）+ PIN（Know）。
- A 錯：兩者都是 Know。
- B 錯：兩者都是 Are。
- D 錯：兩者都是 Know。
<!-- /AI-ONLY -->

### Q49 [vpn] [難度 2]
Two company sites must be connected over the Internet with encryption, and the routers need to run OSPF between the sites. Which VPN solution meets the requirements?

A. A crypto-map-based IPsec site-to-site VPN alone, with no tunnel interface
B. GRE tunnel alone
C. GRE over IPsec
D. Remote-access TLS VPN

<!-- AI-ONLY -->
答案：C
中文大意：兩站點要加密連線，並且在站點間跑 OSPF，選什麼 VPN？
解析：
- C 正確：傳統 IPsec 只支援 unicast，不支援 OSPF 的 multicast；GRE 支援 multicast 但不加密，兩者結合（GRE over IPsec）才能同時滿足。
- A 錯：IPsec 單獨用無法承載 OSPF multicast。
- B 錯：GRE 不加密。
- D 錯：TLS remote-access VPN 是單機隨需連線，不是站點對站點。
<!-- /AI-ONLY -->

---

## Domain 6：Automation and Programmability（Q50–Q55）

### Q50 [network-planes] [難度 2]
Which action is performed by the data plane of a router?

A. Building the OSPF link-state database
B. Translating a source IP address with NAT
C. Running spanning tree to elect a root bridge
D. Processing an incoming SSH management session

<!-- AI-ONLY -->
答案：B
中文大意：哪一個動作屬於 data plane？
解析：
- B 正確：NAT、ACL 放行／丟棄、查表轉送、重封裝等都在 data plane（ASIC＋TCAM）。
- A 錯：OSPF 建 LSDB 屬 control plane。
- C 錯：STP 選 root bridge 屬 control plane。
- D 錯：SSH、Telnet、Syslog、SNMP、NTP 屬 management plane。
<!-- /AI-ONLY -->

### Q51 [sdn-interfaces] [難度 2]
Which two statements about SDN controller interfaces are true? (Choose two.)

A. The northbound interface is commonly a REST API between applications and the controller.
B. The southbound interface connects the controller to network devices, for example NETCONF or OpenFlow.
C. The southbound interface is commonly a REST API for applications.
D. The northbound interface is a physical port on the controller.
E. Northbound and southbound interfaces are both hardware interfaces.

<!-- AI-ONLY -->
答案：A、B
中文大意：SDN controller 的 NBI 與 SBI，哪兩個正確？
解析：
- A 正確：NBI（App ↔ controller）常用 REST API。
- B 正確：SBI（controller ↔ 設備）例如 OpenFlow、NETCONF、RESTCONF、OpFlex。
- C 錯：把 NBI 與 SBI 弄反。
- D、E 錯：兩者都是軟體介面，不是實體埠。
<!-- /AI-ONLY -->

### Q52 [json] [難度 2]
Which JSON document is syntactically valid?

A. `{'name': 'R1', 'ports': 4}`
B. `{"name": "R1", "ports": [1, 2, 3,]}`
C. `{"name": "R1", "enabled": true, "ports": [1, 2, 3]}`
D. `{name: "R1", "ports": 4}`

<!-- AI-ONLY -->
答案：C
中文大意：哪一份 JSON 語法正確？
解析：
- C 正確：key 為雙引號字串，boolean 小寫無引號，陣列沒有尾端逗號。
- A 錯：JSON 禁止單引號。
- B 錯：陣列最後的逗號（trailing comma）不被允許。
- D 錯：key 必須是雙引號字串，`name` 沒有引號。
<!-- /AI-ONLY -->

### Q53 [rest-api] [難度 2]
Refer to the exhibit.

```
GET /dna/intent/api/v1/network-device HTTP/1.1
Host: catalyst-center.example.com
Accept: application/json

HTTP/1.1 401 Unauthorized
```

What is the most likely cause, and what should the script do?

A. The resource does not exist; fix the URI.
B. The request lacks valid authentication; obtain a token with a POST request and send it in the X-Auth-Token header.
C. The user is authenticated but lacks permission; use the DELETE method instead.
D. The server failed internally; retry later.

<!-- AI-ONLY -->
答案：B
中文大意：REST 呼叫回 401，原因與處理方式？
解析：
- B 正確：401 代表沒有驗證／憑證無效。Catalyst Center 要先 `POST /dna/system/api/v1/auth/token`（Basic Auth）換取 token，之後在 header 帶 `X-Auth-Token`。
- A 錯：資源不存在是 404。
- C 錯：已驗證但沒有權限是 403，而且換成 DELETE 毫無關係。
- D 錯：伺服器內部錯誤是 5xx。
<!-- /AI-ONLY -->

### Q54 [config-management] [難度 2]
Which two statements about Ansible are true? (Choose two.)

A. It is agentless and uses a push model, typically over SSH, NETCONF or APIs.
B. Its playbooks are written in YAML.
C. It requires an agent to be installed on every managed device.
D. It uses Ruby-based recipes and cookbooks.
E. It uses HCL (`.tf` files) to describe infrastructure.

<!-- AI-ONLY -->
答案：A、B
中文大意：關於 Ansible，哪兩個正確？
解析：
- A 正確：agentless、push。
- B 正確：playbook 用 YAML。
- C 錯：需要裝 agent 的是 Puppet、Chef（pull）。
- D 錯：recipe／cookbook 是 Chef。
- E 錯：HCL 是 Terraform。
<!-- /AI-ONLY -->

### Q55 [sd-access] [難度 2]
In Cisco SD-Access, which technology provides the data plane encapsulation used in the overlay?

A. LISP
B. VXLAN
C. Cisco TrustSec (SGT)
D. IS-IS

<!-- AI-ONLY -->
答案：B
中文大意：SD-Access overlay 的 data plane 使用什麼封裝？
解析：
- B 正確：VXLAN（UDP 4789）負責 overlay 的資料封裝。
- A 錯：LISP 是 control plane（EID↔RLOC 對應）。
- C 錯：TrustSec／SGT 是 policy plane。
- D 錯：IS-IS（或 OSPF）屬於 underlay 的 IGP。
<!-- /AI-ONLY -->

---

## 事實查核紀錄

審查方式：逐題先自行推導答案，再與原解答比對；計算以 `python3 -I`（scratchpad `v2.py`）重算；埠號、計時器、輸出格式以 WebSearch 查證。

**已查核且正確（答案未變）**：Q1–Q12、Q16–Q20、Q22、Q24、Q25、Q28、Q30–Q34、Q37–Q41、Q43–Q49、Q51–Q55。計算（Q5 broadcast 10.77.135.255、Q7 EUI-64、Q23 最長前綴、Q28 cost 120、Q34 metric 258816、Q41 DSCP、Q45 範圍 10.10.4.0–7.255）皆重算一致。

**已修正（答案鍵全數正確，但題幹／輸出／選項有問題）**
- Q1：`show interfaces trunk | include` 輸出不真實，改為完整三段式輸出。
- Q4：移除不真實的 `SW2(config)# do show running-config`。
- Q13：選項 B 語意含糊，改為「VLAN 30 被手動移出 allowed list」。
- Q14：running-config 不會顯示 `no shutdown`，改為 `duplex auto / speed auto`。
- Q15：ISR4331 的 Capability 由 `R B` 改為 `R S I`（較貼近實機）。
- Q21：選項 A 加註 "In local mode"，避免 FlexConnect 的反例造成爭議。
- Q23：`show ip route <ip>` 不會列出多條路由，改為完整 `show ip route` 摘錄並補 variably subnetted 標頭。
- Q26：補上 203.0.113.0/30 的 C／L 路由，使預設路由 next hop 可解析。
- Q27：題幹改為明示 initial TTL 128，不依賴 OS 常識。
- Q42：補上 Aging Time／Aging Type／SecureStatic Address Aging 欄位。
- Q36：選項 B 解析不夠精確，已改寫。
- Q49：選項 A 限定為 crypto-map 式 IPsec（無 tunnel interface），避免 VTI 也能跑 OSPF 的爭議。
- Q50：選項 C「MAC learning」在教材分類中有爭議，改為 STP root election（明確屬 control plane）。

**未能完全查證（僅依章節教材與 IOS 慣例）**：`show standby brief`（Q35）、`show ip ospf neighbor` 的 `EXSTART/DR`（Q29；Cisco 與社群文件有 EXSTART/ 與 EXCHANGE/DR 範例）、`show port-security interface` 完整欄位順序（Q42）、CDP 60 秒預設（僅二手來源，Cisco 章節教材一致）、AP 接 access port（Q21，教材 ch12 一致，未找到 Cisco 官方原文）、Q31 在無鄰居時 `router-id` 是否立即生效（各 IOS 版本行為不一，題目採教材與 IOS 提示訊息所述）。

## 來源

本題庫的技術事實以已發佈章節 ch01–ch13 的 `quiz.md`／`cheatsheet.md` 為準；各章引用的外部來源（Cisco 官方文件、RFC、IEEE 標準）見各章 `## 來源`。以下為本檔額外查證與驗算：

- 驗算：Q5、Q6、Q7、Q18、Q23、Q25、Q28、Q34、Q41、Q45 皆以 `python3 -I`（`ipaddress` 與整數運算）驗證，腳本位於 scratchpad `verify.py`。
- OSPF `router-id` 在處理程序已運行時需 `clear ip ospf process` 或重開機才生效（Q31）：Cisco Catalyst 1300X CLI Guide, OSPF commands — https://www.cisco.com/c/en/us/td/docs/switches/campus-lan-switches-access/Catalyst-1300x/CLI_Release_4_10_0_xx/c1300x-cli-guide/m_ospf-commands.html
- 未能以搜尋確認、僅依章節教材與 IOS 慣例撰寫（審稿時請對照實機或官方文件）：`show standby brief` 欄位排版（Q35）、`show ospf neighbor` 的 `EXSTART/DR` 顯示格式（Q29）、`show port-security interface` 欄位排版（Q42）。
- Cisco 其他來源：CCNA 200-301 v1.1 Exam Topics（Cisco Learning Network）；RFC 1918（私有位址）、RFC 4291／5952（IPv6）、RFC 2328（OSPFv2）、RFC 8259（JSON）、RFC 9110（HTTP），均已列於對應章節的 `## 來源`。
- CAPWAP UDP 5246／5247：Cisco AP Connectivity to Controller — https://www.cisco.com/en/US/products/ps6366/products_tech_note09186a00809a3f5d.shtml
- OSPF 卡在 ExStart／MTU 不符：Cisco OSPF Neighbor States — https://www.cisco.com/c/en/us/support/docs/ip/open-shortest-path-first-ospf/13684-12.html 、https://www.cisco.com/c/en/us/support/docs/ip/open-shortest-path-first-ospf/116119-technote-ospf-mtu-00.html
- OSPF router-id 變更訊息（"Reload or use clear ip ospf process"）：https://community.cisco.com/t5/routing/ospf-router-id-change-issue/td-p/2907368
- LLDP 30／120 s、CDP holdtime 180 s：https://ipcisco.com/lesson/lldp-configuration-example/ 、https://www.oreilly.com/library/view/cisco-ios-in/0596008694/re124.html
- HSRP preempt 與 `show standby brief`：https://www.cisco.com/c/en/us/support/docs/ip/hot-standby-router-protocol-hsrp/13780-6.html
- Port security 輸出欄位：https://www.manualslib.com/manual/441979/Cisco-4500m.html?page=394
