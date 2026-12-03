---
id: ch14-exam-b
chapter: ch14
type: mock-exam-bank
bank: B
questions: 55
status: draft
exam: CCNA 200-301 v1.1
source_chapters: [ch01, ch02, ch03, ch04, ch05, ch06, ch07, ch08, ch09, ch10, ch11, ch12, ch13]
---

# 第 14 章模擬考題庫 B（獨立題庫，共 55 題）

本題庫與題庫 A 互相獨立，兩份合併後的領域配比為 Fundamentals 20%、Network Access 20%、IP Connectivity 25%、IP Services 10%、Security 15%、Automation 10%。題庫 B 的領域分配如下：

| Domain | 題數 | 題號 |
|---|---|---|
| 1 Network Fundamentals | 11 | Q1–Q11 |
| 2 Network Access | 11 | Q12–Q22 |
| 3 IP Connectivity | 14 | Q23–Q36 |
| 4 IP Services | 5 | Q37–Q41 |
| 5 Security Fundamentals | 8 | Q42–Q49 |
| 6 Automation and Programmability | 6 | Q50–Q55 |
| 合計 | 55 | |

- 題型：單選、選兩個（Q3、Q6、Q17、Q19、Q32、Q39、Q44、Q47、Q53，共 9 題）、配對轉選擇題（Q1、Q8、Q36、Q48、Q52、Q55）、CLI 輸出／情境題（Q7、Q9、Q12–Q14、Q18、Q20、Q22、Q23、Q26–Q30、Q32、Q34、Q37、Q43–Q45 等，超過 12 題）、計算題（Q2、Q3、Q4、Q5、Q15、Q16、Q24、Q25、Q35、Q40、Q42）。
- 上表題號依領域排列，方便審稿；實際模擬考時由主持人隨機抽序。
- 題幹、選項、CLI 輸出全英文；解析與中文大意為繁體中文。所有計算已用 `python3 -I` 驗算。
- 計分依 `engine/validation.md`：選兩個必須全對才算對；模擬考 90 分鐘、約 50 題，≥ 82% 視為可以去考了。

---

## Domain 1：Network Fundamentals（Q1–Q11）

### Q1 [pdu-matching] [難度 2]
Which option correctly matches each protocol or layer with its PDU name?
- A. TCP = datagram, UDP = segment, Ethernet = frame
- B. TCP = segment, UDP = segment, Ethernet = packet
- C. TCP = segment, UDP = datagram, Ethernet = frame
- D. TCP = segment, UDP = datagram, IP = frame

<!-- AI-ONLY -->
答案：C
中文大意：哪個選項正確配對各協定／層與其 PDU 名稱？
解析：
- A 錯：TCP 與 UDP 對調了，TCP 的 L4 PDU 是 segment、UDP 是 datagram。
- B 錯：UDP 不是 segment（是 datagram），Ethernet（L2）的 PDU 是 frame 而不是 packet。
- C 對：TCP＝segment、UDP＝datagram、Ethernet＝frame（含 header 與 trailer）。
- D 錯：IP（L3）的 PDU 是 packet，frame 是 L2。
<!-- /AI-ONLY -->

### Q2 [subnetting] [難度 2]
A host is configured with `172.20.77.130/21`. What is the broadcast address of its subnet?
- A. 172.20.77.255
- B. 172.20.79.255
- C. 172.20.80.255
- D. 172.20.71.255

<!-- AI-ONLY -->
答案：B
中文大意：主機 172.20.77.130/21 所在子網的 broadcast address 是什麼？
解析：/21 的有趣 octet 是第 3 個，mask 248，block size = 8。77 落在 72–79，網路位址 172.20.72.0，下一個網路 172.20.80.0，廣播 = 172.20.79.255（python3 -I 驗算）。
- A 錯：把 /24 的廣播拿來用，忘了第 3 個 octet 是有趣 octet。
- B 對。
- C 錯：172.20.80.0 是下一個子網的網路位址，不是廣播，.80.255 也不在本子網。
- D 錯：71 屬於上一個子網 64–71。
<!-- /AI-ONLY -->

### Q3 [subnetting] [難度 2]
Which two addresses are valid host addresses in the same subnet as `192.168.14.200/28`? (Choose two.)
- A. 192.168.14.199
- B. 192.168.14.192
- C. 192.168.14.207
- D. 192.168.14.206
- E. 192.168.14.208

<!-- AI-ONLY -->
答案：A、D
中文大意：選兩個與 192.168.14.200/28 同子網的有效主機位址。
解析：/28 block size 16，200 落在 192–207：網路 192.168.14.192、廣播 192.168.14.207、可用 .193–.206（驗算）。
- A 對：.199 在範圍內。
- B 錯：.192 是網路位址。
- C 錯：.207 是廣播位址。
- D 對：.206 是最後一個可用主機。
- E 錯：.208 屬於下一個子網（208–223）。
<!-- /AI-ONLY -->

### Q4 [ipv6-eui64] [難度 3]
Router R1 has a GigabitEthernet0/0 interface with MAC address `0C3A.7B21.4E05`. The following command is configured:

```
R1(config-if)# ipv6 address 2001:db8:10:1::/64 eui-64
```

Which IPv6 address is assigned to the interface?
- A. 2001:db8:10:1:c3a:7bff:fe21:4e05
- B. 2001:db8:10:1:0c3a:7b21:4e05::
- C. 2001:db8:10:1:e3a:7b21:4e05:fffe
- D. 2001:db8:10:1:e3a:7bff:fe21:4e05

<!-- AI-ONLY -->
答案：D
中文大意：以 EUI-64 從 MAC 0C3A.7B21.4E05 產生的介面位址為何？
解析：切半 0C3A7B｜214E05、中間插 FFFE、翻轉第一個 byte 的第 7 bit（0C → 0E），得 0E3A:7BFF:FE21:4E05，縮寫去前導零為 e3a:7bff:fe21:4e05（驗算）。
- A 錯：忘了翻第 7 bit（0C 沒變成 0E）。
- B 錯：沒有插入 FFFE，也亂用 `::`。
- C 錯：FFFE 插在尾端，位置錯了；應在 MAC 中間。
- D 對。
<!-- /AI-ONLY -->

### Q5 [ipv6-abbrev] [難度 2]
Which option is the correct RFC 5952 compressed form of `2001:0DB8:0000:0000:00A0:0000:0000:0001`?
- A. 2001:db8::a0:0:0:1
- B. 2001:db8::a0::1
- C. 2001:db8:0:0:a0::1
- D. 2001:db8::a:0:0:1

<!-- AI-ONLY -->
答案：A
中文大意：2001:0DB8:0000:0000:00A0:0000:0000:0001 依 RFC 5952 的正確縮寫是哪個？
解析：有兩段等長（各 2 組）的全 0，RFC 5952 規定壓縮最長者、等長取最左，所以壓縮第一段；另一段保留為 `0:0`；hex 用小寫、去前導零（驗算 ipaddress 輸出 2001:db8::a0:0:0:1）。
- A 對。
- B 錯：`::` 只能出現一次。
- C 錯：語法合法，但壓縮了右邊那段，違反「等長取最左」。
- D 錯：把 `00a0` 寫成 `a`，丟掉了尾端的 0，數值已改變。
<!-- /AI-ONLY -->

### Q6 [ipv6-basics] [難度 2]
Which two statements about IPv6 are true? (Choose two.)
- A. IPv6 uses a broadcast address of FF02::1 to reach all hosts on a link.
- B. Link-local addresses are in FE80::/10 and are never forwarded by a router.
- C. Unique local addresses (FC00::/7) are routable across the public Internet.
- D. The `ipv6 enable` command assigns a global unicast address to the interface.
- E. Duplicate Address Detection sends a Neighbor Solicitation with the unspecified address :: as the source.

<!-- AI-ONLY -->
答案：B、E
中文大意：選兩個關於 IPv6 的正確敘述。
解析：
- A 錯：IPv6 沒有 broadcast，FF02::1 是 all-nodes multicast。
- B 對。
- C 錯：ULA 只在內部可路由，不上公網。
- D 錯：`ipv6 enable` 只產生 link-local。
- E 對：DAD 的 NS 來源為 `::`，目的為 solicited-node multicast。
<!-- /AI-ONLY -->

