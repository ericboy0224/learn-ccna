# Chapter 2 Quiz · Ethernet Street

> **Dr. Dot:** "This quiz has 15 questions. Select the best answer unless the question says *Choose two.* Multiple-answer questions require every correct option. Passing score: 12 / 15 (80%)."

---

### Q1 [ethernet-frame] [難度 1]
Which field of an Ethernet frame allows the receiving device to synchronize its receive clock?

A. FCS
B. Type
C. Preamble
D. SFD

<!-- AI-ONLY -->
答案：C
解析：Preamble 是 7 bytes 交替的 `10101010`，用來同步接收端時脈。SFD（1 byte，`10101011`）只是標示前導碼結束；FCS 在 trailer，用 CRC 偵測錯誤；Type 指出封裝的協定（如 0x0800 ＝ IPv4）。
中文大意：哪個 Ethernet frame 欄位讓接收端同步時脈？
<!-- /AI-ONLY -->

### Q2 [mac-address] [難度 1]
What is the OUI of the MAC address `3C5A.B4F1.0A22`?

A. 3C5A
B. 3C5A.B4
C. B4F1.0A22
D. 3C5A.B4F1

<!-- AI-ONLY -->
答案：B
解析：OUI 是 MAC 位址前 24 bits（前 3 bytes＝前 6 個十六進位字元）：`3C5A.B4`。注意切點落在第二組中間。A 只有 16 bits；D 有 32 bits；C 是後半段（device-specific，後 24 bits 為 `F1.0A22`，這個選項還含 B4）。
中文大意：這個 MAC 位址的 OUI 是什麼？
<!-- /AI-ONLY -->

### Q3 [mac-learning] [難度 1]
Which field of a received Ethernet frame does a switch use to populate its MAC address table?

A. Destination MAC address
B. Source MAC address
C. Type
D. Preamble

<!-- AI-ONLY -->
答案：B
解析：交換器看 **source MAC** 並記下「這個 MAC 從哪個 interface 收到」，也就是學習（learning）；destination MAC 用來決定轉送（forward）或氾洪（flood）。
中文大意：交換器用 frame 的哪個欄位建立 MAC table？
<!-- /AI-ONLY -->

### Q4 [flooding] [難度 1]
Which two types of frames does a switch flood out of all interfaces except the one on which the frame was received? **Choose two.**

A. Known unicast
B. Unknown unicast
C. Broadcast
D. Frames with a valid FCS and a destination in the MAC address table

<!-- AI-ONLY -->
答案：B、C
解析：Unknown unicast（目的 MAC 不在表中）與 broadcast（`FFFF.FFFF.FFFF`）會 flood。A 與 D 描述的是 known unicast，只會從表中對應的 interface 送出。
中文大意：交換器會把哪兩種 frame 從除了入口外的所有 interface 送出？（選兩個）
<!-- /AI-ONLY -->

### Q5 [mac-address-table] [難度 2]
SW2 has the following MAC address table. A frame with the destination MAC address `0c2f.b02e.7400` arrives on interface Gi0/1. SW2 has Fa0/1, Fa0/2 and Gi0/1 in use.

```
SW2#show mac address-table
          Mac Address Table
-------------------------------------------

Vlan    Mac Address       Type        Ports
----    -----------       --------    -----

   1    0c2f.b011.9d00    DYNAMIC     Gi0/1
   1    0c2f.b06a.3900    DYNAMIC     Fa0/1
Total Mac Addresses for this criterion: 2
```

What does SW2 do with the frame?

A. It forwards the frame out of Gi0/1 only.
B. It drops the frame because the destination MAC address is not in the table.
C. It floods the frame out of Fa0/1 and Fa0/2.
D. It floods the frame out of Gi0/1, Fa0/1 and Fa0/2.

<!-- AI-ONLY -->
答案：C
解析：目的 `0c2f.b02e.7400` 不在表中 → unknown unicast → flood 到「除了接收埠 Gi0/1 以外」的所有 interface，也就是 Fa0/1 與 Fa0/2。D 錯在包含入口 Gi0/1；B 錯，交換器不會因為查不到就丟棄；A 把 frame 送回入口。
中文大意：目的 MAC 不在 MAC table，交換器怎麼處理？
<!-- /AI-ONLY -->

### Q6 [arp] [難度 2]
PC1 (192.168.1.1) pings PC3 (192.168.1.3) on the same LAN for the first time. PC1's ARP table has no entry for PC3. Which two statements are true? **Choose two.**

A. PC1 sends an ARP request with the destination MAC address `FFFF.FFFF.FFFF`.
B. PC3 answers with an ARP reply that is sent as a broadcast.
C. PC1 sends the ICMP echo request before it sends the ARP request.
D. The Ethernet Type field of the ARP request is `0x0806`.
E. PC1 stores the answer in its MAC address table.

