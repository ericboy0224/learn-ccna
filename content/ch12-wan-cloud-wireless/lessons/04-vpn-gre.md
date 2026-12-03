---
id: ch12-l04
title: 在公路上開運鈔車：IPsec、GRE、DMVPN 與 TLS VPN
days: [53]
videos: [BW3fQgdf4-w, _MMuU5viinM]
exam: [1.2, 5.5]
xp: 10
---

# 在公路上開運鈔車：Internet VPN

## 故事鉤子

叮！老闆說：「專線太貴，分公司直接走 Internet 吧！」Rooty 瞪了他一眼：「Internet 是公共道路，裸奔的封包誰都看得到。」於是你要學會替封包穿上防彈衣，再塞進一輛運鈔車：這就是 **VPN**。

## 比喻

叮！把原始封包想成一張寫了機密的明信片：

- **IPsec（Internet Protocol Security）**：先把明信片**鎖進保險箱（加密）**，再貼上新的快遞單（新 IP header）寄出去。
- **GRE**：只是把明信片**裝進另一個信封**（新 header），沒上鎖，但什麼樣的郵件都收（包含廣播、多播）。
- **GRE over IPsec**：先裝進 GRE 信封，再整個鎖進保險箱。又彈性又安全。

> 比喻在此為止：真實的 IPsec 加密靠 session key（金鑰）與加密演算法（如 AES），並包含 IKE 協商與完整性驗證，不是「保險箱」這麼單純。

## 正式說明

**VPN（Virtual Private Network，虛擬私有網路）**：在公共網路上建立私密連線。私有 WAN（專線、MPLS）靠「專用線路／標籤」隔離流量；走 Internet 就沒有內建安全性，要靠 VPN。

### 1. 站點對站點 VPN（site-to-site VPN，用 IPsec）

- 連接**兩個站點**（兩台路由器或 firewall）之間的**隧道（tunnel）**；原始封包被加上新的標頭後，包在另一個封包裡傳送。
- 流程：PC 把**未加密**的封包送給預設閘道路由器 → 路由器用 **session key（加密金鑰）**加密 → 加上 **VPN header + 新 IP header** → 經 Internet 送到對端路由器 → 對端解密，轉給目的 PC。
- 站點內其他設備**不需要**各自建 VPN；一條隧道保護兩個站點之間的所有主機。
- 常用於**永久連接**兩個站點。

### IPsec 的兩個限制與解法

| 限制 | 解法 |
|---|---|
| IPsec **只支援 unicast**，不支援 broadcast / multicast → 動態路由協定（如 **OSPF**，Open Shortest Path First，靠 multicast 溝通）跑不起來 | **GRE over IPsec** |
| 站點很多時，手動設定 full mesh 隧道非常耗工 | **DMVPN**（Cisco 方案） |

**GRE（Generic Routing Encapsulation，通用路由封裝）**

- 建立隧道，可封裝多種 Layer 3 協定，也支援 broadcast / multicast。
- **本身不加密 → 不安全。**
- GRE over IPsec：原始封包 → 加上 GRE header + 新 IP header → 整包加密 → 再加 IPsec header + 新 IP header。

**DMVPN（Dynamic Multipoint VPN，動態多點 VPN）**

- 只需要設定「每個 spoke 到 hub」的 IPsec 隧道；hub 告訴各 spoke 如何互相建立隧道，所以 spoke 之間自動形成 full mesh。
- 好處：設定簡單（hub-and-spoke）＋ spoke 之間**直接通訊**的效率（不必繞過 hub）。

### 2. 遠端存取 VPN（remote-access VPN，用 TLS）

- 讓**單一終端裝置**（筆電、手機）從不安全的網路安全地連回公司。
- 裝置裝 **VPN client**（例如 Cisco Secure Client，前身為 **Cisco AnyConnect**），與公司的 firewall/路由器（當 TLS server）建立 **TLS 隧道**。
- **TLS（Transport Layer Security）** 就是 HTTPS 用的安全協定，前身是 Netscape 開發的 **SSL（Secure Sockets Layer）**，標準化後由 IETF 改名為 TLS。
- 通常是**隨需（on-demand）**連線。