### Q7 [duplex-mismatch] [難度 2]
Users on SW1 interface Fa0/3 report very slow file transfers. An engineer collects this output:

```
SW1# show interfaces fa0/3
FastEthernet0/3 is up, line protocol is up (connected)
  Half-duplex, 100Mb/s, media type is 10/100BaseTX
  ...
     0 runts, 0 giants, 0 throttles
     0 input errors, 0 CRC, 0 frame, 0 overrun, 0 ignored
     4210 output errors, 4210 collisions, 0 interface resets
     0 babbles, 3877 late collision, 0 deferred
```

Which condition is the most likely cause?
- A. A failing cable that is introducing CRC errors on every frame
- B. A speed mismatch between SW1 and the connected host
- C. A duplex mismatch where SW1 is half duplex and the host is full duplex
- D. The port is err-disabled by port security

<!-- AI-ONLY -->
答案：C
中文大意：Fa0/3 傳輸很慢，從輸出判斷最可能原因？
解析：本端 Half-duplex 且出現大量 late collision，是 duplex mismatch 的典型症狀（半雙工端看到 collision／late collision，全雙工端才看到 CRC／runts）。
- A 錯：本端 CRC 為 0，不是線路雜訊。
- B 錯：speed 不一致通常連 link 都不會 up，這裡是 up/up 且 100Mb/s。
- C 對。
- D 錯：err-disabled 會顯示 `err-disabled`，而不是 connected。
<!-- /AI-ONLY -->

### Q8 [cabling-matching] [難度 2]
Auto MDI-X is disabled on all devices. Match each connection with the correct cabling choice (in the order listed).

1. PC NIC to a FastEthernet switch port
2. FastEthernet switch port to FastEthernet switch port
3. Laptop COM port to router console port
4. Switch in Building A to switch in Building B, 3 km apart, using 1000BASE-LX

- A. 1 straight-through; 2 crossover; 3 rollover; 4 single-mode fiber
- B. 1 crossover; 2 crossover; 3 rollover; 4 multimode fiber
- C. 1 straight-through; 2 straight-through; 3 rollover; 4 single-mode fiber
- D. 1 straight-through; 2 crossover; 3 straight-through; 4 single-mode fiber

<!-- AI-ONLY -->
答案：A
中文大意：依序配對四種連線該用的線材。
解析：PC 與 switch 是異類（pin 1,2 傳送 vs 接收）用 straight-through；switch 對 switch 同類用 crossover；console 用 rollover；3 km 超過 MMF 的 550 m 上限，1000BASE-LX 在 SMF 可到 5 km，所以用 single-mode。
- B 錯：PC 對 switch 不需要 crossover；3 km 用 MMF 不可行。
- C 錯：switch 對 switch 沒有 Auto MDI-X 時需要 crossover。
- D 錯：console 必須用 rollover。
<!-- /AI-ONLY -->

### Q9 [switch-flooding] [難度 2]
SW1 has the following tables. A frame with source MAC `0000.0c11.1111` and destination MAC `0000.0c44.4444` arrives on Fa0/1.

```
SW1# show vlan brief
VLAN Name     Status    Ports
10   SALES    active    Fa0/1, Fa0/2, Fa0/4
20   HR       active    Fa0/3, Fa0/5

SW1# show mac address-table
Vlan  Mac Address       Type     Ports
10    0000.0c11.1111    DYNAMIC  Fa0/1
10    0000.0c22.2222    DYNAMIC  Fa0/2
20    0000.0c33.3333    DYNAMIC  Fa0/3
```

On which port or ports does SW1 send the frame?
- A. Only Fa0/2
- B. Fa0/2, Fa0/3, Fa0/4, and Fa0/5
- C. None; the frame is dropped
- D. Fa0/2 and Fa0/4

<!-- AI-ONLY -->
答案：D
中文大意：目的 MAC 不在表中時，SW1 會從哪些埠送出？
解析：目的 MAC 是 unknown unicast → flood，但只在該 VLAN（10）內、且不回送入口埠，所以是 VLAN 10 的 Fa0/2 與 Fa0/4。
- A 錯：Fa0/2 只是表中已知的某台，Fa0/4 也在 VLAN 10，同樣會收到。
- B 錯：Fa0/3、Fa0/5 在 VLAN 20，broadcast domain 不同。
- C 錯：switch 對 unknown unicast 是 flood，不是丟棄（丟棄是 router 的行為）。
- D 對。
<!-- /AI-ONLY -->

### Q10 [cloud-models] [難度 1]
A company rents virtual machines from a provider, installs its own operating system and application stack on them, and the provider manages only the physical hardware and hypervisor. Which cloud service model is this?
- A. SaaS
- B. IaaS
- C. PaaS
- D. Private cloud

<!-- AI-ONLY -->
答案：B
中文大意：向供應商租 VM、自己裝 OS 與應用，屬於哪種服務模型？
解析：客戶管 OS 以上＝IaaS。
- A 錯：SaaS 是直接使用軟體（如 Gmail、M365），不管 OS。
- B 對。
- C 錯：PaaS 連 OS 與 runtime 都由供應商管，客戶只管自己的程式與資料。
- D 錯：Private cloud 是部署模型，不是服務模型。
<!-- /AI-ONLY -->

### Q11 [protocol-ports] [難度 2]
An engineer captures the following traffic on a branch router:

```
No. Source          Destination     Protocol  Info
1   192.168.1.20    198.51.100.4    UDP       49822 -> 69  Len=24
2   198.51.100.4    192.168.1.20    UDP       3071 -> 49822 Len=516
3   192.168.1.20    198.51.100.4    UDP       49822 -> 3071 Len=4
```

Which application protocol is most likely in use?
- A. DNS
- B. SNMP
- C. TFTP
- D. Syslog

<!-- AI-ONLY -->
答案：C
中文大意：從 UDP 目的埠 69 與逐包 ACK 判斷是哪種應用協定？
解析：UDP 69 是 TFTP，應用層以固定大小資料塊＋小 ACK（lock-step）傳輸。
- A 錯：DNS 是 UDP/TCP 53。
- B 錯：SNMP 是 UDP 161／162。
- C 對。
- D 錯：Syslog 是 UDP 514，且只單向送出訊息。
<!-- /AI-ONLY -->

---

## Domain 2：Network Access（Q12–Q22）

### Q12 [trunk-troubleshoot] [難度 2]
PCs in VLAN 20 connected to SW1 cannot reach a server in VLAN 20 connected to SW2. VLAN 10 works. The following is taken from SW2:

```
SW2# show interfaces trunk
Port   Mode  Encapsulation  Status    Native vlan
Gi0/1  on    802.1q         trunking  1

Port   Vlans allowed on trunk
Gi0/1  1,10,20

Port   Vlans allowed and active in management domain
Gi0/1  1,10

Port   Vlans in spanning tree forwarding state and not pruned
Gi0/1  1,10
```

What is the cause?
- A. VLAN 20 has not been created on SW2.
- B. The native VLAN does not match on the two switches.
- C. The trunk uses ISL instead of 802.1Q.
- D. VLAN 20 is missing from the trunk allowed list on SW2.

<!-- AI-ONLY -->
答案：A
中文大意：VLAN 20 不通、VLAN 10 正常，從 trunk 輸出看原因為何？
解析：allowed 有 20、但 allowed and active 沒有 20 → 本機沒有建立 VLAN 20（或它不是 active）。
- A 對。
- B 錯：輸出沒有顯示 native 不一致，且 native 不一致不會只讓單一 VLAN 失效。
- C 錯：Encapsulation 欄是 802.1q。
- D 錯：allowed 清單明明包含 20。
<!-- /AI-ONLY -->

### Q13 [native-vlan] [難度 2]
The following is observed on the trunk between SW1 and SW2. All VLANs are allowed on both ends.

```
SW1# show interfaces trunk
Gi0/1  on  802.1q  trunking  1
SW2# show interfaces trunk
Gi0/1  on  802.1q  trunking  99
```