<!-- AI-ONLY -->
答案：A、D
解析：ARP request 是 broadcast（目的 MAC 全 F），Ethernet Type 為 0x0806（IPv4 是 0x0800、IPv6 是 0x86DD）。B 錯：ARP reply 是 unicast。C 錯：echo request 是 unicast，必須先知道目的 MAC，所以先 ARP。E 錯：答案存進的是 ARP table，MAC address table 是交換器的。
中文大意：PC1 第一次 ping 同網段的 PC3，哪兩項敘述正確？（選兩個）
<!-- /AI-ONLY -->

### Q7 [arp-table] [難度 2]
Which command produced the following output?

```
Interface: 192.168.1.1 --- 0x4
  Internet Address      Physical Address      Type
  192.168.1.3           0c-2f-b0-6a-39-00     dynamic
  192.168.1.255         ff-ff-ff-ff-ff-ff     static
```

A. show mac address-table
B. show ip interface brief
C. arp -a
D. show interfaces status

<!-- AI-ONLY -->
答案：C
解析：欄位 Internet Address／Physical Address／Type 是電腦的 ARP table，指令是 `arp -a`（Windows、macOS、Linux 都可用）。交換器的 `show mac address-table` 欄位是 Vlan／Mac Address／Type／Ports。`static` 是系統預設項目（例如廣播），`dynamic` 是透過 ARP request/reply 學到。
中文大意：下列輸出是哪個指令產生的？
<!-- /AI-ONLY -->

### Q8 [frame-size] [難度 2]
A host sends a 28-byte IPv4 packet over Ethernet. How many bytes of padding does the host add to the Ethernet payload?

A. 0
B. 18
C. 36
D. 46

<!-- AI-ONLY -->
答案：B
解析：Ethernet frame 最小 64 bytes（不含 Preamble/SFD），header＋trailer 共 18 bytes，所以 payload 最少 46 bytes。46 − 28 ＝ 18 bytes 的 padding（全是 0）。
中文大意：28-byte 的封包放進 Ethernet frame 要補多少 padding？
<!-- /AI-ONLY -->

### Q9 [ipv4-classes] [難度 2]
A host is configured with the address `129.221.23.13` and the default classful prefix length. Which statement is true?

A. The network is Class B; the broadcast address is `129.221.255.255`; the network supports 65,534 hosts.
B. The network is Class B; the broadcast address is `129.221.23.255`; the network supports 254 hosts.
C. The network is Class A; the broadcast address is `129.255.255.255`; the network supports 16,777,214 hosts.
D. The network is Class C; the broadcast address is `129.221.23.255`; the network supports 254 hosts.

<!-- AI-ONLY -->
答案：A
解析：第一個 octet 129 落在 128–191 → Class B，預設 /16（255.255.0.0）。網路位址 129.221.0.0、廣播 129.221.255.255、可用主機 2^16 − 2 ＝ 65,534。其他選項的 class 或前綴長度與第一個 octet 不符。
中文大意：129.221.23.13 用預設 classful 前綴，網路 class、廣播位址與最大主機數是什麼？
<!-- /AI-ONLY -->

### Q10 [private-ipv4] [難度 2]
Which two IPv4 addresses are private addresses defined in RFC 1918? **Choose two.**

A. 172.32.1.1
B. 172.20.1.1
C. 169.254.3.3
D. 192.168.200.5
E. 11.0.0.1

<!-- AI-ONLY -->
答案：B、D
解析：RFC 1918 範圍：10.0.0.0/8、172.16.0.0/12（172.16.0.0–172.31.255.255）、192.168.0.0/16。172.20.1.1 與 192.168.200.5 符合。172.32.1.1 超出 /12；169.254.0.0/16 是 APIPA（link-local）；11.0.0.1 是公網位址。
中文大意：哪兩個是 RFC 1918 私有位址？（選兩個）
<!-- /AI-ONLY -->

### Q11 [interface-status] [難度 2]
Refer to the output. Users on the 192.168.1.0/24 LAN cannot reach R1.

```
R1#show ip interface brief
Interface                  IP-Address      OK? Method Status                Protocol
GigabitEthernet0/0         192.168.1.254   YES manual administratively down down
GigabitEthernet0/1         unassigned      YES unset  administratively down down
```

Which action resolves the problem?

A. Enter the `no shutdown` command in interface configuration mode on GigabitEthernet0/0.
B. Enter the `shutdown` command on GigabitEthernet0/0.
C. Replace the Ethernet cable connected to GigabitEthernet0/0.
D. Enter the `duplex auto` command on GigabitEthernet0/0.

