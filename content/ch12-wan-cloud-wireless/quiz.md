---
id: ch12-quiz
title: 第 12 章測驗：城際與雲端
questions: 15
pass: 80%
xp: 50
---

> Dot 博士：「請閉上嘴，只看螢幕。每題只有最佳答案，除非題目明寫『選兩個』。」

### Q1 [lan-tiers] [難度 1]
In a two-tier (collapsed core) campus design, which layer is normally the boundary between Layer 2 and Layer 3, and where does the default gateway for end hosts usually live?

A. Access layer; on the access switch SVI
B. Distribution layer; on an SVI of the distribution switch
C. Core layer; on the core router loopback
D. Access layer; on the ISP router

<!-- AI-ONLY -->
答案：B
解析：Two-tier 只有 Access 與 Distribution，Core 的工作被「收合」進 Distribution，所以 Distribution 通常是 L2/L3 分界；Access↔Distribution 是 Layer 2，終端的預設閘道是 Distribution 上的 SVI（常搭配 HSRP / VRRP）。A 錯在 Access 層只做 L2 接入；C 兩層式沒有獨立 Core；D 預設閘道不在 ISP。
中文大意：兩層式（collapsed core）架構中，哪一層是 L2/L3 分界、終端的預設閘道通常在哪？
<!-- /AI-ONLY -->

### Q2 [core-layer] [難度 2]
Which two functions should be avoided in the core layer of a three-tier design because the core is meant only for fast transport? (Choose two.)

A. Spanning Tree Protocol
B. QoS marking and classification
C. Redundant links and devices
D. Layer 3 routing
E. Fast packet forwarding

<!-- AI-ONLY -->
答案：A、B
解析：Core 的目標是速度：全部是 Layer 3 連線、沒有 STP；QoS marking/classification 與安全功能這類耗 CPU 的工作應留給 Access 與 Distribution。C（備援）、D（路由）、E（快速轉發）都是 Core 該做的事。
中文大意：三層式架構的 Core 為了純粹快速轉送，應該避免哪兩項功能？（選兩個）
<!-- /AI-ONLY -->

### Q3 [spine-leaf] [難度 2]
A data center uses a spine-leaf topology with 3 spine switches and 4 leaf switches. Which statement is correct?

A. Each leaf connects to every spine, and servers connect only to leaf switches
B. Leaf switches connect to each other to carry east-west traffic
C. Spine switches connect to each other in a full mesh, and servers connect to spine switches
D. Each leaf connects to only one spine to avoid loops

<!-- AI-ONLY -->
答案：A
解析：Spine-leaf 的鐵則：每台 leaf 連每台 spine；leaf 不連 leaf、spine 不連 spine；終端（伺服器）只接 leaf。任兩台不同 leaf 下的伺服器 hop 數相同，延遲一致，適合 east-west 流量。B、C 違反「不互連」規則；D 錯在每台 leaf 要連所有 spine。
中文大意：3 台 spine、4 台 leaf 的 spine-leaf 資料中心，哪個敘述正確？
<!-- /AI-ONLY -->

### Q4 [stp-fhrp] [難度 2]
Users in VLAN 10 complain that traffic to the Internet is slow, and the D1–D2 link is always busy. Exhibit:

```
D1# show spanning-tree vlan 10 | include root
             This bridge is the root

D2# show standby brief
Interface   Grp  Pri P State   Active          Standby         Virtual IP
Vl10        10   110 P Active  local           10.0.10.2       10.0.10.1
```

Access switch A1 has one uplink to each distribution switch. What is the cause, and which action fixes it?

A. D1 is STP root but D2 is HSRP active; make D2 the STP root for VLAN 10 (or make D1 the HSRP active)
B. HSRP preempt is missing on D1; STP will then follow automatically
C. The two distribution switches use different HSRP versions; set both to version 1
D. VLAN 10 is missing from the trunk; add it with `switchport trunk allowed vlan add 10`