What is the result?
- A. The trunk goes down because the native VLANs differ.
- B. Only traffic from VLAN 99 is dropped.
- C. All tagged traffic for VLAN 10 and VLAN 20 is dropped.
- D. The trunk stays up, but untagged frames end up in different VLANs on the two switches.

<!-- AI-ONLY -->
答案：D
中文大意：兩端 native VLAN 不一致（1 vs 99）會怎樣？
解析：native VLAN 的 frame 不帶 tag，一端的 VLAN 1 untagged 流量會被對端放進 VLAN 99；trunk 仍 up/trunking。（實機上 CDP 會報 native VLAN mismatch，PVST+ 也可能對 VLAN 1／99 報 inconsistent，但本題只問 trunk 與 untagged 流量的結果。）
- A 錯：不會 down。
- B 錯：不是丟棄，而是被放進錯誤的 VLAN。
- C 錯：有 tag 的 VLAN 10／20 不受影響。
- D 對。
<!-- /AI-ONLY -->

### Q14 [roas-troubleshoot] [難度 2]
After configuring router-on-a-stick, no inter-VLAN routing works. The output is:

```
R1# show ip interface brief
Interface       IP-Address    OK? Method Status                Protocol
GigabitEthernet0/0   unassigned  YES unset  administratively down down
GigabitEthernet0/0.10 10.1.10.1  YES manual administratively down down
GigabitEthernet0/0.20 10.1.20.1  YES manual administratively down down
```

What must the administrator do?
- A. Enter `no shutdown` on each subinterface.
- B. Enter `no shutdown` on GigabitEthernet0/0.
- C. Assign an IP address to GigabitEthernet0/0.
- D. Change the switch port to access mode.

<!-- AI-ONLY -->
答案：B
中文大意：子介面全是 administratively down，該怎麼修？
解析：路由器實體介面預設 shutdown，子介面會跟著 administratively down；在實體介面 `no shutdown` 即可。
- A 錯：子介面狀態來自實體介面，且本題的根因在實體介面。
- B 對。
- C 錯：ROAS 的實體介面不放 IP。
- D 錯：交換器端應為 trunk，改 access 會破壞。
<!-- /AI-ONLY -->

### Q15 [stp-root-port] [難度 3]
All switches run Rapid PVST+ with default priorities, and SW1 is the root bridge. Link costs are standard short-method values:

- SW1 – SW2: GigabitEthernet
- SW1 – SW3: FastEthernet (SW3 Fa0/1)
- SW2 – SW3: GigabitEthernet (SW3 Gi0/2)

Which port is the root port on SW3, and what is its root path cost?
- A. Fa0/1, cost 19
- B. Gi0/2, cost 4
- C. Gi0/2, cost 8
- D. Fa0/1, cost 23

<!-- AI-ONLY -->
答案：C
中文大意：SW3 的 root port 與 root path cost 為何？
解析：cost：GE = 4、FE = 19。經 SW2：4（SW2 的 root port 到 SW1）＋4（SW3 收到 BPDU 的 Gi0/2）= 8；直連 Fa0/1 = 19。8 < 19 → root port 為 Gi0/2，cost 8。
- A 錯：19 較大。
- B 錯：只算了最後一段，忘了加 SW2 到 root 的 4。
- C 對。
- D 錯：19+4 沒有道理；root path cost 是沿接收埠累加。
<!-- /AI-ONLY -->

### Q16 [stp-root-bridge] [難度 3]
Which switch becomes the root bridge for VLAN 30?

```
SW1# show spanning-tree vlan 30 | include Bridge ID
  Bridge ID  Priority    28702  (priority 28672 sys-id-ext 30)
             Address     0cb1.0000.0010
SW2# show spanning-tree vlan 30 | include Bridge ID
  Bridge ID  Priority    32798  (priority 32768 sys-id-ext 30)
             Address     0c00.0000.0001
SW3# show spanning-tree vlan 30 | include Bridge ID
  Bridge ID  Priority    28702  (priority 28672 sys-id-ext 30)
             Address     0cb1.0000.0005
```
- A. SW3
- B. SW1
- C. SW2
- D. Cannot be determined without hello timers

<!-- AI-ONLY -->
答案：A
中文大意：VLAN 30 的 root bridge 是誰？
解析：先比 priority（含 VLAN ID）：SW1、SW3 皆 28702 < SW2 的 32798，SW2 淘汰（即使 MAC 最小）；SW1 與 SW3 同 priority → 比 MAC，0cb1.0000.0005 < 0cb1.0000.0010 → SW3。
- A 對。
- B 錯：MAC 較大。
- C 錯：MAC 雖最小，但 priority 較大，先比 priority。
- D 錯：選舉只看 Bridge ID。
<!-- /AI-ONLY -->

### Q17 [etherchannel-modes] [難度 2]
Which two port-channel mode combinations (local–remote) successfully form an EtherChannel? (Choose two.)
- A. LACP passive – LACP passive
- B. LACP active – LACP passive
- C. PAgP auto – PAgP auto
- D. PAgP desirable – PAgP auto
- E. LACP active – PAgP desirable

<!-- AI-ONLY -->
答案：B、D
中文大意：選兩個能成功形成 EtherChannel 的模式組合。
解析：
- A 錯：兩端 passive 都在等對方先發起。
- B 對。
- C 錯：兩端 auto 同理，沒人發起。
- D 對。
- E 錯：LACP 與 PAgP 是不同協定，無法互通。
<!-- /AI-ONLY -->

### Q18 [etherchannel-verify] [難度 3]
Refer to the output:

```
SW1# show etherchannel summary
Flags: D - down   P - bundled in port-channel   I - stand-alone
       s - suspended   H - Hot-standby (LACP only)
       R - Layer3   S - Layer2   U - in use
Group  Port-channel  Protocol  Ports
1      Po1(SU)       LACP      Gi0/1(P)  Gi0/2(P)
2      Po2(SD)       LACP      Gi0/3(D)  Gi0/4(D)
3      Po3(SU)       LACP      Gi0/5(P)  Gi0/6(I)
```

Which statement is true?
- A. Po2 is a working port-channel carrying traffic.
- B. Po1 is a Layer 3 port-channel.
- C. Gi0/6 is bundled in Po3 and forwarding as a member.
- D. Gi0/6 operates as an individual port and is not bundled into Po3.

<!-- AI-ONLY -->
答案：D
中文大意：從 show etherchannel summary 判斷哪個敘述正確。
解析：`I` = stand-alone，Gi0/6 沒有加入 bundle（常見原因：對端設定或參數不一致）。
- A 錯：Po2 是 SD（Layer 2、down）。
- B 錯：Po1 是 S（Layer 2），Layer 3 才是 R。
- C 錯：成員要顯示 P 才是 bundled。
- D 對。
<!-- /AI-ONLY -->

### Q19 [bpdu-guard] [難度 2]
A user connects a small desktop switch to an access port that has PortFast and BPDU Guard enabled. The console shows:

```
%SPANTREE-2-BLOCK_BPDUGUARD: Received BPDU on port Fa0/7 with BPDU Guard enabled. Disabling port.
%PM-4-ERR_DISABLE: bpduguard error detected on Fa0/7, putting Fa0/7 in err-disable state
```

Which two actions restore a protected, working port? (Choose two.)
- A. Disconnect the device that is sending BPDUs.
- B. Enable `spanning-tree bpdufilter enable` on Fa0/7.
- C. Enter `shutdown` and then `no shutdown` on Fa0/7.
- D. Enable `spanning-tree guard root` on Fa0/7.
- E. Reload the switch without saving the configuration.

<!-- AI-ONLY -->
答案：A、C
中文大意：選兩個能讓此埠回到受保護且可用狀態的動作。
解析：先移除送 BPDU 的設備，再 `shutdown`／`no shutdown`（BPDU Guard 預設不自動恢復）。
- A 對。
- B 錯：interface 層級的 BPDU filter 會不送也不收 BPDU，等於關掉保護。
- C 對。
- D 錯：Root Guard 是另一個功能，不能讓 err-disabled 的埠恢復。
- E 錯：重開可能暫時恢復，但裝置仍在，會馬上再被關掉，也失去保護與設定。
<!-- /AI-ONLY -->

