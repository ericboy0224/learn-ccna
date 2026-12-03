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

> **比喻在此為止：** 真實的 GLBP 不是 AVG「叫客人排隊」，而是 AVG 回應 ARP 時，輪流給不同主機不同 AVF 的 **虛擬 MAC**，主機因此自然分散到不同路由器。連鎖超商也沒有 multicast 位址與虛擬 MAC，這些就要靠背。

## 正式說明

| 項目 | HSRP | VRRP | GLBP |
|---|---|---|---|
| 全名 | Hot Standby Router Protocol | Virtual Router Redundancy Protocol | Gateway Load Balancing Protocol |
| 標準 | **Cisco 專有** | **開放標準**（IETF RFC） | **Cisco 專有** |
| 角色 | Active / Standby | Master / Backup | AVG + 最多 4 個 AVF |
| 群組範圍 | v1: `0–255`；v2: `0–4095` | **`1–255`**（VRID） | `0–1023`（每介面最多 1024 個 group） |
| 預設搶佔（Preempt） | **關閉**（需手動開） | **啟用**（預設會搶回） | AVG 搶佔預設**關閉**（AVF 搶佔預設啟用） |
| IPv4 multicast | v1: `224.0.0.2`；v2: `224.0.0.102` | `224.0.0.18` | `224.0.0.102` |
| 虛擬 MAC | v1: `0000.0c07.acXX`；v2: `0000.0c9f.fXXX` | `0000.5e00.01XX` | `0007.b400.XXYY`（群組 >255 擴充為 `0007.b4xx.xxyy`） |
| 同子網負載平衡 | 否 | 否 | **是** |

**虛擬 MAC 的尾巴怎麼來？**

- HSRP v1：最後 2 個 hex 位 = group 號（`0–255`）。Group 1 → `0000.0c07.ac01`。
- HSRP v2：最後 3 個 hex 位 = group 號（`0–4095`）。Group 1 → `0000.0c9f.f001`。
- VRRP：最後 2 個 hex 位 = VRID group 號（`1–255`）。Group 200 → 200 = `0xC8` → `0000.5e00.01c8`。
- GLBP：常見考題群組 `0–255` 為 `0007.b400` + group（2 hex）+ AVF 編號（2 hex，1–4）。Group 1、AVF 1 → `0007.b400.0101`（完整 0–1023 範圍則占 `0007.b4xx.xxyy`）。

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

**Q1.** Which First Hop Redundancy Protocol natively supports active-active gateway load balancing among multiple routers within a **single** subnet?
- A. HSRPv1
- B. HSRPv2
- C. VRRP
- D. GLBP

**Q2.** What is the virtual MAC address used by VRRP group (VRID) 10? (Hint: decimal 10 = hex `0a`.)
- A. `0000.0c07.ac0a`
- B. `0000.0c9f.f00a`
- C. `0000.5e00.010a`
- D. `0007.b400.0a01`

**Q3.** Which two router roles belong to VRRP? (Choose two.)
- A. Active
- B. Backup
- C. AVG
- D. Master
- E. Standby

<!-- AI-ONLY -->
**Q1 答案：D。**
中文大意：哪個 FHRP 原生支援在「單一子網內」讓多台路由器同時分擔預設閘道流量？
解析：**GLBP**（Gateway Load Balancing Protocol）透過 AVG 在 ARP 回覆時分配不同 AVF 的虛擬 MAC 實現同子網負載平衡；HSRP 與 VRRP 需跨多個 VLAN／子網才分流。

**Q2 答案：C。**
中文大意：VRRP 群組（VRID）10 的虛擬 MAC 位址為何？
解析：VRRP 格式為 `0000.5e00.01XX`，10 轉十六進位為 `0a`，故為 `0000.5e00.010a`。（A 是 HSRPv1；B 是 HSRPv2；D 是 GLBP。）

**Q3 答案：B、D。**
中文大意：下列哪兩個角色屬於 VRRP？（複選兩項）
解析：VRRP 角色是 **Master** 與 **Backup**；Active/Standby 是 HSRP；AVG/AVF 是 GLBP。

**答錯引導：** Q2 若選 A/B，提醒「`0000.0c` 開頭是 Cisco OUI（HSRP），`0000.5e` 開頭才是 IANA/VRRP 開放標準！」
<!-- /AI-ONLY -->

## 來源

- Cisco IOS XE FHRP Configuration Guide — HSRPv1 vs HSRPv2（multicast `224.0.0.2` / `224.0.0.102`、virtual MAC `0000.0c07.acXX` / `0000.0c9f.fXXX`、group `0–255` / `0–4095`）：https://www.cisco.com/c/en/us/td/docs/ios-xml/ios/ipapp_fhrp/configuration/xe-3s/fhp-xe-3s-book/fhp-hsrp-v2.html
- Cisco IOS XE FHRP Configuration Guide — Configuring GLBP（`224.0.0.102`、AVG/AVF、group `0–1023`、`0007.b400.XXYY`）：https://www.cisco.com/c/en/us/td/docs/ios-xml/ios/ipapp_fhrp/configuration/xe-3s/fhp-xe-3s-book/fhp-glbp.html
- RFC 5798 / RFC 9568 — Virtual Router Redundancy Protocol（VRRP 開放標準、VRID `1–255`、`224.0.0.18`、`0000.5e00.01XX`、預設搶佔）：https://datatracker.ietf.org/doc/html/rfc9568
- Cisco CCNA 200-301 v1.1 Exam Topics（Exam 3.5）：https://learningnetwork.cisco.com/s/ccna-exam-topics
