---
id: ch10-quiz
title: IP 服務中心 章節測驗
chapter: ch10-ip-services
questions: 15
pass: 80%
xp: 25
---

# 第 10 章測驗：IP 服務中心（CCNA 200-301 題型）

共 15 題，涵蓋 CCNA 200-301 v1.1 Exam Topics **4.1 – 4.9**（NAT/PAT、NTP、DNS、DHCP、SNMP、Syslog、QoS、SSH、FTP/TFTP）。全部採英文題幹與選項（模擬正式考試），80%（12/15）以上即通過。CLI 輸出判讀題：Q2、Q4、Q10；情境題：Q3、Q5、Q8、Q11；Choose two／three 題：Q6、Q11、Q12。

---

### Q1 [nat-terms] [難度 1]
An administrator configures static NAT on Router R1 with `ip nat inside source static 192.168.10.15 203.0.113.15`. When inside host `192.168.10.15` connects to external server `198.51.100.80`, what is `203.0.113.15` called in Cisco NAT terminology?
- A. Inside local
- B. Inside global
- C. Outside local
- D. Outside global

<!-- AI-ONLY -->
**答案：B。**
中文大意：在靜態 NAT 設定 `192.168.10.15` → `203.0.113.15` 中，當內網主機連向 `198.51.100.80` 時，`203.0.113.15` 叫什麼名稱？
解析：內網主機在外部網路（global 視角）看到的翻譯後位址稱為 **inside global**。`192.168.10.15` 是 inside local；`198.51.100.80` 同時是 outside local 與 outside global。
<!-- /AI-ONLY -->

---

### Q2 [pat-output] [難度 2]
Refer to the following output from Router R1:
```
R1# show ip nat translations
Pro  Inside global         Inside local          Outside local         Outside global
tcp  203.0.113.2:49152     192.168.30.11:49152   198.51.100.80:443     198.51.100.80:443
tcp  203.0.113.2:1024      192.168.30.12:49152   198.51.100.80:443     198.51.100.80:443
```
Which NAT feature is operating on R1, and why did R1 change the source port numbers?
- A. Static NAT; static NAT always translates TCP port numbers to 1024 and above
- B. Dynamic NAT; the NAT pool only contained two public IP addresses
- C. PAT (NAT overload); both inside hosts chose the same source port (49152) while sharing one inside global IP
- D. Destination NAT; the external web server cannot accept connections from port 49152

<!-- AI-ONLY -->
**答案：C。**
中文大意：依 `show ip nat translations` 輸出，R1 正在運作哪種 NAT，為何來源 port 被改寫？
解析：兩台不同 inside local（`.11`、`.12`）共用同一個 inside global IP（`203.0.113.2`）並靠 port 區分，這是 **PAT（NAT overload）**。兩台主機剛好都選了來源埠 49152，所以 R1 把第二台的來源埠改寫成 1024（第一台沿用 49152）以區分回程流量。
<!-- /AI-ONLY -->

---

### Q3 [dynamic-nat] [難度 3]
A router is configured with dynamic NAT using `access-list 10 permit 10.10.10.0 0.0.0.255` and a pool of 6 public IP addresses (`203.0.113.9`–`203.0.113.14` `/29`). All 6 pool addresses are currently allocated. What happens when a 7th host from `10.10.10.0/24` sends a packet toward the Internet, AND what happens when a host from `10.10.20.0/24` sends a packet?
- A. Both packets are dropped by NAT
- B. The 7th host's packet is dropped due to pool exhaustion; the `10.10.20.0/24` host's packet is forwarded untranslated
- C. The 7th host automatically switches to PAT overload; the `10.10.20.0/24` host is dropped by the ACL
- D. Both packets are forwarded untranslated

<!-- AI-ONLY -->
**答案：B。**
中文大意：Dynamic NAT 的 `/29` pool 有 6 個公開 IP 且全滿，第 7 台 `10.10.10.0/24` 主機與一台 `10.10.20.0/24` 主機的封包各會發生什麼事？
解析：符合 ACL 但 pool 用光會發生 **pool exhaustion**，路由器直接**丟棄**第 7 台主機的封包；而 `10.10.20.0/24` 不在 ACL 內，NAT 用 ACL 只做點名不做過濾，因此該封包**不翻譯、照常依路由表轉送**。
<!-- /AI-ONLY -->

---