### Q20 [rstp-roles] [難度 3]
Refer to the output on SW2:

```
SW2# show spanning-tree vlan 10
Interface  Role  Sts  Cost  Prio.Nbr  Type
Gi0/1      Root  FWD  4     128.1     P2p
Gi0/2      Altn  BLK  4     128.2     P2p
Fa0/5      Desg  FWD  19    128.5     P2p Edge
```

Which statement is correct?
- A. Gi0/2 is a Backup port that hears its own BPDUs on a shared segment.
- B. Gi0/2 is an Alternate port that can replace Gi0/1 quickly if the root port fails.
- C. Fa0/5 must pass through listening and learning for 30 seconds when it links up.
- D. Gi0/1 is a designated port toward the root bridge.

<!-- AI-ONLY -->
答案：B
中文大意：從 Rapid PVST+ 輸出判斷正確敘述。
解析：Altn/BLK 是收到別台 superior BPDU 的備援埠，root port 失效時能很快接手。
- A 錯：Backup 是 superior BPDU 來自同一台交換器（hub 情境），這裡是 Altn。
- B 對。
- C 錯：Fa0/5 是 Edge（PortFast），直接進 forwarding。
- D 錯：Gi0/1 的 Role 是 Root。
<!-- /AI-ONLY -->

### Q21 [ap-modes] [難度 2]
A branch office has a lightweight AP managed by a WLC at headquarters across the WAN. The company wants wireless users at the branch to keep local connectivity if the WAN link fails. Which AP mode should be used?
- A. Local
- B. Monitor
- C. FlexConnect
- D. Sniffer

<!-- AI-ONLY -->
答案：C
中文大意：WAN 斷線時分公司 AP 仍能本地轉發，要用哪種 AP mode？
解析：FlexConnect 允許與 WLC 失聯時在本地繼續轉發。
- A 錯：Local（預設）所有流量隧道到 WLC，斷線就失效。
- B 錯：Monitor 只偵測 rogue，不服務 client。
- C 對。
- D 錯：Sniffer 專用於封包擷取。
<!-- /AI-ONLY -->

### Q22 [cdp-reading] [難度 2]
Refer to the output on SW1:

```
SW1# show cdp neighbors
Device ID  Local Intrfce  Holdtme  Capability  Platform    Port ID
R1         Gig 0/1        148      R S I       ISR4331     Gig 0/0/1
SW2        Gig 0/2        160      S I         WS-C2960    Gig 0/24
```

Which statement is true?
- A. SW1 Gi0/2 connects to Gi0/24 on SW2.
- B. SW1 Gi0/24 connects to Gi0/2 on SW2.
- C. R1 is a switch because it advertises the S capability.
- D. SW2 is a router because its Platform is WS-C2960.

<!-- AI-ONLY -->
答案：A
中文大意：從 CDP 鄰居輸出判斷連線關係。
解析：Local Intrfce 是自己這邊，Port ID 是對方那邊。
- A 對。
- B 錯：左右顛倒。
- C 錯：R1 是 R S I，主要是路由器（ISR）；有 S 只代表具備交換能力。
- D 錯：WS-C2960 是 Catalyst 交換器。
<!-- /AI-ONLY -->

---

## Domain 3：IP Connectivity（Q23–Q36）

### Q23 [route-selection] [難度 2]
A router has these routes:

```
O    10.1.0.0/16   [110/20]    via 172.16.0.1
D    10.1.2.0/26   [90/30720]   via 172.16.0.2
R    10.1.2.32/27  [120/2]      via 172.16.0.3
S    10.1.2.40/29  [1/0]        via 172.16.0.4
S*   0.0.0.0/0      [1/0]        via 172.16.0.5
```

What next hop does the router use for a packet destined to `10.1.2.37`?
- A. 172.16.0.2
- B. 172.16.0.3
- C. 172.16.0.4
- D. 172.16.0.5

<!-- AI-ONLY -->
答案：B
中文大意：目的 10.1.2.37 會走哪個 next hop？
解析：10.1.2.32/27 涵蓋 .32–.63，含 .37；10.1.2.40/29 涵蓋 .40–.47，不含 .37（驗算）。符合的有 /16、/26、/27 與 0.0.0.0/0，最長前綴為 /27 → RIP 的 172.16.0.3，不比 AD。
- A 錯：/26 較短。
- B 對。
- C 錯：/29 不包含 .37（陷阱）。
- D 錯：預設路由前綴最短，AD 小也沒用。
<!-- /AI-ONLY -->

### Q24 [ospf-cost] [難度 3]
All routers run OSPF with `auto-cost reference-bandwidth 10000` configured. R1 connects to R2 over GigabitEthernet, R2 connects to R3 over 10-Gigabit Ethernet, and R1 also connects to R3 directly over FastEthernet. The destination `172.16.3.0/24` is attached to a GigabitEthernet interface on R3. What is the OSPF cost for R1 to reach `172.16.3.0/24`?
- A. 3
- B. 11
- C. 21
- D. 110

<!-- AI-ONLY -->
答案：C
中文大意：參考頻寬改為 10000 Mbps 後，R1 到 172.16.3.0/24 的 OSPF 總 cost。
解析：cost = 10000 ÷ 頻寬（Mbps）：GE = 10、10GE = 1、FE = 100。經 R2：10 + 1 + 10（R3 的 LAN 介面）= 21；直連路徑 100 + 10 = 110。取最小 21（驗算）。
- A 錯：用預設 100 Mbps 參考頻寬時 GE、10GE 都是 1，三段 = 3，但本題已改參考頻寬。
- B 錯：漏算 R3 連到目的網路的介面 cost。
- C 對。
- D 錯：這是 FE 直連路徑，不是最小。
<!-- /AI-ONLY -->

### Q25 [eigrp-metric] [難度 3]
EIGRP uses default K values. R1 reaches `10.9.9.0/24` through three outgoing interfaces along the path: R1 (BW 1,000,000 Kbit, DLY 10 usec), R2 (BW 100,000 Kbit, DLY 100 usec), and R3 LAN (BW 1,000,000 Kbit, DLY 10 usec). What is the classic EIGRP metric on R1?
- A. 112
- B. 5632
- C. 56320
- D. 28672

<!-- AI-ONLY -->
答案：D
中文大意：計算 R1 到 10.9.9.0/24 的 classic EIGRP metric。
解析：metric = 256 × (10^7 ÷ 最小 BW(Kbps) + 總 delay(usec) ÷ 10) = 256 × (100 + 12) = 28672（驗算）。
- A 錯：忘了乘 256。
- B 錯：用了 GE 頻寬 1,000,000（應取最慢的 100,000）：256 × (10+12)。
- C 錯：delay 沒有除以 10。
- D 對。
<!-- /AI-ONLY -->

### Q26 [eigrp-fs] [難度 3]
Refer to the output:

```
R1# show ip eigrp topology
P 10.9.9.0/24, 1 successors, FD is 28672
        via 10.0.0.2 (28672/25600), GigabitEthernet0/0
        via 10.0.1.2 (33792/30208), GigabitEthernet0/1
        via 10.0.2.2 (35840/26624), GigabitEthernet0/2
```

Which neighbor is a feasible successor?
- A. 10.0.2.2
- B. 10.0.1.2
- C. Both 10.0.1.2 and 10.0.2.2
- D. Neither; only the successor is valid

<!-- AI-ONLY -->
答案：A
中文大意：哪個鄰居符合 feasible successor 條件？
解析：Feasibility condition：備援路徑的 reported distance（括號右側）必須小於 successor 的 FD（28672）。10.0.2.2：26624 < 28672 ✓；10.0.1.2：30208 > 28672 ✗。（FD 較大無妨，不是看自己的 FD。）
- A 對。
- B 錯：RD 30208 不小於 28672。
- C 錯：只有一個符合。
- D 錯：10.0.2.2 符合條件。
<!-- /AI-ONLY -->

### Q27 [ospf-2way] [難度 2]
Refer to the output on R3, which is on a broadcast segment:

```
R3# show ip ospf neighbor
Neighbor ID  Pri  State        Dead Time  Address    Interface
1.1.1.1      1    FULL/DR      00:00:35   10.0.0.1   Gi0/0
2.2.2.2      1    FULL/BDR     00:00:33   10.0.0.2   Gi0/0
4.4.4.4      1    2WAY/DROTHER 00:00:34   10.0.0.4   Gi0/0
```

R3 is also a DROther. Which statement about the neighbor 4.4.4.4 is true?
- A. There is an MTU mismatch between R3 and R4.
- B. R4 has a different area ID.
- C. The 2-Way state between two DROther routers is normal.
- D. R4's Hello and Dead timers do not match.

<!-- AI-ONLY -->
答案：C
中文大意：與 4.4.4.4 停在 2WAY/DROTHER，是否有問題？
解析：廣播網段上，DROther 之間只與 DR／BDR 形成 Full，彼此停在 2-Way 是正常。
- A 錯：MTU 不一致會卡在 ExStart／Exchange。
- B 錯：area 不一致根本看不到鄰居。
- C 對。
- D 錯：timer 不一致無法到 2-Way。
<!-- /AI-ONLY -->

### Q28 [ospf-adjacency] [難度 3]
R1 and R2 are on the same Ethernet segment and have no OSPF neighbors. Relevant output:

```
R1# show ip ospf interface gi0/0
  Area 0, Network Type BROADCAST, Cost: 1
  Timer intervals configured, Hello 10, Dead 40, Wait 40, Retransmit 5
R2# show ip ospf interface gi0/0
  Area 0, Network Type BROADCAST, Cost: 1
  Timer intervals configured, Hello 10, Dead 30, Wait 30, Retransmit 5
```

Which option is the cause?
- A. Area ID mismatch
- B. Dead interval mismatch
- C. MTU mismatch
- D. Network type mismatch

<!-- AI-ONLY -->
答案：B
中文大意：兩台沒有鄰居，從輸出判斷原因。
解析：Dead 40 vs 30，Hello／Dead 必須一致，鄰居不會形成。
- A 錯：兩邊都是 Area 0。
- B 對。
- C 錯：MTU 不一致會卡在 ExStart/Exchange，且至少看得到鄰居。
- D 錯：兩邊都是 BROADCAST；network type 不一致的徵兆是 FULL 卻缺路由。
<!-- /AI-ONLY -->

### Q29 [ospf-dr-election] [難度 3]
Four routers boot together on one broadcast segment:

| Router | Router ID | OSPF priority |
|---|---|---|
| R1 | 1.1.1.1 | 200 |
| R2 | 9.9.9.9 | 50 |
| R3 | 5.5.5.5 | 50 |
| R4 | 200.200.200.200 | 0 |

Which routers become the DR and BDR?
- A. DR R4, BDR R2
- B. DR R2, BDR R1
- C. DR R1, BDR R3
- D. DR R1, BDR R2

<!-- AI-ONLY -->
答案：D
中文大意：同時開機時誰是 DR、BDR？
解析：priority 大者勝，0 不參選：R1 (200) 為 DR；R2 與 R3 同為 50，比 Router ID，9.9.9.9 > 5.5.5.5 → R2 是 BDR。
- A 錯：priority 0 永不參選。
- B 錯：DR/BDR 順序反了。
- C 錯：BDR 同 priority 比 RID，R2 較大。
- D 對。
<!-- /AI-ONLY -->

### Q30 [ospf-router-id] [難度 3]
R1 has Loopback0 `10.0.0.1/32` (up), GigabitEthernet0/0 `192.168.1.1/24` (up) and GigabitEthernet0/1 `172.31.0.1/24` (up). OSPF process 1 has been running with an automatically selected Router ID and has FULL neighbors. An engineer enters `router-id 5.5.5.5` under `router ospf 1` and does not clear the process. Which Router ID does R1 currently use?
- A. 10.0.0.1
- B. 5.5.5.5
- C. 192.168.1.1
- D. 172.31.0.1

<!-- AI-ONLY -->
答案：A
中文大意：新 router-id 還沒生效前，R1 用的是哪個 RID？
解析：本題有 FULL 鄰居（process 正在使用舊 ID）；若沒有任何鄰接，IOS 可能立即套用新 ID。自動選取順序：手動 router-id > 最高 up Loopback > 最高 up 實體介面。原本選到 Loopback0 的 10.0.0.1（loopback 優先於數值更大的 192.168.1.1）。新設定須 `clear ip ospf process` 或重開機才生效。
- A 對。
- B 錯：尚未生效。
- C 錯：實體介面只有在沒有 loopback 時才考慮。
- D 錯：理由同 C。
<!-- /AI-ONLY -->

### Q31 [floating-static] [難度 2]
OSPF (AD 110) is the primary path to `10.50.0.0/16`. An administrator wants a static route to a backup ISP that is installed only when the OSPF route disappears. Which administrative distance should be configured on the static route?
- A. 1
- B. 90
- C. 115
- D. 109

<!-- AI-ONLY -->
答案：C
中文大意：浮動靜態路由的 AD 應設多少？
解析：AD 必須嚴格大於 OSPF 的 110，才不會在 OSPF 存在時被安裝。
- A 錯：預設 AD 1 會壓過 OSPF。
- B 錯：90 < 110 同樣優先。
- C 對：115 > 110。
- D 錯：109 < 110 仍然優先。
<!-- /AI-ONLY -->

### Q32 [route-table-ecmp] [難度 2]
Refer to the routing table of R1:

```
Gateway of last resort is 10.0.9.1 to network 0.0.0.0
S*    0.0.0.0/0 [1/0] via 10.0.9.1
O     172.16.0.0/16 [110/30] via 10.0.0.2, 00:10:11, GigabitEthernet0/0
                    [110/30] via 10.0.1.2, 00:10:11, GigabitEthernet0/1
```

Which two statements are true for traffic destined to `172.16.4.4`? (Choose two.)
- A. The default route is used because its AD of 1 is lower than 110.
- B. Traffic is load balanced across Gi0/0 and Gi0/1.
- C. Traffic is sent only out Gi0/1.
- D. The default route is not used because 172.16.0.0/16 is a longer match.
- E. The packet is dropped because two equal routes conflict.

<!-- AI-ONLY -->
答案：B、D
中文大意：選兩個關於去往 172.16.4.4 的正確敘述。
解析：/16 比 /0 更長 → 先贏（AD 不出場）；兩條 cost 相同的 OSPF 路由 → ECMP。
- A 錯：前綴不同時不比 AD。
- B 對。
- C 錯：兩個出口都會用。
- D 對。
- E 錯：相同 metric 是正常的負載平衡，不是衝突。
<!-- /AI-ONLY -->

### Q33 [ipv6-static] [難度 3]
R1 reaches R2 through GigabitEthernet0/1. The only known address of R2 on this link is its link-local address `FE80::2`. IPv6 routing is enabled. Which command correctly installs a static route to `2001:db8:2::/64` that uses FE80::2 as the next hop?
- A. `ipv6 route 2001:db8:2::/64 FE80::2`
- B. `ipv6 route 2001:db8:2::/64 GigabitEthernet0/1 FE80::2`
- C. `ipv6 route 2001:db8:2::/64 GigabitEthernet0/1`
- D. `ip route 2001:db8:2::/64 FE80::2`

<!-- AI-ONLY -->
答案：B
中文大意：只知道對端 link-local 時，正確的 IPv6 靜態路由指令。
解析：link-local next hop 必須同時指定 exit interface（fully specified）。
- A 錯：IOS 會要求指定介面，因為 link-local 在不同介面可重複。
- B 對。
- C 錯：只指定出口介面雖可被接受，但沒有以 FE80::2 當 next hop（每個目的地都要靠 NDP 解析，不建議用於 Ethernet）；題目要求以 FE80::2 為 next hop。
- D 錯：`ip route` 是 IPv4 指令。
<!-- /AI-ONLY -->

### Q34 [hsrp-verify] [難度 3]
R1 (10.1.10.2) and R2 (10.1.10.3) run HSRP group 10. R1 booted first with the default priority. An engineer configured R2 with a higher priority and now sees:

```
R2# show standby brief
Interface  Grp  Pri P State    Active      Standby  Virtual IP
Gi0/0      10   110   Standby  10.1.10.2   local    10.1.10.254
```

