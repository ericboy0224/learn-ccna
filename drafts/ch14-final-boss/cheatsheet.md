# 第 14 章速查表：CCNA 全課程一頁總表

> 考前複習用。細節請連回各章速查表。考綱：CCNA 200-301 v1.1（Fundamentals 20%、Network Access 20%、IP Connectivity 25%、IP Services 10%、Security 15%、Automation 10%）。數字以 Cisco 官方文件為準。

## 0. 各章速查表連結

| 章 | 主題 | 速查表 |
|---|---|---|
| ch01 | 網路元件、cable、OSI／TCP-IP、CLI 基礎 | [cheatsheet](../../content/ch01-first-contact/cheatsheet.md) |
| ch02 | Ethernet、switching、IPv4、介面 | [cheatsheet](../../content/ch02-ethernet-street/cheatsheet.md) |
| ch03 | 路由表、靜態路由、封包旅程 | [cheatsheet](../../content/ch03-routing-crossroads/cheatsheet.md) |
| ch04 | Subnetting、VLSM | [cheatsheet](../../content/ch04-subnet-dojo/cheatsheet.md) |
| ch05 | VLAN、trunk、DTP／VTP、CDP／LLDP | [cheatsheet](../../content/ch05-vlan-district/cheatsheet.md) |
| ch06 | STP、RSTP、EtherChannel | [cheatsheet](../../content/ch06-loop-maze/cheatsheet.md) |
| ch07 | 動態路由、RIP／EIGRP／OSPF | [cheatsheet](../../content/ch07-dynamic-routing/cheatsheet.md) |
| ch08 | HSRP、TCP／UDP、IPv6 | [cheatsheet](../../content/ch08-redundancy-ipv6/cheatsheet.md) |
| ch09 | Standard／Extended ACL | [cheatsheet](../../content/ch09-acl-checkpoint/cheatsheet.md) |
| ch10 | NTP、DNS、DHCP、SNMP、Syslog、SSH、FTP／TFTP、NAT、QoS | [cheatsheet](../../content/ch10-ip-services/cheatsheet.md) |
| ch11 | 安全基礎、Port Security、DHCP Snooping、DAI | [cheatsheet](../../content/ch11-hacker-defense/cheatsheet.md) |
| ch12 | LAN／WAN 架構、VPN、虛擬化、無線 | [cheatsheet](../../content/ch12-wan-cloud-wireless/cheatsheet.md) |
| ch13 | 自動化、SDN、REST、JSON | [cheatsheet](../../content/ch13-automation-lab/cheatsheet.md) |

## 1. 選路與 AD

- **選路順序（長、信、小）**：Longest Prefix Match → Administrative Distance（小者優先）→ Metric（小者優先；相同 = ECMP）。
- **預設 AD**：Connected **0**、Static **1**、eBGP **20**、Internal EIGRP **90**、OSPF **110**、IS-IS **115**、RIP **120**、External EIGRP **170**、iBGP **200**、unusable **255**。
- **Floating static**：AD 必須大於主協定（備援 OSPF 至少 111）。

| 協定 | Metric | Hello／Dead 或更新 | Multicast |
|---|---|---|---|
| RIP | hop count（最大 15） | 每 30 秒更新 | 224.0.0.9（RIPv2） |
| EIGRP | bandwidth + delay（預設） | Hello 5／Hold 15 | 224.0.0.10 |
| OSPF | cost = reference BW ÷ 介面 BW（預設 reference 100 Mbps） | Hello 10／Dead 40（broadcast、point-to-point） | 224.0.0.5（所有 OSPF router）、224.0.0.6（DR／BDR） |

OSPF neighbor 必須一致：area、hello／dead、subnet、authentication、MTU（影響 ExStart）、不同的 router-id。DR／BDR 只出現在 broadcast 網路。

## 2. Layer 2 數字

| 項目 | 值 |
|---|---|
| STP timers（預設） | Hello **2s**、Forward Delay **15s**、Max Age **20s** |
| Bridge ID | priority（預設 32768，4096 的倍數）+ VLAN ID（sys-id-ext）+ MAC；最小者當 root |
| STP port cost（short） | 10 Mbps = 100、100 Mbps = 19、1 Gbps = 4、10 Gbps = 2 |
| STP（802.1D/PVST+）狀態 | Blocking → Listening → Learning → Forwarding（Disabled） |
| RSTP 狀態／角色 | Discarding、Learning、Forwarding；Root、Designated、Alternate、Backup |
| VLAN 範圍 | normal 1–1005、extended 1006–4094；802.1Q tag 4 bytes；預設 native VLAN 1 |
| EtherChannel | LACP：`active`／`passive`；PAgP：`desirable`／`auto`；`on` 不協商；兩端不可混協定 |
| Port Security | 預設 max 1、violation `shutdown`（另有 `restrict`、`protect`） |
| Ethernet frame | MTU 1500、最小 64 bytes；EtherType：IPv4 0x0800、ARP 0x0806、IPv6 0x86DD |
| HSRP | 預設 priority 100、hello 3／hold 10、v1 組播 224.0.0.2、v2 組播 224.0.0.102、**預設不 preempt** |