### Q4 [ntp-output] [難度 2]
Refer to the following NTP output on Router R2:
```
R2# show ntp associations

  address         ref clock       st   when   poll reach  delay  offset    disp
*~10.0.12.1      203.0.113.10     3     18     64   377  1.200   0.150   2.100
```
What stratum will Router R2 report in `show ntp status`, and what does the `*` symbol indicate?
- A. Stratum 3; `10.0.12.1` is a candidate backup server
- B. Stratum 4; `10.0.12.1` is the currently synchronized `sys.peer`
- C. Stratum 2; `10.0.12.1` is configured with `ntp master`
- D. Stratum 4; `10.0.12.1` is marked as a falseticker

<!-- AI-ONLY -->
**答案：B。**
中文大意：依 R2 的 `show ntp associations` 輸出，R2 在 `show ntp status` 會回報什麼 stratum？`*` 符號代表什麼？
解析：`st` 欄顯示上游 server `10.0.12.1` 的 stratum 是 3，因此 R2 自己的 stratum = 3 + 1 = **4**；`*` 代表目前選定同步的主時源（`sys.peer`），`~` 代表手動設定（configured）。
<!-- /AI-ONLY -->

---

### Q5 [ntp-auth] [難度 2]
An engineer configures NTP authentication on Router R2 with `ntp authenticate`, `ntp authentication-key 1 md5 SecretKey`, and `ntp server 10.0.12.1 key 1`. However, `show ntp status` continues to report `Clock is unsynchronized, stratum 16`. Assuming R1 is properly configured with key 1, which command is missing on R2?
- A. `ntp master 1`
- B. `ntp trusted-key 1`
- C. `ntp update-calendar`
- D. `ntp peer 10.0.12.1 key 1`

<!-- AI-ONLY -->
**答案：B。**
中文大意：R2 設了 `ntp authenticate`、`ntp authentication-key 1` 與 `ntp server ... key 1`，但依舊 `unsynchronized, stratum 16`，漏了哪個指令？
解析：NTP 認證四件套「開、造、信、用」缺一不可，這裡漏了最容易忘的 **`ntp trusted-key 1`**，沒有信任清單，client 不會對該 key 同步。
<!-- /AI-ONLY -->

---

### Q6 [dns] [難度 2]
Which two statements about DNS are true? (Choose two.)
- A. Standard DNS queries use UDP port 53, while responses exceeding the classic 512-byte limit or zone transfers use TCP port 53
- B. A Cisco router must be configured with `ip dns server` before LAN PCs can query external DNS server `8.8.8.8`
- C. An `AAAA` record maps a domain name to an IPv6 address
- D. The `ip name-server` command enables a Cisco router to answer DNS queries from LAN clients

<!-- AI-ONLY -->
**答案：A、C。**
中文大意：關於 DNS 的敘述，哪兩項正確？（複選兩項）
解析：經典 DNS 查詢走 UDP 53，超過 512 bytes（RFC 1035）或區域傳輸走 TCP 53（A 對）；`AAAA`（quad-A）記錄對應 IPv6（C 對）。B 錯，路由器預設只要有路由就能轉發 PC 的 DNS 查詢；D 錯，`ip name-server` 是讓路由器自己當 client 去問別人，`ip dns server` 才是當 server。
<!-- /AI-ONLY -->

---

### Q7 [dhcp-dora] [難度 2]
During an initial DHCP DORA exchange on a LAN, a client sends a `DHCPREQUEST` message as a broadcast rather than a unicast. Why does the client broadcast this initial `DHCPREQUEST`?
- A. Because DHCP servers do not support unicast packets
- B. To inform all DHCP servers on the subnet which server's offer was accepted so other servers can release their offered addresses
- C. Because the client already received its IP address during `DHCPOFFER`
- D. Because `DHCPREQUEST` uses UDP port 68 as the destination port

<!-- AI-ONLY -->
**答案：B。**
中文大意：在初次 DHCP DORA 流程中，為何 client 要以廣播送出 `DHCPREQUEST` 而非單播？
解析：同一個子網可能有多台 DHCP server 同時回了 `DHCPOFFER`，client 透過廣播 `DHCPREQUEST`（內含 Option 54 指明選中的 server），讓沒被選中的 server 知道要把剛才預留的位址放回 pool。（註：拿到租約後，租期過半 T1 = 50% 續約時的 Request 才會改用 unicast。）
<!-- /AI-ONLY -->

---

### Q8 [dhcp-relay] [難度 2]
PCs on VLAN 20 (`192.168.20.0/24`) connected to Router R2's `G0/1` interface receive `169.254.x.x` addresses instead of leases from the centralized DHCP server at `10.10.10.50` (reachable out R2's `G0/0` interface). Which configuration on R2 resolves this issue?
- A. Configure `ip helper-address 10.10.10.50` on R2's `G0/0` interface
- B. Configure `ip helper-address 10.10.10.50` on R2's `G0/1` interface
- C. Configure `ip dhcp relay 10.10.10.50` in R2 global configuration mode
- D. Configure `ip address dhcp` on R2's `G0/1` interface