R2 should be the active router. What is the cause?
- A. HSRP priority is lower on R2 than on R1.
- B. The virtual IP address is in the wrong subnet.
- C. HSRPv1 cannot be used with group 10.
- D. Preempt is not configured on R2.

<!-- AI-ONLY -->
答案：D
中文大意：R2 priority 110 卻只是 Standby，原因？
解析：HSRP 預設不 preempt，先開機的 R1（priority 預設 100）保持 Active；R2 的 P 欄位沒有 `P`，需設 `standby 10 preempt`。
- A 錯：R2 為 110，R1 預設 100。
- B 錯：10.1.10.254 在 10.1.10.0/24 內。
- C 錯：HSRPv1 群組範圍 0–255，10 合法。
- D 對。
<!-- /AI-ONLY -->

### Q35 [static-route] [難度 2]
A remote LAN contains servers `192.168.50.100` through `192.168.50.120` and uses a /27 mask. The next hop 10.0.0.2 is directly connected. Which command correctly creates a static route to that LAN?
- A. `ip route 192.168.50.96 255.255.255.224 10.0.0.2`
- B. `ip route 192.168.50.100 255.255.255.224 10.0.0.2`
- C. `ip route 192.168.50.64 255.255.255.224 10.0.0.2`
- D. `ip route 192.168.50.96 255.255.255.240 10.0.0.2`

<!-- AI-ONLY -->
答案：A
中文大意：為 /27 子網建立正確的靜態路由。
解析：/27 block 32，.100 落在 96–127 → 網路 192.168.50.96，遮罩 255.255.255.224（驗算）。
- A 對。
- B 錯：不是網路位址（主機位元不為 0），IOS 會拒絕。
- C 錯：.64 是另一個子網（64–95）。
- D 錯：/28 只涵蓋 .96–.111，.120 不在內。
<!-- /AI-ONLY -->

### Q36 [packet-flow] [難度 3]
PC1 (192.168.1.10) pings PC2 (172.16.5.20) for the first time. PC1's default gateway is R1 Gi0/0 (192.168.1.1, MAC `0000.0C11.1111`). R1 Gi0/1 is 10.0.12.1 (MAC `0000.0C11.2222`), R2 Gi0/0 is 10.0.12.2 (MAC `0000.0C22.1111`), and PC2 is behind R2. Match, in order: (i) the target IP in PC1's ARP request, (ii) the destination MAC of the ICMP echo frame leaving PC1, (iii) the source IP in the packet on the R1–R2 link.

- A. (i) 172.16.5.20; (ii) 0000.0C11.1111; (iii) 192.168.1.10
- B. (i) 192.168.1.1; (ii) 0000.0C22.1111; (iii) 192.168.1.10
- C. (i) 192.168.1.1; (ii) 0000.0C11.1111; (iii) 192.168.1.10
- D. (i) 192.168.1.1; (ii) 0000.0C11.1111; (iii) 10.0.12.1

<!-- AI-ONLY -->
答案：C
中文大意：依序回答 ARP 目標 IP、第一段 frame 目的 MAC、R1–R2 線路上的來源 IP。
解析：遠端目的地時，PC 對 default gateway 做 ARP 並以其 MAC 封裝；IP 位址全程不變，MAC 每一跳重寫。
- A 錯：ARP 問的是下一跳（gateway），不是最終目的地。
- B 錯：第一段 frame 的目的 MAC 是 R1 Gi0/0，不是 R2。
- C 對。
- D 錯：沒有 NAT，來源 IP 全程不變。
<!-- /AI-ONLY -->

---

## Domain 4：IP Services（Q37–Q41）

### Q37 [pat-reading] [難度 2]
Refer to the output on the edge router:

```
R1# show ip nat translations
Pro  Inside global      Inside local       Outside local      Outside global
tcp  203.0.113.2:1025   10.1.1.10:51200    198.51.100.7:443   198.51.100.7:443
tcp  203.0.113.2:1026   10.1.1.11:49822    198.51.100.7:443   198.51.100.7:443
```

Which statement is true?
- A. The web server sees the source 10.1.1.10:51200.
- B. The web server sees the first host as 203.0.113.2:1025.
- C. 203.0.113.2 is the inside local address of both hosts.
- D. The output shows dynamic NAT without overload.

<!-- AI-ONLY -->
答案：B
中文大意：從 NAT 轉換表判斷正確敘述。
解析：Inside global＝內網主機被外界看到的位址。兩台共用同一個 global IP、靠 port 區分 → PAT（overload）。
- A 錯：10.1.1.10 是 inside local，外界看不到。
- B 對。
- C 錯：203.0.113.2 是 inside global。
- D 錯：沒有 overload 無法共用同一個 IP 並以 port 區分。
<!-- /AI-ONLY -->

### Q38 [dhcp-relay] [難度 2]
Clients are on `192.168.10.0/24` behind R1 Gi0/1 (192.168.10.1). The DHCP server 10.0.0.50 is reached through R1 Gi0/0. Clients receive APIPA addresses. Where should the configuration be applied?
- A. Gi0/0: `ip helper-address 10.0.0.50`
- B. Gi0/1: `ip helper-address 192.168.10.1`
- C. Gi0/0: `ip helper-address 192.168.10.1`
- D. Gi0/1: `ip helper-address 10.0.0.50`

<!-- AI-ONLY -->
答案：D
中文大意：DHCP relay 要設在哪個介面、填哪個位址？
解析：`ip helper-address` 設在面向 client 的介面，填 DHCP server 的 IP，讓 broadcast Discover 轉為 unicast 給 server。
- A 錯：Gi0/0 不是收到 client broadcast 的介面。
- B 錯：填的是自己的位址，不是 server。
- C 錯：介面與位址都錯。
- D 對。
<!-- /AI-ONLY -->

### Q39 [syslog-levels] [難度 2]
A router is configured with `logging buffered 3`. Which two messages are stored in the buffer? (Choose two.)
- A. `%LINEPROTO-5-UPDOWN`
- B. `%SYS-2-MALLOCFAIL`
- C. `%SYS-6-CLOCKUPDATE`
- D. `%LINK-3-UPDOWN`
- E. `%SYS-5-CONFIG_I`

<!-- AI-ONLY -->
答案：B、D
中文大意：`logging buffered 3` 會記錄哪兩則訊息？
解析：訊息中間的數字是 severity；設定為 3 會記錄 0–3（該級與更嚴重）。B 是 2（critical）、D 是 3（error）。
- A 錯：5 (notification) 較輕微。
- B 對。
- C 錯：6 (informational)。
- D 對。
- E 錯：5。
<!-- /AI-ONLY -->

### Q40 [qos-dscp] [難度 2]
Which decimal DSCP value corresponds to AF23?
- A. 18
- B. 20
- C. 22
- D. 46

<!-- AI-ONLY -->
答案：C
中文大意：AF23 的十進位 DSCP 值。
解析：AFxy = 8x + 2y，x = 2、y = 3 → 22（驗算）。
- A 錯：18 是 AF21。
- B 錯：20 是 AF22。
- C 對。
- D 錯：46 是 EF。
<!-- /AI-ONLY -->

### Q41 [ssh-config] [難度 2]
An administrator enters `crypto key generate rsa` on a new switch named SW1 and the command is rejected. Which missing configuration is the cause?
- A. `ip domain-name lab.example`
- B. `ip ssh version 2`
- C. `login local` on the VTY lines
- D. `transport input ssh` on the VTY lines

<!-- AI-ONLY -->
答案：A
中文大意：產生 RSA key 被拒絕，缺少哪項設定？
解析：產生 RSA key 需要 hostname 與 domain name（FQDN）；IOS 會提示先設定 domain-name。
- A 對。
- B 錯：版本設定不影響 key 產生。
- C、D 錯：VTY 設定是 key 建好之後讓使用者登入用的。
<!-- /AI-ONLY -->

---

## Domain 5：Security Fundamentals（Q42–Q49）

### Q42 [acl-wildcard] [難度 3]
Refer to the ACL:

```
access-list 5 permit 172.16.20.0 0.0.7.255
```