<!-- AI-ONLY -->
答案：A
解析：D1 是 VLAN 10 的 STP Root，A1 通往 D2 的上行 port 被 STP 擋住；但 HSRP Active 是 D2，PC 的封包要 A1 → D1 → (D1↔D2) → D2 才能出去，多一跳又吃掉互連線頻寬。STP 與 HSRP 不會自動同步，最佳實務是同一 VLAN 的 Root 與 Active 在同一台：在 D2 下 `spanning-tree vlan 10 root primary`，或把 D1 的 HSRP priority 調高並 `preempt`。B 錯在 STP 不會跟著 HSRP 走；C、D 與症狀不符（若 VLAN 沒過 trunk 會完全不通，不是變慢）。
中文大意：VLAN 10 很慢且 D1–D2 線路一直很滿，根據輸出（D1 是 STP root、D2 是 HSRP active），原因與解法是什麼？
<!-- /AI-ONLY -->

### Q5 [wan-leased-mpls] [難度 2]
Which two statements about private WAN technologies are true? (Choose two.)

A. A leased line is a dedicated serial connection that typically uses HDLC or PPP encapsulation
B. In MPLS, the label is inserted between the Layer 2 header and the Layer 3 header
C. CE routers must run MPLS to forward labeled traffic
D. A leased line shares the provider infrastructure with other customers and separates them by labels
E. A dual homed connection means one link to each of two different ISPs

<!-- AI-ONLY -->
答案：A、B
解析：A 對：專線是序列連線，Layer 2 封裝是 HDLC 或 PPP，不是 Ethernet。B 對：MPLS label 插在 L2 與 L3 header 之間，所以常稱 Layer 2.5。C 錯：CE（Customer Edge）不需要跑 MPLS，PE 才會加/拿掉標籤。D 錯：那是 MPLS 的特性，專線是專用線路。E 錯：dual homed = 兩條線接同一個 ISP；各一條線接兩個 ISP 才是 multihomed。
中文大意：關於私有 WAN（專線、MPLS）的敘述，哪兩項正確？（選兩個）
<!-- /AI-ONLY -->

### Q6 [vpn] [難度 2]
A company connects two branch offices over the Internet. The routers must exchange OSPF routes across the connection, and all traffic must be encrypted. Which solution meets both requirements?

A. IPsec site-to-site VPN alone
B. GRE tunnel alone
C. GRE over IPsec
D. TLS remote-access VPN with a VPN client on every router

<!-- AI-ONLY -->
答案：C
解析：OSPF 使用 multicast，純 IPsec 只支援 unicast，動態路由跑不起來；GRE 支援 broadcast/multicast 但本身不加密。把兩者結合成 GRE over IPsec：GRE 負責載運路由協定，IPsec 負責加密。D 的 TLS remote-access VPN 是給單一終端裝置（例如 Cisco Secure Client，前身 AnyConnect）隨需連回公司，不是分公司之間的永久連線。
中文大意：兩個分公司經 Internet 互連，需要跑 OSPF 且全程加密，哪個方案符合？
<!-- /AI-ONLY -->

### Q7 [gre-cli] [難度 2]
R1 is configured with a GRE tunnel to R2 (200.0.0.2). The tunnel does not come up. Exhibit:

```
R1# show ip interface brief
Interface              IP-Address      OK? Method Status                Protocol
GigabitEthernet0/0/0   100.0.0.2       YES manual up                    up
Tunnel0                192.168.1.1     YES manual up                    down

R1# show running-config interface tunnel 0
interface Tunnel0
 ip address 192.168.1.1 255.255.255.252
 tunnel source GigabitEthernet0/0/0
 tunnel destination 200.0.0.2
```

Which action is the most likely fix?

A. Change the tunnel mode to IPsec
B. Add a route on R1 that reaches 200.0.0.2, for example a default route toward the ISP
C. Change the tunnel interface mask to 255.255.255.0
D. Configure `tunnel destination` as the ISP router address