<!-- AI-ONLY -->
**答案：B。**
中文大意：接在 R2 `G0/1` 的 VLAN 20 主機拿到 `169.254.x.x`（APIPA），無法聯繫在 `G0/0` 遠端的集中式 DHCP server `10.10.10.50`，該如何在 R2 設定？
解析：`ip helper-address <DHCP-server-IP>` 必須設在**面向 DHCP client 的介面（`G0/1`）**，才能把收到的 Discover 廣播轉成單播送到 `10.10.10.50`。A 介面設反；C 指令不存在；D 是讓介面當 DHCP client。
<!-- /AI-ONLY -->

---

### Q9 [snmp] [難度 2]
Which combination correctly matches SNMPv3's most secure level, the notification type that requires NMS acknowledgment, and the UDP port on which the NMS listens for notifications?
- A. `authNoPriv`, Trap, UDP 161
- B. `authPriv`, Inform, UDP 162
- C. `authPriv`, Trap, UDP 162
- D. `noAuthNoPriv`, Inform, UDP 161

<!-- AI-ONLY -->
**答案：B。**
中文大意：何者正確配對「SNMPv3 最安全等級」、「需要 NMS 確認的主動通知」與「NMS 接收通知的 UDP port」？
解析：SNMPv3 同時提供認證＋加密的等級是 **`authPriv`**（IOS 關鍵字 `priv`）；需要 NMS 回應 Response 確認的是 **Inform**（Trap 不確認）；NMS 監聽通知的埠號為 **UDP 162**（Agent 監聽 Get/Set 用 UDP 161）。
<!-- /AI-ONLY -->

---

### Q10 [syslog-output] [難度 2]
Refer to the following Syslog configuration and message on Router R1:
```
R1(config)# logging host 192.168.10.100
R1(config)# logging trap errors
```
Message generated on R1:
`%OSPF-5-ADJCHG: Process 1, Nbr 10.0.0.2 on GigabitEthernet0/0 from LOADING to FULL, Loading Done`

Which statement is true about this Syslog message?
- A. Its severity is 5 (Notification), and it WILL be sent to `192.168.10.100`
- B. Its severity is 5 (Notification), and it WILL NOT be sent to `192.168.10.100` because `logging trap errors` only forwards levels 0–3
- C. Its facility is `ADJCHG` and its mnemonic is `OSPF`
- D. It is sent over TCP port 514 to `192.168.10.100`

<!-- AI-ONLY -->
**答案：B。**
中文大意：R1 設了 `logging trap errors`，當產生 `%OSPF-5-ADJCHG` 訊息時，下列敘述何者正確？
解析：Facility = `OSPF`、Severity = `5`（Notification）、Mnemonic = `ADJCHG`。`errors` 是 level **3**，代表只會送出 **0–3**（Emergency 到 Error），因此 level 5 **不會**送到 Syslog server。另外標準 Syslog 走 UDP 514，不是 TCP 514。
<!-- /AI-ONLY -->

---

### Q11 [ssh] [難度 2]
An administrator attempts to enable SSH on a new switch and gets the following error:
```
Switch(config)# crypto key generate rsa
% Please define a hostname other than Switch.
```
After defining a non-default hostname, configuring `ip domain-name`, and generating a 2048-bit RSA key, which three additional configurations are required so that ONLY SSH version 2 is accepted on VTY lines using local accounts? (Choose three.)
- A. `ip ssh version 1`
- B. `ip ssh version 2`
- C. `username <user> secret <pass>` plus `login local` under `line vty 0 15`
- D. `transport input ssh` under `line vty 0 15`
- E. `transport input all` under `line vty 0 15`

<!-- AI-ONLY -->
**答案：B、C、D。**
中文大意：已設好非預設 hostname、`ip domain-name` 並產生 2048-bit RSA 金鑰後，還需要哪三項設定才能讓 VTY 線路「只接受 SSHv2」且使用本機帳號驗證？（複選三項）
解析：需要 `ip ssh version 2`（B）、本機帳號 `username ... secret` 加上 VTY 的 `login local`（C）、`transport input ssh`（D）。A 是 SSH version 1，與「只要 v2」矛盾；E 會同時放行 Telnet，違背「ONLY SSH」。（hostname 與 domain-name 必須在產生金鑰之前設好，題幹已交代。）
<!-- /AI-ONLY -->