Which source address is NOT permitted?
- A. 172.16.16.9
- B. 172.16.19.250
- C. 172.16.23.1
- D. 172.16.24.1

<!-- AI-ONLY -->
答案：D
中文大意：哪個來源位址不被此 ACL 允許？
解析：wildcard 0.0.7.255 忽略第 3 個 octet 的低 3 bit，實際涵蓋 172.16.16.0–172.16.23.255（驗算）。
- A、B、C 都在範圍內，被 permit。
- D 不在範圍（24.x），落入 implicit deny。
<!-- /AI-ONLY -->

### Q43 [acl-troubleshoot] [難度 3]
Users in `10.1.1.0/24` can browse `http://` sites but not `https://` sites. ACL WEB-OUT is applied inbound on the LAN interface.

```
R1# show access-lists
Extended IP access list WEB-OUT
    10 permit tcp 10.1.1.0 0.0.0.255 any eq www (1840 matches)
    20 permit udp 10.1.1.0 0.0.0.255 any eq domain (520 matches)
```

What is the cause?
- A. The `established` keyword is required.
- B. No entry permits TCP 443, so the implicit deny drops it.
- C. `eq www` also matches port 443.
- D. Entry 20 must be placed above entry 10.

<!-- AI-ONLY -->
答案：B
中文大意：http 可以、https 不行，原因？
解析：www = TCP 80；沒有任何 ACE 允許 TCP 443，落到結尾的 implicit deny。修正：加 `permit tcp 10.1.1.0 0.0.0.255 any eq 443`。
- A 錯：established 比對回程流量，與此無關。
- C 錯：www 只等於 80。
- D 錯：兩行不重疊，順序無影響。
<!-- /AI-ONLY -->

### Q44 [port-security] [難度 3]
Refer to the output:

```
SW1# show port-security interface fa0/5
Port Security              : Enabled
Port Status                : Secure-up
Violation Mode             : Restrict
Aging Time                 : 0 mins
Aging Type                 : Absolute
Maximum MAC Addresses      : 2
Total MAC Addresses        : 2
Sticky MAC Addresses       : 2
Last Source Address:Vlan   : 0050.7966.6a01:10
Security Violation Count   : 37
```

Which two statements are true? (Choose two.)
- A. The port is err-disabled and requires `shutdown` then `no shutdown`.
- B. Frames from unknown MACs are dropped while the port stays up and the counter increments.
- C. Sticky addresses are automatically saved to startup-config.
- D. The sticky addresses are lost after a reload unless the configuration is saved.
- E. Aging Time 0 means secure addresses age out immediately.

<!-- AI-ONLY -->
答案：B、D
中文大意：選兩個正確敘述。
解析：
- A 錯：Secure-up 表示未 err-disabled；restrict 不關閉介面。
- B 對：restrict 丟違規 frame、記 syslog、計數增加。
- C 錯：sticky 寫入 running-config，需自行 `write memory`。
- D 對。
- E 錯：Aging 0 代表不老化。
<!-- /AI-ONLY -->

### Q45 [dhcp-snooping] [難度 3]
After DHCP snooping is enabled on SW1 for VLAN 10, clients get no addresses. The legitimate DHCP server connects via Gi0/24.

```
SW1# show ip dhcp snooping
Switch DHCP snooping is enabled
DHCP snooping is configured on following VLANs: 10
Interface   Trusted  Allow option  Rate limit (pps)
Fa0/1       no       yes           unlimited
Gi0/24      no       yes           unlimited
```

What is the cause and fix?
- A. The VLAN must be removed from snooping.
- B. Rate limiting is too low; increase it to 100 pps.
- C. No port is trusted, so server messages are dropped; configure `ip dhcp snooping trust` on Gi0/24.
- D. Enable `ip arp inspection trust` on Gi0/24.

<!-- AI-ONLY -->
答案：C
中文大意：開啟 snooping 後 client 拿不到 IP，原因與修正。
解析：Untrusted 埠會丟棄 OFFER／ACK／NAK；Gi0/24 通往合法 server，要設 trust。
- A 錯：移除 VLAN 等於關掉保護。
- B 錯：速率顯示 unlimited。
- C 對。
- D 錯：那是 DAI 的設定，不影響 DHCP。
<!-- /AI-ONLY -->

### Q46 [dai] [難度 3]
DAI is enabled for VLAN 10 and depends on the DHCP snooping binding table. A printer with static IP `10.1.10.50` (MAC `0011.2233.4455`) on Fa0/9 has its ARP packets dropped. Which solution keeps DAI protection for the other hosts?
- A. Create an ARP ACL permitting the printer's IP-MAC pair and apply `ip arp inspection filter` to VLAN 10.
- B. Enter `ip dhcp snooping trust` on Fa0/9.
- C. Enter `ip arp inspection limit rate 100` on Fa0/9.
- D. Enter `ip arp inspection validate dst-mac` globally.

<!-- AI-ONLY -->
答案：A
中文大意：靜態 IP 設備 ARP 被丟，如何處理且不降低對其他主機的保護？
解析：靜態 IP 主機不在 binding table，需 `arp access-list` 加上 `ip arp inspection filter <name> vlan 10`。
- A 對。
- B 錯：DHCP snooping trust 不影響 ARP 檢查。
- C 錯：限速與是否被丟棄無關。
- D 錯：額外驗證只會更嚴格。
<!-- /AI-ONLY -->

### Q47 [aaa-tacacs] [難度 2]
Which two statements about TACACS+ are true? (Choose two.)
- A. It uses UDP ports 1812 and 1813.
- B. It separates authentication, authorization, and accounting.
- C. It encrypts only the password field.
- D. It uses TCP port 49.
- E. It combines authentication and authorization in one exchange.

<!-- AI-ONLY -->
答案：B、D
中文大意：選兩個關於 TACACS+ 的正確敘述。
解析：TACACS+ 使用 TCP 49、完整分離三個 A（可逐條指令授權）、加密整個封包本文。
- A 錯：UDP 1812／1813 是 RADIUS。
- C 錯：只加密密碼的是 RADIUS。
- E 錯：合併 authn/authz 的是 RADIUS。
<!-- /AI-ONLY -->

### Q48 [attack-matching] [難度 2]
Match the descriptions, in order:

1. Many DHCPDISCOVER messages with spoofed source MACs exhaust the address pool.
2. Forged ARP replies map the gateway IP to the attacker's MAC.
3. Small requests with the victim's spoofed source IP trigger large responses toward the victim.

- A. 1 ARP spoofing; 2 DHCP starvation; 3 reflection and amplification
- B. 1 DHCP starvation; 2 ARP spoofing; 3 reflection and amplification
- C. 1 DHCP starvation; 2 ARP spoofing; 3 phishing
- D. 1 rogue DHCP server; 2 ARP spoofing; 3 reflection and amplification

<!-- AI-ONLY -->
答案：B
中文大意：依序配對三種攻擊。
解析：1＝DHCP starvation；2＝ARP spoofing（MITM）；3＝reflection/amplification。
- A 錯：1、2 對調。
- C 錯：3 不是 phishing（那是社交工程）。
- D 錯：1 是耗盡位址池，rogue DHCP 是冒牌 server 回 OFFER。
<!-- /AI-ONLY -->

### Q49 [mfa] [難度 1]
Which login is an example of multi-factor authentication?
- A. Password and PIN
- B. Fingerprint and facial recognition
- C. Two different passwords
- D. Password and a one-time code from the user's phone app

<!-- AI-ONLY -->
答案：D
中文大意：哪一種登入屬於 MFA？
解析：MFA 要跨兩類因素（Know／Have／Are）。D＝Know ＋ Have。
- A 錯：兩者都是 Know。
- B 錯：兩者都是 Are。
- C 錯：同為 Know。
<!-- /AI-ONLY -->

---

## Domain 6：Automation and Programmability（Q50–Q55）

### Q50 [json] [難度 2]
Which snippet is valid JSON?
- A. `{'name': "R1", "ports": 4}`
- B. `{"name": "R1", "up": True}`
- C. `{"name": "R1", "ports": [1, 2, 3], "up": true, "note": null}`
- D. `{"name": "R1", "ports": [1, 2, 3,],}`

