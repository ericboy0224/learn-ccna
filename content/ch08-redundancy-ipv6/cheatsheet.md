# 第 8 章小抄：備援與 IPv6 新城（FHRP · TCP/UDP · IPv6）

> 對應 CCNA 200-301 v1.1 Exam Topics **1.5, 1.8, 1.9, 3.3, 3.5**

## 1. 三大 FHRP 對照表（Exam 3.5）

| 項目 | HSRPv1 | HSRPv2 | VRRP | GLBP |
|---|---|---|---|---|
| 標準 | Cisco 專有 | Cisco 專有 | **IETF 開放標準** | Cisco 專有 |
| 角色 | Active / Standby | Active / Standby | **Master / Backup** | **AVG + 最多 4 AVF** |
| 群組範圍 | `0–255` | `0–4095` | **`1–255`** (VRID) | `0–1023` |
| 預設搶佔 | 關閉（需 `preempt`） | 關閉（需 `preempt`） | **啟用** | AVG 關閉（AVF 啟用） |
| IPv4 Multicast | `224.0.0.2` | **`224.0.0.102`** | **`224.0.0.18`** | **`224.0.0.102`** |
| Virtual MAC | `0000.0c07.acXX` | `0000.0c9f.fXXX` | `0000.5e00.01XX` | `0007.b400.XXYY` (`0007.b4xx.xxyy`) |
| 單子網負載平衡 | 否 | 否 | 否 | **是** |

- **HSRP 選舉**：Priority（0–255，預設 **100**，**越大越優先**）→ 介面 IP **越高**。Timers：Hello **3s** / Hold **10s**。
- **切換機制**：主機 GW 填 VIP（ARP 表不變）；新 Active 發 **gratuitous ARP** 更新交換器 MAC 表。`tracert` 第一跳顯示 Active **真實介面 IP**。

## 2. TCP vs. UDP 與必背 Port（Exam 1.5）

- **TCP（連線導向）**：三向交握（`SYN` → `SYN+ACK` → `ACK`）、可靠重傳、排序（Sequence #）、流量控制（**Window Size**）、四次揮手（`FIN`/`ACK`）。真實 TCP 序號按**位元組**遞增（SYN/FIN 各佔 1）。
- **UDP（無連線、盡力而為）**：8-byte 精簡標頭（4 欄位），適合即時語音／視訊。
- **兩者共有**：Port numbers（16-bit：Well-known `0–1023`、Registered `1024–49151`、Ephemeral `49152–65535`）與 Session multiplexing。
- **必背 Port**：
  - **TCP**：FTP `20/21`、SSH `22`、Telnet `23`、SMTP `25`、HTTP `80`、POP3 `110`、HTTPS `443`。
  - **UDP**：DHCP `67/68`、TFTP `69`、SNMP `161/162`、Syslog `514`。
  - **兩者**：DNS `53`（一般 UDP；>512B 或 zone transfer 用 TCP）。

## 3. IPv6 定址、縮寫與 EUI-64（Exam 1.8, 1.9）

- **128-bit**（8 組 × 4 hex 字元）；空間為 IPv4 的 `2^96` 倍；固定 **40-byte** 基本標頭（`Hop Limit` = IPv4 TTL、`Next Header` = IPv4 Protocol，無 header checksum，路由器不分段）。
- **RFC 5952 縮寫**：省每組**前導零**；`::` 限用**一次**，壓縮**最長**連續全 0 組（等長取**最左**、單一 0 不用 `::`），小寫 hex。
- **位址分類**：
  - **Global Unicast**：`2000::/3` 代表（`/48` ISP + `16-bit` Subnet ID + `64-bit` Interface ID；文件保留 `2001:db8::/32`）。
  - **Unique Local (ULA)**：`FC00::/7`（實務 `FD00::/8` + 40-bit 隨機 Global ID），內部可路由、不可上公網。
  - **Link-Local**：`FE80::/10`（實務 `FE80::`），不可跨路由器轉送；`ipv6 enable` 只產生 link-local。
  - **Multicast (`FF00::/8`)**：IPv6 **無 broadcast**。`FF02::1` All Nodes、`FF02::2` All Routers、`FF02::5` OSPFv3、`FF02::6` OSPF DR、`FF02::9` RIPng、`FF02::A` EIGRP。Scope：`1` 本機、`2` 本鏈路、`5` 本站、`8` 本組織、`E` 全球。
  - **Anycast**：無專屬範圍，同位址設在多台，送到最近者（`ipv6 address ... anycast`）。
  - **特殊位址**：`::`（未指定，`::/0` 為預設路由）、`::1`（Loopback）。
- **Modified EUI-64（口訣：切、夾 `fffe`、翻第七）**：48-bit MAC 切半插 `fffe`，翻轉第 1 個 byte 的第 7 bit（`XOR 0x02`：`0↔2, 1↔3, 4↔6, 5↔7, 8↔a, 9↔b, c↔e, d↔f`）。
- **Solicited-Node Multicast**：`FF02::1:FF` + 單播位址**最後 24 bit（6 個 hex 字元）**。

## 4. NDP、SLAAC、DAD 與 IPv6 靜態路由（Exam 1.8, 1.9, 3.3）

- **NDP（ICMPv6，取代 ARP）**：
  - **RS (133)** → `FF02::2`（找路由器）；**RA (134)** → `FF02::1`（通告 prefix，需先開 **`ipv6 unicast-routing`**）。
  - **NS (135)** → Solicited-Node Multicast（解 MAC 或 **DAD**；DAD 的來源 IP 為 `::`）；**NA (136)** → Unicast（回覆 MAC）。查鄰居表用 `show ipv6 neighbors`。
- **SLAAC / DHCPv6 旗標**：`M=0, O=0` 純 SLAAC（`ipv6 address autoconfig`）；`O=1, M=0` Stateless DHCPv6；`M=1` Stateful DHCPv6。
- **IPv6 靜態路由**：
  - **一定要開 `ipv6 unicast-routing`**（預設關閉！）。
  - Directly attached（只寫介面）**不可用在 Ethernet**；**link-local next hop 必寫 exit interface**（fully specified）。
  - 浮動靜態路由：末尾加比主路由大的 AD（預設 AD = `1`；備援 OSPF 設 `>110`）。
  - `show ipv6 route`：`C` 直連 `/64`、`L` 本機位址 `/128`（`receive`）、`S` 靜態；`L FF00::/8 ... Null0, receive` 是 IOS 內建項目，考綱不要求。

## 來源

- Cisco IOS FHRP 設定指南（HSRP／GLBP）、RFC 9568（VRRP）、RFC 9293／768、IANA Port Registry、RFC 4291／4193／5952／8200／4861／4862、Cisco IPv6 Static Routes；詳見各 lesson 的 `## 來源`。