## 3. Well-known ports 與協定號

| Port | 服務 | Port | 服務 |
|---|---|---|---|
| TCP 20／21 | FTP data／control | UDP 69 | TFTP |
| TCP 22 | SSH | TCP 80 | HTTP |
| TCP 23 | Telnet | UDP 123 | NTP |
| TCP 25 | SMTP | UDP 161／162 | SNMP（poll／trap） |
| TCP／UDP 53 | DNS（一般查詢 UDP） | TCP 443 | HTTPS |
| UDP 67／68 | DHCP server／client | UDP 514 | Syslog |
| TCP 49 | TACACS+ | UDP 1812／1813 | RADIUS（常見） |
| UDP 5246／5247 | CAPWAP control／data | UDP 4789 | VXLAN |

- IP protocol number：ICMP 1、TCP 6、UDP 17、GRE 47、ESP 50、EIGRP 88、OSPF 89。
- TCP：three-way handshake SYN → SYN/ACK → ACK；UDP：無連線、無重傳。

## 4. 位址與 subnetting

- **Private IPv4**：`10.0.0.0/8`、`172.16.0.0/12`（172.16–172.31）、`192.168.0.0/16`；APIPA `169.254.0.0/16`；loopback `127.0.0.0/8`。
- **Block size** = 256 − 該 octet 的 mask 值。

| Prefix | Mask | 可用主機 | Prefix | Mask | 可用主機 |
|---|---|---|---|---|---|
| /24 | 255.255.255.0 | 254 | /28 | 255.255.255.240 | 14 |
| /25 | 255.255.255.128 | 126 | /29 | 255.255.255.248 | 6 |
| /26 | 255.255.255.192 | 62 | /30 | 255.255.255.252 | 2 |
| /27 | 255.255.255.224 | 30 | /31 | 255.255.255.254 | point-to-point |

- **Wildcard** = 反轉 mask（/26 → `0.0.0.63`）。VLSM：由大到小配置。
- **IPv6**：global unicast `2000::/3`、link-local `fe80::/10`、unique local `fc00::/7`、multicast `ff00::/8`、solicited-node `ff02::1:ffXX:XXXX`。**EUI-64**：中間插 `FFFE`，翻轉第一 byte 的 U/L bit（由左數第 7 個 bit，即 XOR `0x02`，例 `0C` → `0E`）。IPv6 無 broadcast，用 NDP 取代 ARP。

## 5. IP Services 速查

- **DHCP DORA**：Discover → Offer → Request → Acknowledge；跨網段需 `ip helper-address`。
- **NAT 名詞**：Inside local／Inside global／Outside local／Outside global；PAT = `overload`。
- **Syslog level**：0 emergencies、1 alerts、2 critical、3 errors、4 warnings、5 notifications、6 informational、7 debugging；`logging trap <level>` 送出 0 到該 level。
- **SNMP**：v1／v2c 用 community；v3 有 authentication 與 encryption（authPriv）；poll = Get，trap／inform 由 agent 主動送。
- **QoS**：DSCP EF = 46（voice）、AF41 = 34、CS3 = 24、default = 0；機制：classification、marking、queuing、policing（丟棄）、shaping（緩衝）、congestion avoidance。
- **NTP**：stratum 越小越近時間源；`show ntp status`。
- **DNS**：A、AAAA、CNAME、MX、NS 等 record。

## 6. Security 與無線

- **三大支柱 CIA**：Confidentiality、Integrity、Availability；**AAA**：Authentication、Authorization、Accounting（RADIUS／TACACS+）。
- **ACL**：由上而下、命中即停、隱含 `deny any`；standard 放近目的、extended 放近來源；wildcard 為 mask 反轉。
- **L2 防護**：Port Security（MAC）、DHCP Snooping（trusted／untrusted、binding table）、DAI（用 binding table 驗 ARP）。
- **VPN**：site-to-site（兩個 gateway 間 IPsec）、remote access（個人裝置到 gateway）；GRE 本身不加密。
- **Wi-Fi**：2.4 GHz 非重疊頻道 1、6、11；WPA2 = AES-CCMP；WPA3-Personal = SAE；AP mode：local、FlexConnect、monitor、sniffer、bridge 等。