<!-- AI-ONLY -->
答案：B
解析：Tunnel0 是 up/down，代表 tunnel source 介面正常，但 R1 的路由表沒有到 tunnel destination（200.0.0.2）的路由，隧道的 line protocol 起不來。補一條預設路由（例如 `ip route 0.0.0.0 0.0.0.0 100.0.0.1`），R2 也要補到 100.0.0.2 的路由。A 錯：GRE 與 IPsec 是不同的東西，GRE 不是改模式就變 IPsec；C 錯：/30 本身沒問題，只要兩端同一子網；D 錯：destination 必須是對端路由器的 WAN IP，不是 ISP 的位址。
中文大意：GRE Tunnel0 狀態 up/down，最可能的修正是什麼？
<!-- /AI-ONLY -->

### Q8 [virtualization] [難度 2]
Which two statements about virtualization are true? (Choose two.)

A. A Type 1 hypervisor runs directly on the server hardware, which is why it is common in data centers
B. A Type 2 hypervisor such as VMware ESXi runs as a program on a host operating system
C. Containers include a full guest operating system for each application
D. Containers share the host operating system kernel, so they start faster than VMs
E. A VM provides weaker isolation than a container

<!-- AI-ONLY -->
答案：A、D
解析：A 對：Type 1（bare-metal，例如 ESXi、Hyper-V）直接跑在硬體上，資料中心常用。D 對：container 沒有自己的 OS、共用 Host OS，啟動為毫秒級。B 錯：ESXi 是 Type 1；Type 2（如 VirtualBox、VMware Workstation）才是跑在 host OS 上。C 錯：沒有自己的 OS 正是 container 與 VM 的最大差別。E 錯：VM 各有 guest OS，隔離性比 container 強。
中文大意：關於虛擬化，哪兩項正確？（選兩個）
<!-- /AI-ONLY -->

### Q9 [vrf-cli] [難度 3]
An ISP router serves two customers that both use 192.168.1.0/30. The engineer enters the following:

```
SPR1(config)# interface g0/0
SPR1(config-if)# ip address 192.168.1.1 255.255.255.252
SPR1(config-if)# interface g0/2
SPR1(config-if)# ip address 192.168.1.1 255.255.255.252
% 192.168.1.0 overlaps with GigabitEthernet0/0
```

The engineer later assigns both interfaces to separate VRFs and configures the addresses. What is the result of `show ip route` (without a VRF name) when all interfaces belong to a VRF?

A. It shows both 192.168.1.0/30 networks
B. It shows only the Customer1 routes
C. It shows no routes from the VRF interfaces, because the global routing table does not contain them
D. It shows an error because VRF is not enabled

<!-- AI-ONLY -->
答案：C
解析：第一段輸出：沒有 VRF 時，同一台路由器兩個介面不能設在重疊的子網（`% 192.168.1.0 overlaps with GigabitEthernet0/0`）。VRF 為每個 instance 建立獨立的路由表，介面分到不同 VRF 後可以使用重疊的 IP。介面都在 VRF 內時，全域（global）路由表是空的；要看 Customer1 的路由必須用 `show ip route vrf Customer1`（ping 也要 `ping vrf Customer1 …`）。另外注意：`ip vrf forwarding` 會清掉介面原有的 IP，要在指派 VRF 後再設 IP。
中文大意：ISP 路由器服務兩家都用 192.168.1.0/30 的客戶；當所有介面都屬於某個 VRF 時，不加 VRF 名稱直接 `show ip route` 會看到什麼？
<!-- /AI-ONLY -->

### Q10 [cloud] [難度 1]
A company wants to deploy its own application code to a provider-managed platform without managing the operating system or the underlying servers. Which cloud service model is this?

A. SaaS
B. PaaS
C. IaaS
D. On-premises colocation

<!-- AI-ONLY -->
答案：B
解析：PaaS 提供開發/執行平台，客戶只管自己的應用程式與資料，OS 與伺服器由服務商管（例如 AWS Elastic Beanstalk、Google App Engine）。SaaS 是直接使用現成的應用程式（Microsoft 365、Gmail）；IaaS 是拿到虛擬機、儲存、網路，OS 要自己裝（Amazon EC2）；colocation 是租機架空間，不是雲端服務模型。順帶一提：NIST SP 800-145 的 5 個基本特性是 on-demand self-service、broad network access、resource pooling、rapid elasticity、measured service。
中文大意：公司要把自己寫的程式部署到服務商管理的平台，不想管 OS 與伺服器，這是哪種雲端服務模型？
<!-- /AI-ONLY -->