<!-- AI-ONLY -->
答案：C
中文大意：哪一段是合法 JSON？
解析：
- A 錯：key 不可用單引號。
- B 錯：boolean 必須小寫 `true`。
- C 對。
- D 錯：不允許尾端逗號。
<!-- /AI-ONLY -->

### Q51 [rest-status] [難度 2]
A script presents a valid, unexpired token and receives HTTP `403`. What does this indicate?
- A. The client was authenticated but is not permitted to access the resource.
- B. The token is missing or invalid.
- C. The resource does not exist.
- D. The server failed internally.

<!-- AI-ONLY -->
答案：A
中文大意：token 有效卻收到 403，代表什麼？
解析：403 Forbidden＝已驗證但沒有權限。
- B 錯：那是 401。
- C 錯：那是 404。
- D 錯：伺服器錯誤是 5xx。
<!-- /AI-ONLY -->

### Q52 [planes] [難度 2]
Match, in order, each function with its plane: (1) NAT translating a packet, (2) OSPF building the routing table, (3) an SSH session configuring the device.

- A. 1 control; 2 data; 3 management
- B. 1 data; 2 control; 3 management
- C. 1 data; 2 management; 3 control
- D. 1 management; 2 control; 3 data

<!-- AI-ONLY -->
答案：B
中文大意：NAT、OSPF、SSH 各屬哪個 plane。
解析：NAT 在轉送路徑上處理封包 → data plane；OSPF 建表 → control plane；SSH 管理設備 → management plane。
- A、C、D 都把至少兩項對錯。
<!-- /AI-ONLY -->

### Q53 [sdn-interfaces] [難度 2]
Which two statements about SDN interfaces are true? (Choose two.)
- A. A REST API is a typical northbound interface.
- B. The northbound interface connects the controller to the network devices.
- C. OpenFlow is a northbound interface.
- D. A northbound interface is a physical port on the controller.
- E. NETCONF can serve as a southbound interface between a controller and a device.

<!-- AI-ONLY -->
答案：A、E
中文大意：選兩個關於 SDN 介面的正確敘述。
解析：
- A 對：NBI 為 App ↔ controller，常見 REST API。
- B 錯：controller ↔ 設備是 SBI。
- C 錯：OpenFlow 是 SBI。
- D 錯：NBI 是軟體介面。
- E 對。
<!-- /AI-ONLY -->

### Q54 [config-mgmt] [難度 2]
A team wants a tool that is agentless, pushes changes over SSH, and uses YAML playbooks. Which tool fits?
- A. Puppet
- B. Chef
- C. Terraform
- D. Ansible

<!-- AI-ONLY -->
答案：D
中文大意：agentless、push、YAML playbook 是哪個工具？
解析：
- A 錯：Puppet 需 agent、pull、用 manifest。
- B 錯：Chef 需 agent、pull、用 recipe。
- C 錯：Terraform 用 HCL。
- D 對：Ansible。
<!-- /AI-ONLY -->

### Q55 [sd-access] [難度 3]
Match the Cisco SD-Access technology with its role, in order: (1) VXLAN, (2) LISP, (3) Cisco TrustSec (SGT).

- A. 1 data plane encapsulation; 2 control plane (EID-to-RLOC mapping); 3 policy
- B. 1 control plane; 2 data plane; 3 policy
- C. 1 policy; 2 control plane; 3 data plane
- D. 1 data plane encapsulation; 2 policy; 3 control plane

<!-- AI-ONLY -->
答案：A
中文大意：配對 VXLAN、LISP、TrustSec 的角色。
解析：VXLAN＝overlay 資料平面（UDP 4789）；LISP＝控制平面；TrustSec/SGT＝策略。
- B、C、D 皆把其中角色對調。
<!-- /AI-ONLY -->

---

## 來源

- 題目內容以 ch01–ch13 的 quiz 與 cheatsheet 為準；計算題以 `python3 -I`（`ipaddress`）驗算。
- DSCP AF 值：IANA DSCP Registry https://www.iana.org/assignments/dscp-registry 、Cisco QoS DSCP 說明 https://www.cisco.com/c/en/us/support/docs/quality-of-service-qos/qos-packet-marking/10103-dscpvalues.html
- DAI 與 ARP ACL：Cisco Configuring Dynamic ARP Inspection https://www.cisco.com/c/en/us/td/docs/Sanity_test/INC9625337/b_1710_sec_9300_cg1/m9_1710_sec_dynamic_arp_cg.html
- BPDU Guard／err-disable：Cisco tech note https://www.cisco.com/en/US/tech/tk389/tk621/technologies_tech_note09186a008009482f.shtml 、Cisco Community https://community.cisco.com/t5/switching/error-message-bpdu-port-errdisabled/m-p/1022815
- `crypto key generate rsa` 需 hostname 與 domain-name：Cisco IOS Security Command Reference https://www3-realm.cisco.com/en/US/docs/ios-xml/ios/security/a1/sec-a1-xe-3se-3850-cr-book_chapter_0110.html 、Cisco Community https://community.cisco.com/t5/routing/crypto-key-generate-rsa-please-define-a-hostname-other-than/m-p/3230770
- RFC 5952（IPv6 文字表示）https://www.rfc-editor.org/rfc/rfc5952 ；RFC 8200／4291（IPv6 位址、EUI-64）https://www.rfc-editor.org/rfc/rfc4291
- OSPF Router ID 選取與 `router-id` 變更需 reset：Cisco Community 討論與 https://blog.ipspace.net/2009/04/ospf-router-id-selection-all-details/ ；實際行為以官方文件與平台為準。

---

## 事實查核紀錄

審題方式：每題先不看答案自行推導，再與答案鍵比對；計算題以 `python3 -I`（ipaddress）重算。結果：55 題答案鍵皆正確（Q2、Q3、Q4、Q5、Q15、Q16、Q24、Q25、Q35、Q40、Q42 重算一致）；領域表（11/11/14/5/8/6 = 55）與選兩個清單（9 題）核對無誤；各概念皆能在 content/ch01–ch13 找到對應教學。

已修正：
- Q7：`show interfaces` 計數器改成真實排版（collisions 在 output errors 行、late collision 在 babbles 行），原本把兩者擠在同一行不真實。
- Q16：`Bridge ID` 輸出改為真實的兩行排版（Priority 行 + Address 行）。
- Q30：補上「有 FULL 鄰居」；否則無鄰接時 IOS 可能立即套用新 router-id，題幹會有歧義。
- Q33：題幹明確要求「以 FE80::2 為 next hop」，因為只指定出口介面（選項 C）在 IOS 也能安裝，原題幹會有兩個可辯護答案；解析同步修正。
- Q13：解析補註實機上 CDP／PVST+ 會另外報 native VLAN 不一致，但不影響答案。

已查證（無需修改）：
- BPDU Guard syslog（`%SPANTREE-2-BLOCK_BPDUGUARD` 與 `%PM-4-ERR_DISABLE`）：Cisco tech note／Community 確認格式；部分平台前綴不同（如 SPANTREE-SP-2），本專案 ch06 教材使用同一寫法。
- `% Please define a domain-name first.`：Cisco Community 與 IOS 命令參考確認；產生預設 key pair 需 hostname 與 domain name（使用 label 時例外），本題交換器已命名 SW1，故缺的是 domain-name。
- 其餘固定值（TACACS+ TCP 49、RADIUS UDP 1812/1813、TFTP UDP 69、HSRP 預設 priority 100 且預設不 preempt、RIP AD 120／EIGRP 90／OSPF 110、STP short cost GE 4／FE 19、EIGRP 預設 K 值公式、syslog 嚴重等級、AF23 = 22、VXLAN UDP 4789）依 RFC／Cisco 文件與專案教材一致。

未能逐字驗證：
- 各 CLI 輸出（show port-security、show ip dhcp snooping、show standby brief、show etherchannel summary 等）的欄位間距是依記憶與教材重建，欄位名稱與語意正確，但空白排版可能與特定 IOS 版本略有差異。
- Q29：實機同時開機的 DR 選舉有時序因素，本題依「同時開機」的題設處理。