### Site-to-Site vs Remote-Access 一表看懂

| | Site-to-Site | Remote-Access |
|---|---|---|
| 常用協定 | IPsec | TLS |
| 連接對象 | 站點 ↔ 站點 | 單一裝置 ↔ 站點 |
| 保護範圍 | 站點內所有主機 | 裝了 client 的那一台 |
| 用途 | 永久連接 | 隨需遠端存取 |

## 指令與輸出

GRE 隧道只要三件事：`tunnel source`、`tunnel destination`、Tunnel 介面 IP。Tunnel 介面是**虛擬介面**（像 loopback）。（以下用 GRE Lab 的拓樸：R1 WAN 100.0.0.2、R2 WAN 200.0.0.2；R2 對應設 `tunnel destination 100.0.0.2`、`ip address 192.168.1.2 255.255.255.252`。）

```
R1(config)# interface tunnel 0
R1(config-if)# tunnel source g0/0/0
R1(config-if)# tunnel destination 200.0.0.2
R1(config-if)# ip address 192.168.1.1 255.255.255.252
```

隧道建好但**狀態是 up/down**？先檢查有沒有走到「tunnel destination」的路由：

```
R1# show ip interface brief
Interface              IP-Address      OK? Method Status                Protocol
GigabitEthernet0/0/0   100.0.0.2       YES manual up                    up
Tunnel0                192.168.1.1     YES manual up                    down
```

原因：R1 沒有到 `tunnel destination`（200.0.0.2）的路由，建不起隧道。在 R1 補上預設路由 `ip route 0.0.0.0 0.0.0.0 100.0.0.1` 後，R1 的 Tunnel0 變 up/up；R2 同理要補 `ip route 0.0.0.0 0.0.0.0 200.0.0.1`。注意：只有一端有路由時，那一端的介面雖會 up，但 ping 對端 tunnel IP 仍不通，要**兩端都有路由**才通（Lab 中 R2 先補路由，Tunnel 上線了但 ping 仍失敗，直到 R1 也補上）。Cisco 文件列出 up/down 的常見原因：無到 tunnel destination 的路由、tunnel source 所在介面 down、或到 destination 的路由經由 tunnel 本身（遞迴）。

封裝結構（Lab 以 simulation 模式看到的）：原始 ICMP ping 的 IP header（192.168.1.1 → 192.168.1.2，tunnel 介面位址）外面加 **GRE header**，再加一層**外層 IP header**（100.0.0.2 → 200.0.0.2，兩端 WAN 介面）。隧道兩端也可以成為 OSPF 鄰居並交換 LAN 路由，因為 GRE 支援 multicast。

> 實作細節放在挑戰 `01-gre-tunnel`。GRE 設定不在 CCNA 考試範圍（考綱 5.5 只要求 describe），但它是理解「隧道封裝」最簡單的方式。另外，本例中的 `100.0.0.0/30` 與 `200.0.0.0/30` 為實驗室模擬的 WAN 公網位址。

## 考試會怎麼考

1. **Site-to-site 用什麼？Remote-access 用什麼？** IPsec / TLS。
2. **誰能讓 OSPF 通過 IPsec 隧道？** GRE over IPsec（IPsec 單獨不支援 multicast）。
3. **GRE 安全嗎？** 不安全，不加密。
4. **DMVPN 解決什麼問題？** 大量 IPsec 隧道的設定負擔，spoke-to-spoke 自動建隧道。
5. **陷阱**：Layer 3 vs Layer 2 MPLS VPN 的 OSPF 鄰居是誰（見 lesson 03）；AnyConnect 是 remote-access，不是 site-to-site。

## Exam Keywords