## 7. Automation 速查

- **Plane**：Data（轉送、ACL）、Control（路由協定、STP、ARP）、Management（SSH、SNMP、NTP、Syslog）。
- **SBI／NBI**：controller ↔ 設備是 southbound；App ↔ controller 是 northbound（REST）。
- **REST**：Create = POST、Read = GET、Update = PUT／PATCH、Delete = DELETE；200 OK、201 Created、401 Unauthorized、403 Forbidden、404 Not Found。
- **JSON**：`{}` object、`[]` array、字串必須雙引號、無尾端逗號；YAML 以縮排表示結構，不可用 Tab。
- **Ansible**：agentless、YAML playbook；**Terraform**：HCL、declarative、state。

## 8. 指令速查

| 目的 | 指令 |
|---|---|
| 介面總覽 | `show ip interface brief`、`show interfaces status`、`show interfaces trunk` |
| VLAN／trunk | `show vlan brief`、`switchport mode access`、`switchport access vlan N`、`switchport trunk allowed vlan add N`、`switchport trunk native vlan N` |
| Router-on-a-Stick | `interface g0/0.10` → `encapsulation dot1Q 10` → `ip address ...` |
| STP／EtherChannel | `spanning-tree mode rapid-pvst`、`spanning-tree vlan N priority 4096`、`show spanning-tree`、`channel-group N mode active`、`show etherchannel summary` |
| 靜態路由 | `ip route <net> <mask> <next-hop> [AD]`、`ip route 0.0.0.0 0.0.0.0 <next-hop>` |
| OSPF | `router ospf 1`、`network <net> <wildcard> area 0`、`passive-interface`、`default-information originate`；`show ip ospf neighbor`、`show ip route ospf` |
| HSRP | `standby 1 ip <vip>`、`standby 1 priority N`、`standby 1 preempt`；`show standby brief` |
| ACL | `ip access-list extended NAME`、`permit tcp <src> <wild> <dst> <wild> eq 443`、`ip access-group NAME in`；`show access-lists` |
| NAT | `ip nat inside`／`outside`、`access-list 1 permit ...`、`ip nat inside source list 1 interface g0/2 overload`；`show ip nat translations` |
| DHCP | `ip dhcp excluded-address`、`ip dhcp pool`、`ip helper-address`；`show ip dhcp binding` |
| 服務 | `ntp server`、`show ntp status`、`logging host`、`logging trap`、`snmp-server community` |
| SSH | `hostname`、`ip domain-name`、`crypto key generate rsa modulus 2048`、`ip ssh version 2`、`login local`、`transport input ssh` |
| Layer 2 security | `switchport port-security`（maximum、mac-address sticky、violation）、`ip dhcp snooping`、`ip dhcp snooping trust`、`ip arp inspection vlan N` |
| 設定存檔 | `copy running-config startup-config` |

## 9. 排錯順序與考前 10 秒檢查

**排錯順序（由下往上）**：Layer 1（cable、`up/up`）→ Layer 2（VLAN、trunk allowed／native、STP、EtherChannel、port security）→ Layer 3（IP／mask／gateway、routing、DHCP relay）→ 服務與安全（NAT inside／outside、ACL 方向與順序、SSH）。

考前 10 秒：
1. `Choose two.` 是否選滿兩個？
2. show 輸出先找關鍵一行（`up/down`、`Altn`、`INIT`、`err-disabled`）。
3. ACL：順序、方向、wildcard。
4. 選路：長、信、小。
5. 看清楚題目問的是「最佳」、「第一個」還是「根本原因」。

## 事實查核與來源

整合自各章速查表，未新增外部事實。第 1 至 9 節的數值（AD、timer、port、DSCP、private range）已逐項對照 ch06、ch07、ch08、ch10 速查表一致；CAPWAP UDP 5246／5247 已查 RFC 5415。

> 考綱版本提醒：Cisco 公告 v1.1 最後考試日為 2027-02-02，v2.0 自 2027-02-03 起（領域由六個減為五個、條目縮減）。本表依 v1.1；報考前請核對 Cisco Learning Network 當時公布的考綱。OSPF／EIGRP／HSRP 的預設 timer 與 multicast 位址依 Cisco 文件與既有章節。細節與出處見各章 `## 來源`。