---

### Q12 [ftp-tftp] [難度 2]
Which two statements accurately compare FTP and TFTP? (Choose two.)
- A. TFTP uses UDP port 69, requires no authentication, and uses lock-step application-layer acknowledgments
- B. FTP uses TCP port 21 for control and always uses TCP port 20 for data in both Active and Passive modes
- C. When a client sits behind a stateful firewall, FTP Passive mode allows the client to initiate the data connection to a server-specified ephemeral port
- D. SFTP is simply FTP encrypted with SSL/TLS

<!-- AI-ONLY -->
**答案：A、C。**
中文大意：關於 FTP 與 TFTP 的比較，哪兩項正確？（複選兩項）
解析：TFTP 走 UDP 69、無驗證、採逐包確認的 lock-step（A 對）；FTP Passive 模式下由 client 主動連往 server 指定的高埠（>1023），適合在防火牆後方使用（C 對）。B 錯，TCP 20 僅用於 Active 模式；D 錯，FTP 加 SSL/TLS 是 **FTPS**，SFTP 是跑在 SSH 上的另一套協定。
<!-- /AI-ONLY -->

---

### Q13 [qos-metrics] [難度 1]
What are the recommended maximum one-way delay, jitter, and packet loss thresholds for interactive VoIP voice traffic?
- A. Delay ≤ 30 ms, Jitter ≤ 150 ms, Loss ≤ 5%
- B. Delay ≤ 150 ms, Jitter ≤ 30 ms, Loss ≤ 1%
- C. Delay ≤ 100 ms, Jitter ≤ 50 ms, Loss ≤ 2%
- D. Delay ≤ 150 ms, Jitter ≤ 10 ms, Loss ≤ 0%

<!-- AI-ONLY -->
**答案：B。**
中文大意：互動式 VoIP 語音流量建議的最大單程延遲、抖動與封包遺失率門檻為何？
解析：口訣 **1-30-150**：Packet loss ≤ **1%**、Jitter ≤ **30 ms**、One-way delay ≤ **150 ms**。
<!-- /AI-ONLY -->

---

### Q14 [dscp-llq] [難度 2]
A QoS policy classifies video conferencing packets marked with DSCP `AF41` and voice packets marked with DSCP `EF`. What are the decimal DSCP values of `AF41` and `EF`, respectively, and which queuing mechanism places voice into a strict priority queue?
- A. `AF41 = 34`, `EF = 46`; LLQ
- B. `AF41 = 38`, `EF = 46`; CBWFQ
- C. `AF41 = 34`, `EF = 40`; LLQ
- D. `AF41 = 26`, `EF = 46`; WFQ

<!-- AI-ONLY -->
**答案：A。**
中文大意：`AF41` 與 `EF` 的 DSCP 十進位值各是多少？哪種排隊機制會把語音放進嚴格優先佇列？
解析：`AF41 = 8×4 + 2×1 = 34`，`EF = 46`（二進位 `101110`）；在 CBWFQ 上加入 strict priority queue 的是 **LLQ（Low Latency Queuing）**。（38 是 AF43；40 是 CS5；26 是 AF31。）
<!-- /AI-ONLY -->

---

### Q15 [policing-shaping] [難度 2]
An enterprise buys a 200 Mbps WAN service delivered over a 1 Gbps Ethernet port. The ISP drops any inbound frames exceeding 200 Mbps, while the enterprise router buffers outbound bursts above 200 Mbps to smooth transmissions. Meanwhile, WRED is enabled inside a data queue. Which option accurately names these three QoS mechanisms?
- A. ISP = Shaping, Enterprise = Policing, WRED = Congestion management (scheduling)
- B. ISP = Policing, Enterprise = Shaping, WRED = Congestion avoidance (preventing TCP global synchronization)
- C. ISP = Policing, Enterprise = Shaping, WRED = Strict priority queuing
- D. ISP = Tail drop, Enterprise = WRED, WRED = Classification

<!-- AI-ONLY -->
**答案：B。**
中文大意：ISP 丟棄超過 200 Mbps 的流量、企業端緩衝超速突發、佇列內啟用 WRED，這三種機制分別叫什麼？
解析：超速直接丟棄是 **Policing**（ISP 入口）；超速暫存緩衝平滑送出是 **Shaping**（企業出口）；**WRED** 屬於 **Congestion avoidance（壅塞避免）**，在佇列滿前依 DSCP/優先級提早丟棄低優先封包，避免 tail drop 引發的 TCP global synchronization。
<!-- /AI-ONLY -->
