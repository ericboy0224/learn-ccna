# 第 12 章 · 城際與雲端（WAN、Cloud 與 Wireless）

```
╔═ 第 12 章 · 城際與雲端 ═╗
   分公司連線、虛擬化、無線
╚═════════════════════════╝
```

## 故事開場

封包城要在隔壁城市開分公司，老闆一口氣丟來三個要求：「兩地要連起來、伺服器要上雲、辦公室不拉線了全用 Wi-Fi。」Switchy：「叮！我只會插線，不會插空氣……」Rooty 把規劃圖攤開：「路徑，永遠要先問下一跳在哪；今天這一跳，可能在 ISP、在雲端，也可能在空氣裡。」遠處，Hex 已經在咖啡廳架好了一台同名的假 AP。

## 學習目標

學完這章你能：

1. 說出 two-tier（collapsed core）、three-tier、spine-leaf 的差別，指出 L2/L3 分界與各層職責，並解釋為何 STP Root 要和 HSRP Active 對齊。
2. 比較 WAN 選項（leased line、MPLS、Internet）與 Internet 接法（single / dual homed、multihomed），並分辨 site-to-site（IPsec）、remote-access（TLS）VPN 與 GRE、DMVPN 的角色。
3. 解釋 virtualization：Type 1 / Type 2 hypervisor、container 與 VM 的差別、VRF 的用途；並用 NIST 的五特性、三服務、四部署描述 cloud。
4. 說明 RF 基礎、2.4 GHz 的 1-6-11、SSID / BSSID / BSS / ESS，以及 Autonomous、Cloud-based、Lightweight（WLC + CAPWAP）三種 AP 架構與 AP 模式。
5. 比較無線認證與加密（Open、WEP、802.1X + EAP、TKIP / CCMP / GCMP、WPA / WPA2 / WPA3）。
6. 看懂 WLC 的 port 與 interface，並在 GUI 上判讀或建立 WPA2-PSK 的 WLAN。

## 對應 CCNA 200-301 考綱

編號與英文原名對照 Cisco 官方 CCNA 200-301 v1.0 exam topics（見文末「來源」）；各 lesson 的 `exam:` 欄位用同一套編號。

- 1.1 Explain the role and function of network components（1.1.d Access points、1.1.e Controllers (Cisco DNA Center and WLC)、1.1.h PoE）
- 1.2 Describe characteristics of network topology architectures（1.2.a Two-tier、1.2.b Three-tier、1.2.c Spine-leaf、1.2.d WAN、1.2.e SOHO、1.2.f On-premise and cloud）
- 1.11 Describe wireless principles（1.11.a Nonoverlapping Wi-Fi channels、1.11.b SSID、1.11.c RF、1.11.d Encryption）
- 1.12 Explain virtualization fundamentals (server virtualization, containers, and VRFs)
- 2.5 Interpret basic operations of Rapid PVST+ Spanning Tree Protocol（STP Root 與 FHRP 對齊的觀念）
- 2.6 Describe Cisco Wireless Architectures and AP modes
- 2.7 Describe physical infrastructure connections of WLAN components (AP, WLC, access/trunk ports, and LAG)
- 2.8 Describe AP and WLC management access connections (Telnet, SSH, HTTP, HTTPS, console, and TACACS+/RADIUS)
- 2.9 Interpret the wireless LAN GUI configuration for client connectivity, such as WLAN creation, security settings, QoS profiles, and advanced settings
- 3.5 Describe the purpose, functions, and concepts of first hop redundancy protocols
- 5.5 Describe IPsec remote access and site-to-site VPNs
- 5.9 Describe wireless security protocols (WPA, WPA2, and WPA3)
- 5.10 Configure and verify WLAN within the GUI using WPA2 PSK

## 來源影片

| Day | 影片 ID | 標題 |
|---|---|---|
| 52 | `PvyEcLhmNBk` | LAN Architectures |
| 52 Lab | `BgIEhyoETgU` | STP & FHRP Synchronization（無逐字稿，內容依 Day 52 講課與通用知識補齊） |
| 53 | `BW3fQgdf4-w` | WAN Architectures |
| 53 Lab | `_MMuU5viinM` | GRE Tunnels |
| 54（part 1） | `_S3greGajJA` | Virtualization & Cloud |
| 54（part 2） | `K731pAS22Aw` | Containers |
| 54（part 3） | `Ge4644KUvh4` | VRF |
| 54 Lab | `swqADfQk2jM` | Oracle VirtualBox |
| 55 | `zuYiktLqNYQ` | Wireless Fundamentals |
| 56 | `uX1h0F6wpBY` | Wireless Architectures |
| 57 | `wHXKo9So5y8` | Wireless Security |
| 58 | `r9o6GFI87go` | Wireless Configuration |
| 58 Lab | `Il8ev78fcqw` | Wireless LANs |

## 內容清單

- lessons/：16 個（01 LAN 架構、02 STP 與 FHRP 同步、03 WAN 選項、04 VPN 與 GRE、05 虛擬化、06 雲端、07 Container、08 VRF、09 無線 RF、10 Service Sets 與 AP 模式、11 802.11 訊息與 Autonomous AP、12 WLC 與 CAPWAP、13 無線認證、14 加密與 WPA、15 WLC 的 port / interface、16 WLAN GUI 與 WPA2-PSK）
- challenges/：5 個（01 GRE 隧道、02 STP × HSRP 對齊、03 WLAN GUI 欄位判讀、04 2.4 GHz 頻道計算、05 WAN / VRF / 虛擬化配對與排錯）
- quiz.md：14 題
- boss.md：4 關（Hex 的城際入侵）
- cheatsheet.md

## 預估時間

約 6–8 小時（lessons 約 4 小時、challenges 約 1.5 小時、quiz + boss 約 1–1.5 小時）。

## 前置章節

建議先完成 ch05（VLAN、trunk）、ch06（STP、EtherChannel）、ch07（OSPF）、ch08（HSRP）、ch10（DHCP、QoS、NAT）、ch11（安全基礎）。本章最後的無線 controller 觀念，會在 ch13 的 SDN controller 再出現。

## 來源

- Cisco, CCNA 200-301 Exam Topics v1.0（考綱編號與英文原名）：https://learningcontent.cisco.com/documents/200-301-CCNA-v1.0.pdf
  - 注意：考綱會改版（目前另有 v1.1 等版本），編號以考試當時的官方文件為準。
