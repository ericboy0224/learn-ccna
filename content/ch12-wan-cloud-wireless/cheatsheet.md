# 第 12 章速查表：城際、雲端與無線

> 考綱範圍：1.1（AP／WLC／PoE）、1.2（Two-tier／Three-tier／Spine-leaf／WAN／SOHO／Cloud）、1.11（Wireless RF／Channels／SSID／Encryption）、1.12（Virtualization／Containers／VRF）、2.6–2.9（Wireless Architectures／AP Modes／WLAN Infrastructure／GUI）、5.5（VPN）、5.9–5.10（WPA/2/3 & WPA2-PSK GUI）。

## 1. LAN 與資料中心架構

| 架構 | 組成與重點 |
|---|---|
| **Two-tier（Collapsed Core）** | Access + Distribution（Core 收合進 Distribution）；Distribution 為 **L2/L3 分界**（SVI + HSRP/VRRP） |
| **Three-tier** | Access + Distribution + **Core**（Distribution 區塊多時加入，無官方硬性門檻）；Core **全 L3、絕無 STP**、不做 QoS marking 等耗 CPU 工作 |
| **Spine-leaf（Clos）** | 資料中心專攻 **east-west** 流量；**每台 Leaf 連每台 Spine、Leaf 不連 Leaf、Spine 不連 Spine、伺服器只接 Leaf**，延遲一致 |
| **SOHO** | 一台家用無線路由器整合 Router + Switch + Firewall + AP（有時含 Modem） |

- **Access 層**：終端接入、**PoE**（AP／IP 電話）、QoS marking、port security、DHCP snooping、DAI。
- **STP × HSRP 對齊**：同一 VLAN 的 **STP Root Bridge** 與 **HSRP Active** 放同一台 Distribution，避免跨 D1↔D2 多繞一跳；HSRP priority 預設 **100**（範圍 **0–255**，大者勝），記得開 **`preempt`**。

## 2. WAN、MPLS 與 VPN

- **Leased line（專線）**：專用序列連線，L2 封裝 **HDLC / PPP**（非 Ethernet）；T1 = **1.544 Mbps**、E1 = **2.048 Mbps**、T3 = **44.736 Mbps**。
- **MPLS VPN**：共用 ISP 網路、標籤插在 L2 與 L3 間（**Layer 2.5**），依標籤轉發。**CE**（客戶，不跑 MPLS）— **PE**（加/拆標籤）— **P**（核心，不連客戶）。**L3 MPLS VPN**：CE 與 **PE** 建路由鄰居；**L2 MPLS VPN**：ISP 透明像大交換器，CE 之間**直接**建鄰居。
- **ISP 上網接法**：Single homed（1 線 × 1 ISP）、**Dual homed**（2 線 × **同 1** ISP）、**Multihomed**（各 1 線 × **2** ISP）、Dual multihomed（各 2 線 × 2 ISP）。DSL 走電話線；Cable 走 CATV。
- **VPN 比較**：
  - **Site-to-site**：通常用 **IPsec**（永久連兩站點）；傳統 IPsec 僅支援 unicast → 要跑 OSPF（multicast）須用 **GRE over IPsec**（GRE 支援 multicast 但**不加密**）；多站點自動 full-mesh 用 **DMVPN**。
  - **Remote-access**：通常用 **TLS**（單機隨需，如 Cisco Secure Client／原 AnyConnect）。
- **GRE Tunnel**：需 `tunnel source`、`tunnel destination`、`ip address`；`up/down` 先查有沒有到達 destination 的路由（OSPF 預設成本依 IOS 預設頻寬：100 Kbps → 1000，舊版 9 Kbps → 11111）。

## 3. 虛擬化、雲端、Container 與 VRF

- **Hypervisor**：**Type 1**（bare-metal／native，直接跑硬體，如 ESXi、Hyper-V，資料中心用）vs **Type 2**（hosted，跑在 host OS 上，如 VirtualBox、VMware Workstation）。vSwitch 用 VLAN 做 L2 隔離。
- **Container vs VM**：Container **無 guest OS**（共用 Host OS，經 Container Engine 如 Docker Engine 執行），輕快（MB／毫秒級）但隔離較弱；VM 帶完整 guest OS，較重但隔離較強。Orchestrator：**Kubernetes、Docker Swarm**（Docker Engine 不是 orchestrator）。
- **VRF（VRF-lite）**：把一台路由器切成多個**獨立 L3 路由表**（可用**重疊 IP**）。VLAN 切 L2 broadcast domain，VRF 切 L3 routing table。下 `ip vrf forwarding` 會**清除原 IP**；查表與測試須加 `vrf <name>`（否則查空的 global 表）。
- **Cloud（NIST SP 800-145）**：
  - **5 特性**：On-demand self-service、Broad network access、Resource pooling、Rapid elasticity（看起來無限）、Measured service。
  - **3 服務模型**：**IaaS**（管 OS 以上：EC2）、**PaaS**（管自己程式與資料：Elastic Beanstalk、App Engine）、**SaaS**（直接用軟體：M365、Gmail）。
  - **4 部署模型**：Private（**可在 on-premises**）、Community、Public、Hybrid（結合 ≥2 種）。財務轉型：**CapEx → OpEx**。

