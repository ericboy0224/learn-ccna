---
id: ch08-l02
title: 三大 FHRP 對決：HSRP、VRRP、GLBP
days: [29]
videos: [43WnpwQMolo]
exam: [3.5]
xp: 10
---

# 三大 FHRP 對決：HSRP、VRRP、GLBP

## 故事鉤子

叮！備援櫃台有三個流派。Rooty 把三份名片拍在桌上：「HSRP、VRRP、GLBP。功能八成像，考試專挑那兩成不一樣的來考，尤其是 multicast 位址和虛擬 MAC。這部分沒有捷徑，用背的。」

## 比喻

三家連鎖超商都有「店長 + 副店長」輪班制：

- **HSRP**（Cisco 自家品牌）：店長叫 Active，副店長叫 Standby。
- **VRRP**（跨品牌通用規格）：店長叫 Master，副店長叫 Backup。名稱不同，工作相同。
- **GLBP**（Cisco 的進階版）：一位總經理（AVG）負責分派，底下最多 4 個店員（AVF）同時各服務一部分客人，一個子網裡就能分流。

> **比喻在此為止：** 真實的 GLBP 不是 AVG「叫客人排隊」，而是 AVG 回應 ARP 時，輪流給不同主機不同 AVF 的 **虛擬 MAC**，主機因此自然分散到不同路由器（這個 ARP 回應機制屬補充知識，影片只說明 AVG 指派 AVF 與負載平衡的結果）。連鎖超商也沒有 multicast 位址與虛擬 MAC，這些就要靠背。

## 正式說明

| 項目 | HSRP | VRRP | GLBP |
|---|---|---|---|
| 全名 | Hot Standby Router Protocol | Virtual Router Redundancy Protocol | Gateway Load Balancing Protocol |
| 標準 | **Cisco 專有** | **開放標準**（IETF RFC） | **Cisco 專有** |
| 角色 | Active / Standby | Master / Backup | AVG + 最多 4 個 AVF |
| IPv4 multicast | v1: `224.0.0.2`；v2: `224.0.0.102` | `224.0.0.18` | `224.0.0.102` |
| 虛擬 MAC | v1: `0000.0c07.acXX`；v2: `0000.0c9f.fXXX` | `0000.5e00.01XX` | `0007.b400.XXYY` |
| 同子網負載平衡 | 否 | 否 | **是** |

**虛擬 MAC 的尾巴怎麼來？**

- HSRP v1：最後 2 個 hex 位 = group 號（0-255）。Group 1 → `0000.0c07.ac01`。
- HSRP v2：最後 3 個 hex 位 = group 號（0-4095）。Group 1 → `0000.0c9f.f001`。
- VRRP：最後 2 個 hex 位 = group 號。Group 200 → 200 = `0xC8` → `0000.5e00.01c8`。
- GLBP：`0007.b400` + group（2 hex）+ AVF 編號（2 hex）。Group 1、AVF 1 → `0007.b400.0101`。

**HSRP v1 vs v2：** v2 支援 IPv6、group 範圍更大（0-4095）、multicast 改成 `224.0.0.102`。**兩個版本不相容**。

**跨子網怎麼分流？** HSRP 與 VRRP 在同一個子網內，所有主機都用同一台 Active／Master。但可以替每個 VLAN／子網各開一個 group，VLAN 10 讓 R1 當 Active、VLAN 20 讓 R2 當 Active，這樣整體流量就分散到兩台。這和 STP 在不同 VLAN 設不同 root bridge 是同樣的想法。

## 考試會怎麼考

- **角色名稱配對**：Active/Standby = HSRP；Master/Backup = VRRP；AVG/AVF = GLBP。
- **看 MAC 判斷協定**：`0000.0c07.acXX` → HSRP v1；`0000.0c9f.fXXX` → HSRP v2；`0000.5e00.01XX` → VRRP；`0007.b400.XXYY` → GLBP。
- **陷阱**：HSRP v2 和 GLBP 的 multicast 位址同為 `224.0.0.102`。
- **陷阱**：VRRP 是開放標準，可以跑在非 Cisco 設備；HSRP、GLBP 不行。
- **陷阱**：只有 GLBP 能在 **同一個子網內** 讓多台路由器同時轉送。
- 題目要求「選兩個」時，注意 Active/Standby 與 Master/Backup 不要混選。

## Exam Keywords

| English term | 中文 | One-line definition |
|---|---|---|
| HSRP (Hot Standby Router Protocol) | 熱備援路由協定 | A Cisco-proprietary FHRP that elects an active and a standby router. |
| VRRP (Virtual Router Redundancy Protocol) | 虛擬路由器備援協定 | An open-standard FHRP that elects a master and a backup router. |
| GLBP (Gateway Load Balancing Protocol) | 閘道負載平衡協定 | A Cisco-proprietary FHRP that load balances among routers within a single subnet. |
| AVG / AVF | 作用中虛擬閘道／轉送器 | In GLBP, the AVG assigns virtual MACs to up to four AVFs that forward traffic. |
| Multicast Hello | 群播 Hello | The message FHRP routers use to negotiate roles and detect failure. |
| Proprietary vs open standard | 專有 vs 開放標準 | HSRP and GLBP run only on Cisco; VRRP can run on any vendor's device. |

## 記憶口訣

**「H 是 Cisco，V 是大家的，G 是會分流的。」**
Multicast 順口溜：HSRP「**2 與 102**」（v1、v2），VRRP「**18**」，GLBP「**102**」。

## Check-in

**Q1.** 哪個 FHRP 可以在單一子網內讓多台路由器同時轉送流量？

**Q2.** VRRP group 10，虛擬 MAC 是什麼？（提示：10 的十六進位是 `0a`）

**Q3.** 下列哪些是 VRRP 的角色？**選兩個**。A. Active　B. Backup　C. AVG　D. Master　E. Standby

<!-- AI-ONLY -->
**Q1 答案：** GLBP（AVG 指派多個 AVF，各自服務一部分主機）。
**Q2 答案：** `0000.5e00.010a`。
**Q3 答案：** B、D。A、E 是 HSRP；C 是 GLBP。
<!-- /AI-ONLY -->

## 來源

- 逐字稿：43WnpwQMolo（三種 FHRP 的角色名稱、multicast 位址、virtual MAC 格式、GLBP 的 AVG/AVF）。
- 外部補充：Cisco HSRP 文件確認 v2 使用 224.0.0.102（v1 為 224.0.0.2）、v2 virtual MAC 範圍 0000.0C9F.F000–FFFF（v1 為 0000.0C07.AC00–ACFF）、group 範圍 v2 為 0–4095；改變 HSRP 版本會重新初始化群組。 https://www.cisco.com/c/en/us/td/docs/ios-xml/ios/ipapp_fhrp/configuration/xe-3s/fhp-xe-3s-book/fhp-hsrp-v2.pdf
- 更正：先前稿本寫 VRRP 是「IEEE/IETF」標準，實為 IETF RFC 開放標準，已改正。
- VRRP 224.0.0.18 與虛擬 MAC `0000.5e00.01xx`、GLBP `0007.b400.xxyy` 與 224.0.0.102 來自逐字稿；未另行查官方頁面。