### Q11 [wireless-security] [難度 2]
Which two statements about WPA2 and WPA3 are true? (Choose two.)

A. WPA2 uses CCMP (AES-based), while WPA3 adds SAE and its Enterprise 192-bit mode requires GCMP-256
B. WPA3 Personal mode uses SAE to replace the vulnerable PSK handshake and protect against offline dictionary attacks
C. WPA2 uses TKIP and WPA3 uses CCMP only
D. The PSK is transmitted in clear text during the 4-way handshake in WPA2 Personal
E. Protected Management Frames (PMF) are mandatory in WPA2 and optional in WPA3

<!-- AI-ONLY -->
答案：A、B
解析：A 對：WPA2 以 CCMP（AES）為基礎；WPA3 新增 SAE，且 Enterprise 192-bit 模式強制 GCMP-256。CCNA 演進對應為 WPA → TKIP、WPA2 → CCMP、WPA3 → GCMP（依 Wi-Fi Alliance 規範，WPA3-Personal 預設用 CCMP-128 搭配 SAE 與強制 PMF，WPA3-Enterprise 192-bit 模式強制使用 GCMP-256）。SAE（Simultaneous Authentication of Equals）取代舊式 PSK 交握，可抵禦離線字典破解並提供 forward secrecy。C 錯：TKIP 是 WPA（第一代）。D 錯：PSK 不會在空中明文傳送。E 剛好反了：PMF 在 WPA2 是選配，WPA3 強制。
中文大意：關於 WPA2 與 WPA3，哪兩項正確？（選兩個）
<!-- /AI-ONLY -->

### Q12 [ess-channels] [難度 2]
Three APs in an office advertise the same SSID. The wireless survey shows:

```
AP     SSID    BSSID               Band     Channel
AP-1   Corp    00:11:22:33:34:56   2.4 GHz  1
AP-2   Corp    00:11:22:33:34:78   2.4 GHz  6
AP-3   Corp    00:11:22:33:34:9A   2.4 GHz  3
```

The APs are connected by a wired switch network, and AP-1 and AP-3 are neighbors. What is wrong with this design, and what service set is formed?

A. Nothing is wrong; it is an IBSS
B. AP-1 and AP-3 use overlapping channels; it is an ESS and should use channels 1, 6 and 11
C. The BSSIDs should be identical across the APs; it is a BSS
D. The SSID should be unique per AP; it is an MBSS

<!-- AI-ONLY -->
答案：B
解析：多個 BSS 以有線網路相連、共用同一個 SSID、各有不同的 BSSID，就是 ESS（Extended Service Set），可讓 client roaming。BSSID 是各 AP radio 的 MAC，必須唯一（C 錯）。2.4 GHz 每個通道寬 22 MHz 且相鄰通道會重疊，channel 1 與 3 重疊；相鄰 AP 應使用 non-overlapping 的 1、6、11，所以把 AP-3 改成 11。A 錯：IBSS 沒有 AP；D 錯：MBSS 是 AP 之間用無線 backhaul 且不拉網路線的情況，且 ESS 本來就共用 SSID。
中文大意：三台 AP 共用 SSID，其中兩台相鄰的 AP 用了 channel 1 與 3，問題是什麼、形成哪種 service set？
<!-- /AI-ONLY -->

### Q13 [capwap-ap-modes] [難度 2]
Which two statements about lightweight APs that are managed by a WLC are true? (Choose two.)

A. The CAPWAP control tunnel uses UDP port 5246 and is encrypted by default
B. The CAPWAP data tunnel uses UDP port 5246 and is encrypted by default
C. A lightweight AP is normally connected to an access port on the switch
D. Traffic between two clients on the same lightweight AP is switched locally by the AP without going to the WLC
E. An AP in FlexConnect mode can no longer forward client traffic if the tunnel to the WLC fails