## 4. 無線 RF、標準與架構

- **CSMA/CA**（半雙工，碰撞避免，有線舊式是 CSMA/CD）。訊號干擾：吸收（牆）、反射（金屬／電梯）、折射（玻璃／水）、繞射、散射。
- **頻段與頻道**：**2.4 GHz** 穿牆遠但擁擠，北美不重疊頻道 **1、6、11**（中心 `2407+5n` MHz，間隔 5 MHz；DSSS 22 MHz／OFDM 20 MHz，相距 ≥5 頻道＝25 MHz 才不重疊）；**5 GHz** 標準 20 MHz 通道不重疊；**Wi-Fi 6E** 擴展至 6 GHz（要求 WPA3）。週期 T = 1/f。
- **802.11 標準**：`b`（2.4G, 11M）、`a`（5G, 54M）、`g`（2.4G, 54M）、`n`（**Wi-Fi 4**, 2.4/5G, 600M）、`ac`（**Wi-Fi 5**, 5G, 6.9G）、`ax`（**Wi-Fi 6**, 2.4/5G [+6G], 9.6G，2019 認證／2021 IEEE 核准）。
- **Service Set**：IBSS（ad hoc，無 AP）、BSS（單 AP，client 經 AP 互通）、**ESS**（多 AP 有線相連、**同 SSID、唯一 BSSID、不重疊頻道**、BSA 需適度重疊供 roaming（教材常寫 10–15%））、MBSS（RAP 接有線、MAP 無線回傳）。**BSSID** = AP radio MAC。
- **802.11 訊框**：**Management**（Beacon 被動掃描、Probe 主動掃描、Auth、Assoc）、**Control**（RTS/CTS/ACK）、**Data**。
- **AP 架構**：Autonomous（獨立逐台管、接 **trunk**）、Cloud-based（如 Meraki，僅管理上雲、資料走本地）、**Lightweight + WLC（split-MAC）**：AP 接 **access port**，WLC 接 **trunk**；**CAPWAP** Control **UDP 5246**（預設 DTLS 加密）、Data **UDP 5247**（預設不加密，可選 DTLS）。
- **AP 模式**：Local（預設，全繞 WLC）、**FlexConnect**（斷線可本地轉發）、Monitor（偵測 rogue）、Sniffer、Rogue Detector（只聽有線 ARP）、SE-Connect（頻譜分析）。
- **WLC 部署**：Unified（~6000）→ Cloud（~3000）→ Embedded（~200）→ Mobility Express（~100）。

## 5. 無線安全與 WLC GUI

- **802.1X**：**Supplicant**（筆電）— **Authenticator**（AP／split-MAC 為 WLC）— **Authentication Server**（RADIUS）。
- **EAP**：LEAP（不安全）、EAP-FAST（PAC → TLS 隧道）、**PEAP**（僅伺服器憑證 → TLS 隧道內 MS-CHAPv2）、**EAP-TLS**（**雙邊憑證**，最安全最難佈署）。
- **加密演進**：WEP（RC4 + 弱 CRC-32 ICV，已破）→ **WPA / TKIP**（RC4 + Michael MIC + 48-bit IV/TSC，過渡已廢）→ **WPA2 / CCMP**（AES + CBC-MAC）→ **WPA3 / GCMP**（AES + GMAC；實務上 WPA3-Personal 用 CCMP-128 + **SAE** + 強制 **PMF** + 前向保密，Enterprise 192-bit 強制 GCMP-256）。
- **WLC Port（實體）**：Service（帶外管理，access）、Distribution System（資料，trunk／LAG）、Console、**Redundancy**（HA）。
- **WLC Interface（邏輯）**：Management（管理 + CAPWAP）、**Dynamic**（**對應 WLAN ↔ VLAN**）、Virtual（DHCP relay／web auth）、Service-port、Redundancy management。
- **WLC GUI 必記**：
  - 傳統 **AireOS WLC**（2504／5520）LAG 只支援 static **`channel-group N mode on`**（Catalyst 9800 IOS-XE 才支援 LACP）。跨子網 AP 找 WLC 用 **DHCP option 43**。
  - WLAN 必查：**Status = Enabled**、Interface 改綁 **Dynamic Interface**（別留 `management`）、Security 選 WPA+WPA2 → WPA2 + **AES** + **PSK**（ASCII **8–63 字元**／Hex **64 字元**）。
  - **QoS 四級**：**Platinum（語音）**、**Gold（視訊）**、**Silver（預設一般）**、**Bronze（背景）**。Web Auth 在 **Layer 3**。
  - **CPU ACL** 只管進出 WLC 本身 CPU 的管理流量，不影響穿越使用者流量。