<!-- AI-ONLY -->
答案：A
解析：Status ＝ `administratively down` 表示介面被 `shutdown`（路由器介面預設即是）。IP 已設定（Method manual），只差 `interface g0/0` → `no shutdown`。C 是 down/down（沒接線）才要檢查；B 是反向；D 與 shutdown 無關。
中文大意：從 show ip interface brief 輸出看，要用什麼動作修復？
<!-- /AI-ONLY -->

### Q12 [duplex-autoneg] [難度 3]
SW1 interface Fa0/1 uses the default speed and duplex settings. The neighbor SW2 interface Fa0/1 has autonegotiation disabled and is manually configured for 10 Mbps and full duplex. What happens on the link?

A. SW1 uses 10 Mbps and full duplex; the link works normally.
B. SW1 uses 10 Mbps and half duplex; a duplex mismatch causes collisions.
C. SW1 uses 100 Mbps and full duplex; the link works normally.
D. SW1 cannot detect the speed and shuts the interface down.

<!-- AI-ONLY -->
答案：B
解析：本機 auto、對端沒有協商：速度可偵測（10 Mbps），但無法偵測 duplex；規則是速度 10 或 100 → half duplex（≥1000 → full）。結果一邊 half、一邊 full → duplex mismatch → collisions、效能變差。A 把「偵測 duplex」想成可行；D 不會 shutdown。
中文大意：本機 auto、對端手動 10/full 且關閉協商，結果？
<!-- /AI-ONLY -->

### Q13 [interface-counters] [難度 3]
Refer to the output.

```
SW1#show interfaces fastethernet 0/1
FastEthernet0/1 is up, line protocol is up (connected)
  Full-duplex, 100Mb/s, media type is 10/100BaseTX
     2185 packets input, 261952 bytes, 0 no buffer
     Received 1203 broadcasts (1194 multicasts)
     0 runts, 0 giants, 0 throttles
     3 input errors, 3 CRC, 0 frame, 0 overrun, 0 ignored
     0 output errors, 0 collisions, 1 interface resets
```

Which statement is true?

A. 1203 frames were received with errors because they were broadcasts.
B. Three received frames failed the FCS (CRC) check.
C. Three received frames were smaller than 64 bytes.
D. The interface failed to send three frames.

<!-- AI-ONLY -->
答案：B
解析：`3 CRC` 表示 3 個 frame 沒通過 FCS 的 CRC 檢查，也被計入 `3 input errors`。Broadcast 是正常流量，不是錯誤（A 錯）；runts ＝ 0（C 錯）；output errors ＝ 0（D 錯）。看計數器要用 `show interfaces <介面>`。
中文大意：從介面計數器判斷哪項敘述正確？
<!-- /AI-ONLY -->

### Q14 [ipv4-header] [難度 2]
Which IPv4 header field is decremented by each router, and causes the packet to be dropped when its value reaches 0?

A. IHL
B. Time to Live
C. Identification
D. Header checksum

<!-- AI-ONLY -->
答案：B
解析：TTL（Time to Live，8 bits）每經過一台 router 減 1，變 0 就丟棄，避免封包在迴圈中永遠轉圈。IHL 是標頭長度（單位 4 bytes）、Identification 用於分片重組、Header checksum 只檢查標頭錯誤。
中文大意：哪個 IPv4 標頭欄位每過一台 router 減 1，歸零就丟棄？
<!-- /AI-ONLY -->

### Q15 [ipv4-fragmentation] [難度 3]
An engineer enters the following command on a router. The path MTU is 1500 bytes.

```
R1#ping 192.168.1.2 size 1600 df-bit
Type escape sequence to abort.
Sending 5, 1600-byte ICMP Echos to 192.168.1.2, timeout is 2 seconds:
Packet sent with the DF bit set
.....
Success rate is 0 percent (0/5)
```

Why does the ping fail?

A. The packets exceed the MTU and cannot be fragmented because the Don't Fragment bit is set.
B. The packets exceed the MTU and are dropped because the More Fragments bit is not set.
C. The IPv4 header checksum does not match.
D. The TTL value is 0 when the packet leaves R1.

<!-- AI-ONLY -->
答案：A
解析：封包 1600 bytes 大於 MTU 1500，通常會被分片；但 DF（Don't Fragment）設為 1 不允許分片，所以無法送出，ping 成功率 0%。MF 只在「已分片」的封包中使用（B 錯）；checksum 與 TTL 與題目輸出無關。輸出文字格式以實機為準，重點在 DF 與 MTU 的關係。
中文大意：為什麼設 DF 位元又超過 MTU 的 ping 會失敗？
<!-- /AI-ONLY -->