<!-- AI-ONLY -->
答案：A、C
解析：CAPWAP 的 control tunnel 用 UDP 5246 且預設加密；data tunnel 用 UDP 5247，預設不加密（可用 DTLS）。Lightweight AP 接 switch 的 access port 即可，只有 WLC 需要 trunk（split-MAC：所有 client 流量都經隧道送到 WLC，由 WLC 做 SSID↔VLAN 對應）。B 錯在 port 與預設加密；D 錯：同一 AP 底下的兩個 client 互傳也要繞到 WLC；E 錯：FlexConnect 的用途正是 WLC 隧道斷線時還能本地轉發。
中文大意：關於由 WLC 管理的 lightweight AP，哪兩項正確？（選兩個）
<!-- /AI-ONLY -->

### Q14 [wlc-gui] [難度 3]
An engineer creates a WLAN named `guest` for VLAN 200 in the WLC GUI. Clients can associate with the SSID but receive addresses from the management subnet, and the engineer wants WPA2 with a pre-shared key. The WLAN settings are:

```
WLANs > Edit 'guest'
General      Status: Enabled     Interface/Interface Group: management
Security     Layer 2 Security: WPA+WPA2
             WPA2 Policy: enabled   WPA2 Encryption: AES
             Auth Key Mgmt: PSK     PSK Format: ASCII
QoS          Quality of Service (QoS): Silver (best effort)
```

Which change fixes the problem?

A. Change Auth Key Mgmt from PSK to 802.1X
B. Change WPA2 Encryption from AES to TKIP
C. Set Interface/Interface Group to the dynamic interface mapped to VLAN 200, such as `guest`
D. Configure a service port interface for VLAN 200

<!-- AI-ONLY -->
答案：C
解析：WLAN 的預設 Interface 是 management，client 連上後就會拿到管理網段的 IP。要把 SSID 對應到 VLAN 200，需要先建立一個 dynamic interface（VLAN ID 200、IP、mask、gateway、DHCP server），再在 WLAN 的 General 頁籤把 Interface 改成它。Status 已是 Enabled，WPA2-PSK（WPA2 Policy + AES + PSK）也已正確。A、B 會讓安全設定偏離需求；D 的 service port 是帶外管理用，與 WLAN 對應 VLAN 無關。
中文大意：在 WLC GUI 建立 guest WLAN（VLAN 200），client 卻拿到管理網段的 IP，應修正哪個設定？
<!-- /AI-ONLY -->

### Q15 [8021x-eap-lag] [難度 2]
Which two statements about enterprise wireless authentication and legacy Cisco AireOS WLC connectivity are true? (Choose two.)

A. EAP-TLS requires digital certificates installed on both the authentication server (RADIUS) and every wireless client (supplicant).
B. PEAP requires digital certificates installed on every wireless client but not on the RADIUS server.
C. When bundling links between a Cisco switch and a legacy AireOS WLC (such as a 2504 or 5520), the switch must use static EtherChannel (`channel-group N mode on`).
D. When bundling links between a Cisco switch and a legacy AireOS WLC, the switch must use PAgP `mode desirable`.
E. In 802.1X with lightweight APs, the RADIUS server acts as the supplicant.

<!-- AI-ONLY -->
答案：A、C
解析：EAP-TLS 要求伺服器與每台 client 雙方都安裝憑證進行雙向認證（最安全但佈署成本高，A 對）；PEAP 只需認證伺服器有憑證，client 在 TLS 隧道內用帳密（如 MS-CHAPv2）驗證（B 剛好講反）。傳統 Cisco AireOS WLC（如 2504／5520）只支援 static LAG，不支援 LACP 或 PAgP，因此交換器端必須設定 `channel-group N mode on`（C 對、D 錯；註：新版 Catalyst 9800 IOS-XE 才支援 LACP）。802.1X 中，筆電才是 supplicant，RADIUS 是 authentication server，WLC／AP 是 authenticator（E 錯）。
中文大意：關於企業無線認證與傳統 Cisco AireOS WLC 連線，哪兩項正確？（選兩個）
<!-- /AI-ONLY -->