| English term | 中文 | 一句英文定義（考試措辭） |
|---|---|---|
| site-to-site VPN | 站點對站點 VPN | A VPN between two devices (routers or firewalls) that securely connects two sites over the Internet, typically using IPsec. |
| remote-access VPN | 遠端存取 VPN | A VPN that lets an individual end device securely access company resources over the Internet, typically using TLS. |
| IPsec | IP 安全協定 | A protocol suite that encrypts the original packet and encapsulates it with a VPN header and a new IP header; supports only unicast. |
| GRE | 通用路由封裝 | Generic Routing Encapsulation: a tunneling protocol that supports multiple Layer 3 protocols, broadcast and multicast, but does not encrypt. |
| GRE over IPsec | GRE 搭配 IPsec | The original packet is encapsulated by GRE and then encrypted and encapsulated by IPsec, combining flexibility with security. |
| DMVPN | 動態多點 VPN | Dynamic Multipoint VPN: a Cisco solution that dynamically builds a full mesh of IPsec tunnels while only hub-and-spoke tunnels are configured. |
| TLS | 傳輸層安全協定 | Transport Layer Security: the protocol that secures HTTPS and is typically used by remote-access VPNs. |
| tunnel | 隧道 | A virtual connection formed by encapsulating the original packet inside another packet. |

## 記憶口訣

- **「站站 IPsec，人站 TLS」**（Site-to-site = IPsec，遠端個人 = TLS）。
- **GRE = 什麼都裝但不上鎖；IPsec = 上鎖但只裝單播。** 兩個湊一起最完美。

## Check-in

**Q1.** A remote employee connects a laptop from a coffee shop back to the corporate network. Which type of VPN and protocol are most commonly used?
A. Site-to-site VPN using GRE only
B. Remote-access VPN using TLS (for example, Cisco Secure Client / AnyConnect)
C. Layer 2 MPLS VPN using HDLC
D. Site-to-site VPN using static ARP

**Q2.** Why can OSPF not run directly across a traditional crypto-map IPsec site-to-site tunnel without GRE?
A. OSPF uses TCP port 443, which IPsec blocks
B. OSPF relies on multicast packets, while traditional IPsec tunnels only support unicast traffic
C. IPsec does not support IPv4 addresses
D. OSPF requires unencrypted serial lines

**Q3.** On R1, `show ip interface brief` shows `Tunnel0` in the `up/down` state. What should you check first?
A. Whether the router has a route to the `tunnel destination` IP address (and whether the `tunnel source` interface is up)
B. Whether STP is enabled on Tunnel0
C. Whether PortFast is enabled on GigabitEthernet0/0/0
D. Whether the WAN link uses Token Ring

<!-- AI-ONLY -->
**Q1 答案：B。** 中文大意：員工在咖啡廳用筆電連回公司，最常使用哪種 VPN 與協定？單一終端隨需連回公司使用 remote-access VPN，常見採 TLS（例如 Cisco Secure Client，前身 AnyConnect）。
**Q2 答案：B。** 中文大意：為什麼 OSPF 不能直接跑在傳統純 IPsec 隧道上？因為 OSPF 仰賴 multicast（如 `224.0.0.5`）交換 Hello 與路由，而傳統 IPsec 僅支援 unicast，因此常搭配 GRE over IPsec。
**Q3 答案：A。** 中文大意：GRE `Tunnel0` 顯示 `up/down` 時最先應檢查什麼？檢查本機路由表是否有到達 `tunnel destination` 的路由（以及 `tunnel source` 實體介面是否為 up，且路由未遞迴指向 Tunnel 本身）。
<!-- /AI-ONLY -->

## 來源

- Cisco，Determine What Impacts GRE Tunnel Interface States（`up/down` 常見原因）：https://www.cisco.com/c/en/us/support/docs/ip/generic-routing-encapsulation-gre/118361-technote-gre-00.html （經 WebSearch 摘要確認）
- CCNA 200-301 v1.1 考綱 5.5（Describe IPsec remote access and site-to-site VPNs）— https://learningnetwork.cisco.com/s/ccna-exam-topics （經 WebSearch 摘要確認）
- Cisco Secure Client（原 AnyConnect）與 GRE over IPsec／DMVPN 概念 — https://www.cisco.com/ （經 WebSearch 摘要確認，原文未直接開啟）。

